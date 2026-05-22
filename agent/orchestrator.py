"""LangGraph-based agent orchestrator for autonomous coding."""

from typing import Dict, List, Optional

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.graph import END, StateGraph

from knowledge.retriever import CodeRetriever
from models import ModelRouter
from utils import get_logger, settings

from .executor import TaskExecutor
from .planner import TaskPlanner
from .state import AgentState

logger = get_logger(__name__)


class CodingAgent:
    """Autonomous coding agent using LangGraph."""

    def __init__(self):
        """Initialize coding agent."""
        self.router = ModelRouter()
        self.retriever = CodeRetriever()
        self.planner = TaskPlanner()
        self.executor = TaskExecutor()

        # Build the graph
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """
        Build the LangGraph workflow.

        Returns:
            Compiled state graph
        """
        # Create graph
        workflow = StateGraph(AgentState)

        # Add nodes
        workflow.add_node("understand", self._understand_task)
        workflow.add_node("plan", self._plan_task)
        workflow.add_node("gather_context", self._gather_context)
        workflow.add_node("execute", self._execute_task)
        workflow.add_node("review", self._review_results)
        workflow.add_node("finalize", self._finalize)

        # Define edges
        workflow.set_entry_point("understand")
        workflow.add_edge("understand", "gather_context")
        workflow.add_edge("gather_context", "plan")
        workflow.add_edge("plan", "execute")
        workflow.add_edge("execute", "review")

        # Conditional edge from review
        workflow.add_conditional_edges(
            "review",
            self._should_continue,
            {
                "continue": "execute",  # Try again
                "finalize": "finalize",  # Done
            },
        )

        workflow.add_edge("finalize", END)

        # Compile
        return workflow.compile()

    async def _understand_task(self, state: AgentState) -> AgentState:
        """
        Understand the task and classify it.

        Args:
            state: Current state

        Returns:
            Updated state
        """
        logger.info("Understanding task...")

        task = state["task"]
        task_type = self.planner.classify_task(task)

        state["task_type"] = task_type
        state["iteration_count"] = 0
        state["should_continue"] = True
        state["tools_used"] = []
        state["files_modified"] = []
        state["commands_executed"] = []

        logger.info(f"Task type: {task_type}")

        return state

    async def _gather_context(self, state: AgentState) -> AgentState:
        """
        Gather relevant context from the repository.

        Args:
            state: Current state

        Returns:
            Updated state
        """
        logger.info("Gathering context...")

        task = state["task"]

        # Search for relevant code
        try:
            context = self.retriever.get_context_for_query(task, max_tokens=1000)
            state["relevant_code"] = context
            logger.info(f"Found relevant context ({len(context)} chars)")
        except Exception as e:
            logger.warning(f"Failed to gather context: {e}")
            state["relevant_code"] = None

        return state

    async def _plan_task(self, state: AgentState) -> AgentState:
        """
        Create a plan for the task.

        Args:
            state: Current state

        Returns:
            Updated state
        """
        logger.info("Planning task...")

        task = state["task"]
        context = state.get("relevant_code", "")

        # Create plan
        plan = await self.planner.create_plan(task, context)

        state["plan"] = plan
        state["current_step"] = 0
        state["max_steps"] = min(len(plan), settings.max_iterations)

        logger.info(f"Created plan with {len(plan)} steps")
        for i, step in enumerate(plan, 1):
            logger.info(f"  {i}. {step}")

        return state

    async def _execute_task(self, state: AgentState) -> AgentState:
        """
        Execute the current step of the plan.

        Args:
            state: Current state

        Returns:
            Updated state
        """
        current_step = state["current_step"]
        plan = state["plan"]

        if current_step >= len(plan):
            state["should_continue"] = False
            return state

        step = plan[current_step]
        logger.info(f"Executing step {current_step + 1}/{len(plan)}: {step}")

        # Get previous results
        previous_results = []
        for msg in state.get("messages", []):
            if isinstance(msg, AIMessage):
                previous_results.append(msg.content)

        # Execute step
        result = await self.executor.execute_step(
            step=step,
            task=state["task"],
            context=state.get("relevant_code", ""),
            previous_results=previous_results,
        )

        # Update state
        state["current_step"] = current_step + 1
        state["iteration_count"] = state.get("iteration_count", 0) + 1

        # Add result to messages
        messages = state.get("messages", [])
        messages.append(
            AIMessage(
                content=f"Step {current_step + 1}: {step}\nResult: {result.get('result', 'N/A')}"
            )
        )
        state["messages"] = messages

        return state

    async def _review_results(self, state: AgentState) -> AgentState:
        """
        Review the results and decide if we should continue.

        Args:
            state: Current state

        Returns:
            Updated state
        """
        logger.info("Reviewing results...")

        current_step = state["current_step"]
        max_steps = state["max_steps"]
        iteration_count = state["iteration_count"]

        # Check stopping conditions
        if current_step >= len(state["plan"]):
            logger.info("All steps completed")
            state["should_continue"] = False
        elif iteration_count >= settings.max_iterations:
            logger.info("Max iterations reached")
            state["should_continue"] = False
        else:
            state["should_continue"] = True

        return state

    def _should_continue(self, state: AgentState) -> str:
        """
        Decide whether to continue or finalize.

        Args:
            state: Current state

        Returns:
            Next node name
        """
        if state.get("should_continue", False):
            return "continue"
        else:
            return "finalize"

    async def _finalize(self, state: AgentState) -> AgentState:
        """
        Finalize and create final answer.

        Args:
            state: Current state

        Returns:
            Updated state
        """
        logger.info("Finalizing results...")

        # Extract step results from messages
        step_results = []
        for i, msg in enumerate(state.get("messages", [])):
            if isinstance(msg, AIMessage):
                step_results.append(
                    {
                        "step": f"Step {i+1}",
                        "success": True,
                        "result": msg.content,
                    }
                )

        # Synthesize final answer
        final_answer = await self.executor.synthesize_results(state["task"], step_results)

        state["final_answer"] = final_answer

        logger.info("Task complete!")

        return state

    async def run(self, task: str) -> Dict:
        """
        Run the agent on a task.

        Args:
            task: Task description

        Returns:
            Final state with results
        """
        logger.info(f"Starting task: {task}")

        # Initialize state
        initial_state: AgentState = {
            "messages": [HumanMessage(content=task)],
            "task": task,
            "task_type": "",
            "plan": [],
            "current_step": 0,
            "max_steps": settings.max_iterations,
            "tools_used": [],
            "files_modified": [],
            "commands_executed": [],
            "relevant_code": None,
            "workspace_path": str(settings.workspace_root),
            "final_answer": None,
            "error": None,
            "needs_approval": False,
            "iteration_count": 0,
            "should_continue": True,
        }

        # Run the graph
        try:
            final_state = await self.graph.ainvoke(initial_state)

            return {
                "success": True,
                "task": task,
                "task_type": final_state.get("task_type"),
                "plan": final_state.get("plan"),
                "steps_completed": final_state.get("current_step"),
                "final_answer": final_state.get("final_answer"),
                "error": None,
            }

        except Exception as e:
            logger.error(f"Agent execution failed: {e}")
            return {
                "success": False,
                "task": task,
                "error": str(e),
                "final_answer": None,
            }

    async def chat(self, message: str, use_rag: bool = True) -> str:
        """
        Simple chat interface (non-autonomous).

        Args:
            message: User message
            use_rag: Whether to use RAG for context

        Returns:
            Response
        """
        context = ""
        if use_rag:
            try:
                context = self.retriever.get_context_for_query(message, max_tokens=800)
            except Exception as e:
                logger.warning(f"RAG failed: {e}")

        system_prompt = """You are an expert AI coding assistant.
You help developers with code, debugging, architecture, and best practices.

Always provide clear, accurate, and helpful responses."""

        if context:
            system_prompt += f"\n\nRelevant code from the repository:\n{context}"

        response = await self.router.generate(
            prompt=message,
            system_prompt=system_prompt,
        )

        return response
