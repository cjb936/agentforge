"""
Prompt engineering and optimization engine
"""

from typing import Dict, Any, List, Optional
import structlog

logger = structlog.get_logger()


class PromptEngine:
    """Engine for prompt optimization and management"""
    
    def optimize_prompt(
        self,
        prompt: str,
        task_type: str,
        constraints: Optional[Dict[str, Any]] = None
    ) -> str:
        """Optimize a prompt for better results"""
        constraints = constraints or {}
        
        # Add task-specific optimizations
        if task_type == "classification":
            optimized = self._optimize_for_classification(prompt, constraints)
        elif task_type == "generation":
            optimized = self._optimize_for_generation(prompt, constraints)
        elif task_type == "summarization":
            optimized = self._optimize_for_summarization(prompt, constraints)
        elif task_type == "qa":
            optimized = self._optimize_for_qa(prompt, constraints)
        else:
            optimized = prompt
        
        return optimized
    
    def _optimize_for_classification(self, prompt: str, constraints: Dict[str, Any]) -> str:
        """Optimize prompt for classification tasks"""
        classes = constraints.get("classes", [])
        
        if classes:
            classes_str = ", ".join(classes)
            optimized = f"""{prompt}

Classes: {classes_str}
Output format: Return only the class name."""
        else:
            optimized = f"""{prompt}

Output format: Return a single classification label."""
        
        return optimized
    
    def _optimize_for_generation(self, prompt: str, constraints: Dict[str, Any]) -> str:
        """Optimize prompt for text generation"""
        max_length = constraints.get("max_length", 500)
        style = constraints.get("style", "professional")
        tone = constraints.get("tone", "neutral")
        
        optimized = f"""{prompt}

Style: {style}
Tone: {tone}
Maximum length: {max_length} words"""
        
        return optimized
    
    def _optimize_for_summarization(self, prompt: str, constraints: Dict[str, Any]) -> str:
        """Optimize prompt for summarization"""
        length = constraints.get("length", "medium")  # short, medium, long
        focus = constraints.get("focus", "all")
        
        length_instructions = {
            "short": "Provide a brief summary in 2-3 sentences.",
            "medium": "Provide a concise summary in 1-2 paragraphs.",
            "long": "Provide a comprehensive summary covering all key points."
        }
        
        optimized = f"""{prompt}

{length_instructions.get(length, length_instructions['medium'])}
Focus: {focus}"""
        
        return optimized
    
    def _optimize_for_qa(self, prompt: str, constraints: Dict[str, Any]) -> str:
        """Optimize prompt for question answering"""
        answer_format = constraints.get("format", "paragraph")
        
        format_instructions = {
            "paragraph": "Provide a detailed answer in paragraph form.",
            "bullet": "Provide a bulleted list of key points.",
            "structured": "Provide a structured answer with clear sections."
        }
        
        optimized = f"""{prompt}

{format_instructions.get(answer_format, format_instructions['paragraph'])}
If the answer cannot be determined from the context, state 'I cannot answer this question based on the provided information.'"""
        
        return optimized
    
    def create_few_shot_prompt(
        self,
        task_description: str,
        examples: List[Dict[str, str]],
        query: str
    ) -> str:
        """Create a few-shot learning prompt"""
        prompt = f"""{task_description}

Examples:

"""
        
        for i, example in enumerate(examples, 1):
            prompt += f"Example {i}:\n"
            prompt += f"Input: {example.get('input', '')}\n"
            prompt += f"Output: {example.get('output', '')}\n\n"
        
        prompt += f"Query:\nInput: {query}\nOutput:"
        
        return prompt
    
    def create_chain_of_thought_prompt(
        self,
        question: str,
        steps: Optional[List[str]] = None
    ) -> str:
        """Create a chain-of-thought reasoning prompt"""
        if steps:
            steps_text = "\n".join([f"{i+1}. {step}" for i, step in enumerate(steps)])
            prompt = f"""{question}

Let's think step by step:
{steps_text}

Now provide the final answer:"""
        else:
            prompt = f"""{question}

Let's think step by step:

1. First, I need to understand what is being asked.
2. Then, I'll identify the key information needed.
3. Next, I'll work through the problem logically.
4. Finally, I'll provide a clear answer.

Answer:"""
        
        return prompt

