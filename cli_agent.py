"""Enhanced CLI with autonomous agent capabilities."""

import asyncio
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.live import Live
from rich.markdown import Markdown
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

sys.path.insert(0, str(Path(__file__).parent))

from agent import CodingAgent
from utils import get_logger

console = Console()
logger = get_logger(__name__)


@click.command()
@click.argument("task", required=False)
@click.option("--autonomous", "-a", is_flag=True, help="Run in autonomous mode")
@click.option("--interactive", "-i", is_flag=True, help="Interactive chat mode")
@click.option("--no-rag", is_flag=True, help="Disable RAG context retrieval")
def main(task, autonomous, interactive, no_rag):
    """
    AI Coding Agent with Autonomous Capabilities

    Examples:
        # Simple question
        python cli_agent.py "How does the configuration system work?"

        # Autonomous task execution
        python cli_agent.py --autonomous "Add error handling to all API endpoints"

        # Interactive mode
        python cli_agent.py -i
    """
    agent = CodingAgent()

    # Interactive mode
    if interactive:
        asyncio.run(interactive_mode(agent, use_rag=not no_rag))
        return

    # Require task
    if not task:
        console.print("[bold red]Error:[/bold red] Please provide a task\n")
        console.print("Usage: python cli_agent.py 'Your task here'\n")
        console.print("Or use -i for interactive mode\n")
        sys.exit(1)

    # Autonomous mode
    if autonomous:
        asyncio.run(autonomous_mode(agent, task))
    else:
        # Simple chat mode
        asyncio.run(chat_mode(agent, task, use_rag=not no_rag))


async def chat_mode(agent: CodingAgent, message: str, use_rag: bool = True):
    """
    Simple chat mode.

    Args:
        agent: Coding agent
        message: User message
        use_rag: Use RAG for context
    """
    console.print(Panel.fit(
        f"[bold]{message}[/bold]",
        title="Your Question",
        border_style="green",
    ))

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("Thinking...", total=None)

        response = await agent.chat(message, use_rag=use_rag)

        progress.update(task, description="✅ Done!", completed=True)

    console.print("\n[bold cyan]Assistant:[/bold cyan]\n")
    console.print(Markdown(response))
    console.print()


async def autonomous_mode(agent: CodingAgent, task: str):
    """
    Autonomous task execution mode.

    Args:
        agent: Coding agent
        task: Task to execute
    """
    console.print(Panel.fit(
        f"""[bold cyan]Autonomous Mode[/bold cyan]

Task: [yellow]{task}[/yellow]

The agent will:
1. Understand the task
2. Create a plan
3. Execute steps autonomously
4. Review and finalize
""",
        border_style="cyan",
    ))

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task_id = progress.add_task("Starting autonomous execution...", total=None)

        result = await agent.run(task)

        progress.update(task_id, description="✅ Execution complete!", completed=True)

    # Display results
    console.print()

    if result["success"]:
        # Show plan
        console.print(Panel.fit(
            "\n".join([f"{i+1}. {step}" for i, step in enumerate(result.get("plan", []))]),
            title="📋 Execution Plan",
            border_style="blue",
        ))
        console.print()

        # Show final answer
        console.print(Panel.fit(
            Markdown(result["final_answer"] or "Task completed"),
            title="✅ Final Result",
            border_style="green",
        ))

        # Show stats
        console.print()
        console.print(f"[dim]Task Type: {result.get('task_type')}[/dim]")
        console.print(f"[dim]Steps Completed: {result.get('steps_completed')}/{len(result.get('plan', []))}[/dim]")

    else:
        console.print(Panel.fit(
            f"[bold red]Error:[/bold red] {result.get('error')}",
            title="❌ Execution Failed",
            border_style="red",
        ))

    console.print()


async def interactive_mode(agent: CodingAgent, use_rag: bool = True):
    """
    Interactive chat mode.

    Args:
        agent: Coding agent
        use_rag: Use RAG for context
    """
    console.print(Panel.fit(
        """[bold cyan]AI Coding Agent - Interactive Mode[/bold cyan]

Commands:
  /auto <task>  - Run task autonomously
  /rag on/off   - Toggle RAG context
  /clear        - Clear screen
  /exit         - Exit

Just type your question or task to chat!
""",
        border_style="cyan",
    ))

    rag_enabled = use_rag

    while True:
        try:
            user_input = console.input("\n[bold green]You:[/bold green] ")

            if not user_input.strip():
                continue

            # Handle commands
            if user_input.startswith("/"):
                command = user_input[1:].lower().strip()

                if command in ["exit", "quit"]:
                    console.print("\n[bold cyan]Goodbye![/bold cyan]\n")
                    break

                elif command == "clear":
                    console.clear()
                    continue

                elif command.startswith("auto "):
                    task = command[5:].strip()
                    await autonomous_mode(agent, task)
                    continue

                elif command == "rag on":
                    rag_enabled = True
                    console.print("[dim]✅ RAG enabled[/dim]")
                    continue

                elif command == "rag off":
                    rag_enabled = False
                    console.print("[dim]❌ RAG disabled[/dim]")
                    continue

                else:
                    console.print(f"[red]Unknown command: {command}[/red]")
                    continue

            # Regular chat
            console.print("\n[bold cyan]Assistant:[/bold cyan]\n")

            response = ""
            async for chunk in agent.router.stream(
                user_input,
                system_prompt="You are an expert AI coding assistant.",
            ):
                console.print(chunk, end="")
                response += chunk

            console.print("\n")

        except KeyboardInterrupt:
            console.print("\n\n[bold cyan]Goodbye![/bold cyan]\n")
            break
        except Exception as e:
            console.print(f"\n[bold red]Error:[/bold red] {e}\n")


if __name__ == "__main__":
    main()
