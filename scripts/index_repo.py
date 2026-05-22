"""Script to index a repository for semantic search."""

import sys
from pathlib import Path

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from knowledge.indexer import RepositoryIndexer
from utils import get_logger

console = Console()
logger = get_logger(__name__)


@click.command()
@click.option(
    "--path",
    "-p",
    type=click.Path(exists=True),
    default=".",
    help="Path to repository to index",
)
@click.option(
    "--force",
    "-f",
    is_flag=True,
    help="Force re-index (clear existing index)",
)
def main(path: str, force: bool):
    """
    Index a repository for semantic code search.

    Examples:
        python scripts/index_repo.py
        python scripts/index_repo.py --path /path/to/repo
        python scripts/index_repo.py --force
    """
    console.print("\n[bold cyan]Repository Indexer[/bold cyan]\n")

    repo_path = Path(path).resolve()
    console.print(f"📁 Repository: [yellow]{repo_path}[/yellow]")

    if force:
        console.print("🔄 Force re-index enabled\n")

    # Initialize indexer
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("Initializing indexer...", total=None)

        indexer = RepositoryIndexer(repo_path)

        progress.update(task, description="Indexing repository...")

        # Index repository
        stats = indexer.index_repository(force_reindex=force)

        progress.update(task, description="✅ Indexing complete!", completed=True)

    # Display results
    console.print()
    table = Table(title="Indexing Results")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("Total Files Found", str(stats["total_files"]))
    table.add_row("Successfully Indexed", str(stats["indexed_files"]))
    table.add_row("Failed", str(stats["failed_files"]))
    table.add_row("Total Code Chunks", str(stats["total_chunks"]))

    console.print(table)
    console.print()

    # Show collection stats
    collection_stats = indexer.get_stats()
    console.print(f"📊 Collection: [cyan]{collection_stats['collection_name']}[/cyan]")
    console.print(f"📦 Total chunks in database: [green]{collection_stats['total_chunks']}[/green]")
    console.print()

    console.print("[bold green]✅ Repository indexed successfully![/bold green]")
    console.print("\n[dim]You can now use semantic code search in the agent.[/dim]\n")


if __name__ == "__main__":
    main()
