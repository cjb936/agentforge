"""
Advanced workflow features: loops, parallel execution, error handling
"""

import asyncio
from typing import Dict, Any, List, Optional
import structlog

from agent_engine.workflow import WorkflowExecutor

logger = structlog.get_logger()


class AdvancedWorkflowExecutor(WorkflowExecutor):
    """Extended workflow executor with advanced features"""
    
    async def execute_with_retry(
        self,
        workflow: Any,
        input_data: Dict[str, Any],
        max_retries: int = 3,
        retry_delay: float = 1.0,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Execute workflow with retry logic"""
        last_error = None
        
        for attempt in range(max_retries):
            try:
                result = await self.execute(workflow, input_data, context)
                if result.get("success"):
                    return result
                last_error = result.get("error")
            except Exception as e:
                last_error = str(e)
                logger.warning(
                    "workflow_execution_retry",
                    attempt=attempt + 1,
                    max_retries=max_retries,
                    error=str(e)
                )
            
            if attempt < max_retries - 1:
                await asyncio.sleep(retry_delay * (attempt + 1))  # Exponential backoff
        
        return {
            "success": False,
            "error": f"Workflow failed after {max_retries} attempts: {last_error}",
            "attempts": max_retries
        }
    
    async def execute_parallel(
        self,
        workflow: Any,
        input_data_list: List[Dict[str, Any]],
        max_concurrent: int = 5,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Execute workflow in parallel for multiple inputs"""
        semaphore = asyncio.Semaphore(max_concurrent)
        results = []
        
        async def execute_one(input_data: Dict[str, Any], index: int):
            async with semaphore:
                try:
                    result = await self.execute(workflow, input_data, context)
                    return {"index": index, "input": input_data, "result": result}
                except Exception as e:
                    logger.error("parallel_execution_failed", index=index, error=str(e))
                    return {
                        "index": index,
                        "input": input_data,
                        "result": {"success": False, "error": str(e)}
                    }
        
        tasks = [
            execute_one(input_data, i)
            for i, input_data in enumerate(input_data_list)
        ]
        
        results = await asyncio.gather(*tasks)
        
        successful = sum(1 for r in results if r["result"].get("success"))
        failed = len(results) - successful
        
        return {
            "success": True,
            "total": len(results),
            "successful": successful,
            "failed": failed,
            "results": results
        }
    
    async def execute_loop(
        self,
        workflow: Any,
        input_data: Dict[str, Any],
        loop_condition: str,
        max_iterations: int = 100,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Execute workflow in a loop until condition is met"""
        state = {
            **workflow.variables,
            **input_data,
            **(context or {}),
            "iteration": 0
        }
        
        all_results = []
        
        for iteration in range(max_iterations):
            state["iteration"] = iteration
            
            # Evaluate loop condition
            try:
                condition_result = eval(loop_condition, {"state": state, "iteration": iteration})
                if not condition_result:
                    break
            except Exception as e:
                logger.error("loop_condition_evaluation_failed", error=str(e))
                break
            
            # Execute workflow
            result = await self.execute(workflow, state, context)
            all_results.append({
                "iteration": iteration,
                "result": result
            })
            
            # Update state with result
            if result.get("success") and result.get("output"):
                state.update(result["output"])
            else:
                # Break on error if configured
                break
        
        return {
            "success": True,
            "iterations": len(all_results),
            "results": all_results,
            "final_state": state
        }
    
    async def execute_with_error_handling(
        self,
        workflow: Any,
        input_data: Dict[str, Any],
        error_handler: Optional[Dict[str, Any]] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Execute workflow with custom error handling"""
        try:
            result = await self.execute(workflow, input_data, context)
            
            # If execution failed and error handler exists
            if not result.get("success") and error_handler:
                error_action = error_handler.get("action", "log")
                
                if error_action == "retry":
                    return await self.execute_with_retry(
                        workflow,
                        input_data,
                        max_retries=error_handler.get("max_retries", 3),
                        context=context
                    )
                elif error_action == "fallback":
                    # Execute fallback workflow
                    fallback_workflow_id = error_handler.get("fallback_workflow_id")
                    if fallback_workflow_id:
                        try:
                            from core.database import AsyncSessionLocal
                            from models.workflow import Workflow
                            from sqlalchemy import select
                            
                            async with AsyncSessionLocal() as db:
                                db_result = await db.execute(
                                    select(Workflow).where(Workflow.id == fallback_workflow_id)
                                )
                                fallback_workflow = db_result.scalar_one_or_none()
                                
                                if fallback_workflow:
                                    original_error = result.get("error")
                                    logger.info(
                                        "executing_fallback_workflow",
                                        fallback_workflow_id=fallback_workflow_id,
                                        original_error=original_error
                                    )
                                    
                                    # Execute fallback workflow with original input
                                    fallback_result = await self.execute(
                                        fallback_workflow,
                                        input_data,
                                        context
                                    )
                                    
                                    return {
                                        "success": fallback_result.get("success", False),
                                        "result": fallback_result,
                                        "used_fallback": True,
                                        "original_error": original_error
                                    }
                                else:
                                    logger.warning(
                                        "fallback_workflow_not_found",
                                        fallback_workflow_id=fallback_workflow_id
                                    )
                        except Exception as e:
                            logger.error(
                                "fallback_workflow_execution_failed",
                                error=str(e),
                                fallback_workflow_id=fallback_workflow_id
                            )
                elif error_action == "notify":
                    # Send notification about error
                    try:
                        from core.database import AsyncSessionLocal
                        from models.notification import Notification
                        from core.websocket import manager
                        
                        user_id = context.get("user_id") if context else None
                        workflow_id = None
                        workflow_name = "Unknown"
                        if hasattr(workflow, 'id'):
                            workflow_id = workflow.id
                        if hasattr(workflow, 'name'):
                            workflow_name = workflow.name
                        
                        if user_id:
                            async with AsyncSessionLocal() as db:
                                notification = Notification(
                                    user_id=user_id,
                                    type="workflow_error",
                                    title="Workflow Execution Failed",
                                    message=f"Workflow '{workflow_name}' failed: {result.get('error', 'Unknown error')}",
                                    data={
                                        "workflow_id": workflow_id,
                                        "error": result.get("error"),
                                        "input_data": input_data
                                    },
                                    channels=["in_app", "email"]
                                )
                                
                                db.add(notification)
                                await db.commit()
                                await db.refresh(notification)
                                
                                # Send via WebSocket
                                await manager.send_to_user({
                                    "type": "notification",
                                    "notification_id": notification.id,
                                    "title": notification.title,
                                    "message": notification.message,
                                    "timestamp": notification.created_at.isoformat()
                                }, user_id)
                                
                                workflow_id = None
                                workflow_name = "Unknown"
                                if hasattr(workflow, 'id'):
                                    workflow_id = workflow.id
                                if hasattr(workflow, 'name'):
                                    workflow_name = workflow.name
                                
                                logger.info(
                                    "workflow_error_notification_sent",
                                    user_id=user_id,
                                    workflow_id=workflow_id,
                                    workflow_name=workflow_name
                                )
                    except Exception as e:
                        logger.error(
                            "notification_send_failed",
                            error=str(e)
                        )
            
            return result
            
        except Exception as e:
            logger.error("workflow_execution_error", error=str(e))
            
            if error_handler and error_handler.get("action") == "continue":
                return {
                    "success": False,
                    "error": str(e),
                    "handled": True
                }
            
            raise

