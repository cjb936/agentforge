"""
Scheduled agent execution scheduler
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import structlog
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import AsyncSessionLocal
from models.agent import Agent
from agent_engine.executor import AgentExecutor
from sqlalchemy import select

logger = structlog.get_logger()


class AgentScheduler:
    """Schedule and execute agents at specified intervals"""
    
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.executor = AgentExecutor()
        self.running = False
    
    async def start(self):
        """Start the scheduler"""
        if not self.running:
            self.scheduler.start()
            self.running = True
            logger.info("scheduler_started")
            
            # Load and schedule existing agents
            await self._load_scheduled_agents()
    
    async def stop(self):
        """Stop the scheduler"""
        if self.running:
            self.scheduler.shutdown()
            self.running = False
            logger.info("scheduler_stopped")
    
    async def schedule_agent(
        self,
        agent_id: int,
        schedule_type: str,
        schedule_config: Dict[str, Any]
    ):
        """
        Schedule an agent for execution
        
        Args:
            agent_id: Agent ID to schedule
            schedule_type: 'interval' or 'cron'
            schedule_config: Schedule configuration
        """
        job_id = f"agent_{agent_id}"
        
        if schedule_type == "interval":
            # Schedule with interval (e.g., every 5 minutes)
            seconds = schedule_config.get("seconds", 60)
            trigger = IntervalTrigger(seconds=seconds)
        elif schedule_type == "cron":
            # Schedule with cron expression
            trigger = CronTrigger(
                year=schedule_config.get("year"),
                month=schedule_config.get("month"),
                day=schedule_config.get("day"),
                week=schedule_config.get("week"),
                day_of_week=schedule_config.get("day_of_week"),
                hour=schedule_config.get("hour"),
                minute=schedule_config.get("minute"),
                second=schedule_config.get("second"),
            )
        else:
            raise ValueError(f"Unknown schedule type: {schedule_type}")
        
        self.scheduler.add_job(
            self._execute_scheduled_agent,
            trigger=trigger,
            id=job_id,
            args=[agent_id],
            replace_existing=True
        )
        
        logger.info("agent_scheduled", agent_id=agent_id, schedule_type=schedule_type)
    
    async def unschedule_agent(self, agent_id: int):
        """Remove an agent from the schedule"""
        job_id = f"agent_{agent_id}"
        try:
            self.scheduler.remove_job(job_id)
            logger.info("agent_unscheduled", agent_id=agent_id)
        except Exception as e:
            logger.warning("agent_unschedule_failed", agent_id=agent_id, error=str(e))
    
    async def _execute_scheduled_agent(self, agent_id: int):
        """Execute a scheduled agent"""
        async with AsyncSessionLocal() as db:
            try:
                result = await db.execute(
                    select(Agent).where(Agent.id == agent_id, Agent.is_active == True)
                )
                agent = result.scalar_one_or_none()
                
                if not agent:
                    logger.warning("scheduled_agent_not_found", agent_id=agent_id)
                    return
                
                # Execute agent with empty input (can be customized)
                execution_result = await self.executor.execute(
                    agent,
                    input_data={"scheduled": True, "timestamp": datetime.utcnow().isoformat()}
                )
                
                logger.info(
                    "scheduled_agent_executed",
                    agent_id=agent_id,
                    success=execution_result.get("success", False)
                )
            except Exception as e:
                logger.error(
                    "scheduled_agent_execution_failed",
                    agent_id=agent_id,
                    error=str(e)
                )
    
    async def _load_scheduled_agents(self):
        """Load agents with scheduled execution from database"""
        async with AsyncSessionLocal() as db:
            try:
                # Load agents that have scheduling configured
                result = await db.execute(
                    select(Agent).where(
                        Agent.is_active == True,
                        Agent.config.contains({"scheduled": True})
                    )
                )
                agents = result.scalars().all()
                
                for agent in agents:
                    schedule_config = agent.config.get("schedule", {})
                    if schedule_config:
                        await self.schedule_agent(
                            agent.id,
                            schedule_config.get("type", "interval"),
                            schedule_config.get("config", {})
                        )
                
                logger.info("scheduled_agents_loaded", count=len(agents))
            except Exception as e:
                logger.error("load_scheduled_agents_failed", error=str(e))

