"""Task planning for autonomous agent."""

from typing import List

from langchain_core.messages import HumanMessage, SystemMessage

from models import ModelRouter
from utils import get_logger

logger = get_logger(__name__)


class TaskPlanner:
    """Plans tasks by breaking them into steps."""

    def __init__(self):
        """Initialize task planner."""
        self.router = ModelRouter()

    def classify_task(self, task: str) -> str:
        """
        Classify the type of task.

        Args:
            task: Task description

        Returns:
            Task type
        """
        task_lower = task.lower()

        if any(word in task_lower for word in ["explain", "what is", "how does", "why"]):
            return "question"
        elif any(word in task_lower for word in ["write", "create", "generate", "build"]):
            return "code_generation"
        elif any(word in task_lower for word in ["refactor", "improve", "optimize", "clean"]):
            return "refactor"
        elif any(word in task_lower for word in ["fix", "debug", "error", "bug"]):
            return "debug"
        elif any(word in task_lower for word in ["review", "check", "analyze"]):
            return "review"
        else:
            return "general"

    async def create_plan(self, task: str, context: str = "") -> List[str]:
        """
        Create a step-by-step plan for the task.

        Args:
            task: Task description
            context: Additional context

        Returns:
            List of steps
        """
        task_type = self.classify_task(task)

        system_prompt = """You are an expert task planner for coding tasks.

Break down the given task into clear, actionable steps.
Each step should be specific and achievable.
Keep the plan concise (3-7 steps).

Format your response as a numbered list:
1. First step
2. Second step
3. Third step
etc.

Focus on:
- What needs to be done
- In what order
- What tools/files are needed"""

        user_prompt = f"""Task: {task}
Task Type: {task_type}

{f"Context: {context}" if context else ""}

Create a step-by-step plan to complete this task."""

        try:
            response = await self.router.generate(
                prompt=user_prompt,
                system_prompt=system_prompt,
                task_description=task,
            )

            # Parse steps from response
            steps = self._parse_steps(response)

            logger.info(f"Created plan with {len(steps)} steps for task: {task[:50]}...")
            return steps

        except Exception as e:
            logger.error(f"Failed to create plan: {e}")
            # Fallback to simple plan
            return [f"Complete the task: {task}"]

    def _parse_steps(self, response: str) -> List[str]:
        """
        Parse steps from LLM response.

        Args:
            response: LLM response

        Returns:
            List of steps
        """
        steps = []
        lines = response.strip().split("\n")

        for line in lines:
            line = line.strip()
            # Match numbered lists: "1. ", "1) ", etc.
            if line and (
                line[0].isdigit()
                or line.startswith("-")
                or line.startswith("*")
                or line.startswith("•")
            ):
                # Remove numbering
                step = line.lstrip("0123456789.-*)• ").strip()
                if step:
                    steps.append(step)

        # If no steps found, use entire response as single step
        if not steps:
            steps = [response.strip()]

        return steps

    def estimate_complexity(self, plan: List[str]) -> str:
        """
        Estimate task complexity based on plan.

        Args:
            plan: List of steps

        Returns:
            Complexity level: "simple", "medium", "complex"
        """
        num_steps = len(plan)

        if num_steps <= 2:
            return "simple"
        elif num_steps <= 5:
            return "medium"
        else:
            return "complex"
