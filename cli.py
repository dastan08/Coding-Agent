"""Command-line interface for the AI coding agent."""

import asyncio
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from models import LocalModel, ModelRouter
from utils import get_logger, settings

console = Console()
logger = get_logger(__name__)


class SimpleCLI:
    """Simple CLI for the coding agent."""

    def __init__(self):
        """Initialize CLI."""
        self.router = ModelRouter()
        self.local_model = LocalModel()

    async def chat(self, message: str, stream: bool = True):
        """
        Send a message and get response.

        Args:
            message: User message
            stream: Stream response
        """
        try:
            # System prompt for coding tasks
            system_prompt = """You are an expert AI coding assistant.
You help developers with:
- Code explanation and analysis
- Writing clean, efficient code
- Debugging and troubleshooting
- Code review and best practices
- Architecture and design patterns

Always provide clear, concise, and accurate responses.
Include code examples when helpful.
Explain your reasoning."""

            if stream:
                # Stream response
                console.print("\n[bold cyan]Assistant:[/bold cyan]\n")

                response_text = ""
                async for chunk in self.router.stream(message, system_prompt):
                    console.print(chunk, end="")
                    response_text += chunk

                console.print("\n")
                return response_text
            else:
                # Non-streaming response
                response = await self.router.generate(message, system_prompt)

                console.print("\n[bold cyan]Assistant:[/bold cyan]\n")
                console.print(Markdown(response))
                console.print()

                return response

        except Exception as e:
            logger.error(f"Chat failed: {e}")
            console.print(f"\n[bold red]Error:[/bold red] {e}\n")
            return None


@click.command()
@click.argument("message", required=False)
@click.option("--stream/--no-stream", default=True, help="Stream response")
@click.option("--interactive", "-i", is_flag=True, help="Interactive mode")
@click.option("--model-info", is_flag=True, help="Show model information")
def main(message, stream, interactive, model_info):
    """
    AI Coding Agent CLI

    Examples:
        python cli.py "Explain how async/await works in Python"
        python cli.py -i  # Interactive mode
        python cli.py --model-info  # Show model info
    """
    cli = SimpleCLI()

    # Show model info
    if model_info:
        info = cli.router.get_active_model_info()
        console.print(Panel.fit(
            f"""[bold]Active Models[/bold]

[cyan]Local Model:[/cyan]
  Name: {info['local_model'].get('name', 'Unknown')}
  Context: {info['local_model'].get('context_length', 'Unknown')} tokens

[cyan]Claude Available:[/cyan] {info['claude_available']}
{f"  Model: {info.get('claude_model', 'N/A')}" if info['claude_available'] else ''}
""",
            title="Model Information",
            border_style="cyan",
        ))
        return

    # Interactive mode
    if interactive:
        console.print(Panel.fit(
            """[bold cyan]AI Coding Agent - Interactive Mode[/bold cyan]

Type your questions or requests.
Type 'exit' or 'quit' to end the session.
Type 'clear' to clear the screen.
""",
            border_style="cyan",
        ))

        while True:
            try:
                user_input = console.input("\n[bold green]You:[/bold green] ")

                if user_input.lower() in ["exit", "quit"]:
                    console.print("\n[bold cyan]Goodbye![/bold cyan]\n")
                    break

                if user_input.lower() == "clear":
                    console.clear()
                    continue

                if not user_input.strip():
                    continue

                # Process message
                asyncio.run(cli.chat(user_input, stream=stream))

            except KeyboardInterrupt:
                console.print("\n\n[bold cyan]Goodbye![/bold cyan]\n")
                break
            except Exception as e:
                console.print(f"\n[bold red]Error:[/bold red] {e}\n")

        return

    # Single message mode
    if not message:
        console.print("[bold red]Error:[/bold red] Please provide a message or use -i for interactive mode\n")
        console.print("Usage: python cli.py 'Your question here'\n")
        sys.exit(1)

    # Process single message
    console.print(Panel.fit(
        f"[bold]{message}[/bold]",
        title="Your Question",
        border_style="green",
    ))

    asyncio.run(cli.chat(message, stream=stream))


if __name__ == "__main__":
    main()
