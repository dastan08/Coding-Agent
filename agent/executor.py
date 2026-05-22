"""Task execution for autonomous agent."""

from typing import Any, Dict, List, Optional

from langchain_core.messages import AIMessage, HumanMessage

from knowledge.retriever import CodeRetriever
from models import ModelRouter
from tools import CodeSearchTool, FileOperationsTool, TerminalTool
from utils import get_logger

logger = get_logger(__name__)


class TaskExecutor:
    """Executes tasks using available tools."""

    def __init__(self):
        """Initialize task executor."""
        self.router = ModelRouter()
        self.retriever = CodeRetriever()

        # Initialize tools
        self.file_tool = FileOperationsTool()
        self.search_tool = CodeSearchTool()
        self.terminal_tool = TerminalTool()

        self.available_tools = {
            "file_operations": self.file_tool,
            "code_search": self.search_tool,
            "terminal": self.terminal_tool,
        }

    async def execute_step(
        self,
        step: str,
        task: str,
        context: str = "",
        previous_results: List[str] = None,
    ) -> Dict[str, Any]:
        """
        Execute a single step of the plan.

        Args:
            step: Step description
            task: Overall task
            context: Additional context
            previous_results: Results from previous steps

        Returns:
            Execution result
        """
        previous_results = previous_results or []

        try:
            # Determine what needs to be done
            action = await self._decide_action(step, task, context, previous_results)

            # Execute the action
            result = await self._execute_action(action)

            logger.info(f"Executed step: {step[:50]}...")

            return {
                "success": True,
                "step": step,
                "action": action,
                "result": result,
                "error": None,
            }

        except Exception as e:
            logger.error(f"Step execution failed: {e}")
            return {
                "success": False,
                "step": step,
                "action": None,
                "result": None,
                "error": str(e),
            }

    async def _decide_action(
        self,
        step: str,
        task: str,
        context: str,
        previous_results: List[str],
    ) -> Dict[str, Any]:
        """
        Decide what action to take for a step.

        Args:
            step: Step description
            task: Overall task
            context: Context
            previous_results: Previous results

        Returns:
            Action to take
        """
        system_prompt = """You are an expert coding assistant deciding what action to take.

Available actions:
1. search_code - Search for relevant code in the repository
2. read_file - Read a specific file
3. write_file - Write content to a file
4. edit_file - Edit existing file
5. run_command - Execute a terminal command
6. answer - Provide an answer without using tools

Respond with a JSON object:
{
    "action": "action_name",
    "parameters": {
        "param1": "value1",
        "param2": "value2"
    },
    "reasoning": "why this action"
}"""

        previous_context = "\n".join(
            [f"Step {i+1} result: {r}" for i, r in enumerate(previous_results)]
        )

        user_prompt = f"""Overall task: {task}

Current step: {step}

Context: {context}

Previous results:
{previous_context if previous_context else "None"}

What action should I take to complete this step?"""

        response = await self.router.generate(
            prompt=user_prompt,
            system_prompt=system_prompt,
            task_description=step,
        )

        # Parse action from response
        # For now, simple parsing - in production, use structured output
        action = self._parse_action(response, step)

        return action

    def _parse_action(self, response: str, step: str) -> Dict[str, Any]:
        """
        Parse action from LLM response.

        Args:
            response: LLM response
            step: Step description

        Returns:
            Action dictionary
        """
        # Simple heuristic-based parsing
        response_lower = response.lower()
        step_lower = step.lower()

        # Check for file operations
        if "read" in step_lower and "file" in step_lower:
            return {"action": "read_file", "parameters": {}, "reasoning": response}
        elif "write" in step_lower or "create" in step_lower:
            return {"action": "write_file", "parameters": {}, "reasoning": response}
        elif "search" in step_lower or "find" in step_lower:
            return {"action": "search_code", "parameters": {}, "reasoning": response}
        elif "run" in step_lower or "execute" in step_lower or "test" in step_lower:
            return {"action": "run_command", "parameters": {}, "reasoning": response}
        else:
            return {"action": "answer", "parameters": {}, "reasoning": response}

    async def _execute_action(self, action: Dict[str, Any]) -> str:
        """
        Execute the decided action.

        Args:
            action: Action to execute

        Returns:
            Action result
        """
        action_type = action.get("action", "answer")
        parameters = action.get("parameters", {})

        if action_type == "search_code":
            query = parameters.get("query", "")
            return self.search_tool._run(query=query)

        elif action_type == "read_file":
            path = parameters.get("path", "")
            return self.file_tool._run(operation="read", path=path)

        elif action_type == "write_file":
            path = parameters.get("path", "")
            content = parameters.get("content", "")
            return self.file_tool._run(operation="write", path=path, content=content)

        elif action_type == "run_command":
            command = parameters.get("command", "")
            return self.terminal_tool._run(command=command)

        else:
            # Just provide an answer
            return action.get("reasoning", "Action completed")

    async def synthesize_results(
        self, task: str, step_results: List[Dict[str, Any]]
    ) -> str:
        """
        Synthesize final answer from step results.

        Args:
            task: Original task
            step_results: Results from all steps

        Returns:
            Final answer
        """
        system_prompt = """You are an expert coding assistant providing a final answer.

Synthesize the results from all steps into a clear, comprehensive answer.
Include:
- What was accomplished
- Key findings or changes
- Any important details
- Next steps if applicable"""

        results_summary = "\n\n".join(
            [
                f"Step {i+1}: {r['step']}\n"
                f"Success: {r['success']}\n"
                f"Result: {r.get('result', 'N/A')}"
                for i, r in enumerate(step_results)
            ]
        )

        user_prompt = f"""Task: {task}

Results from execution:
{results_summary}

Provide a final answer summarizing what was accomplished."""

        response = await self.router.generate(
            prompt=user_prompt,
            system_prompt=system_prompt,
        )

        return response
