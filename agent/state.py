"""Agent state management for LangGraph."""

from typing import Annotated, List, Optional, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """State for the coding agent."""

    # Messages (conversation history)
    messages: Annotated[List[BaseMessage], add_messages]

    # Task information
    task: str
    task_type: str  # "question", "code_generation", "refactor", "debug", "review"

    # Planning
    plan: List[str]  # List of steps
    current_step: int
    max_steps: int

    # Execution
    tools_used: List[str]
    files_modified: List[str]
    commands_executed: List[str]

    # Context
    relevant_code: Optional[str]  # From RAG
    workspace_path: str

    # Results
    final_answer: Optional[str]
    error: Optional[str]
    needs_approval: bool

    # Iteration control
    iteration_count: int
    should_continue: bool
