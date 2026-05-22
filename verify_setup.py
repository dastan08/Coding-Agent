"""Verify Phase 3 setup and dependencies."""

import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

sys.path.insert(0, str(Path(__file__).parent))

console = Console()


def check_imports():
    """Check if all required modules can be imported."""
    console.print("\n[bold cyan]Checking Imports...[/bold cyan]")

    imports = [
        ("langchain", "LangChain"),
        ("langchain_community", "LangChain Community"),
        ("langgraph", "LangGraph"),
        ("chromadb", "ChromaDB"),
        ("ollama", "Ollama"),
        ("pydantic", "Pydantic"),
        ("rich", "Rich"),
        ("click", "Click"),
    ]

    table = Table(title="Import Check")
    table.add_column("Package", style="cyan")
    table.add_column("Status", style="green")

    all_good = True
    for module, name in imports:
        try:
            __import__(module)
            table.add_row(name, "✅ OK")
        except ImportError as e:
            table.add_row(name, f"❌ Missing")
            all_good = False

    console.print(table)
    return all_good


def check_project_structure():
    """Check if all required files and directories exist."""
    console.print("\n[bold cyan]Checking Project Structure...[/bold cyan]")

    required_paths = [
        ("agent/__init__.py", "Agent module"),
        ("agent/state.py", "Agent state"),
        ("agent/planner.py", "Task planner"),
        ("agent/executor.py", "Task executor"),
        ("agent/orchestrator.py", "LangGraph orchestrator"),
        ("knowledge/indexer.py", "Repository indexer"),
        ("knowledge/retriever.py", "Code retriever"),
        ("tools/file_ops.py", "File operations"),
        ("tools/search.py", "Code search"),
        ("tools/terminal.py", "Terminal tool"),
        ("models/local.py", "Local model"),
        ("models/router.py", "Model router"),
        ("utils/config.py", "Configuration"),
        ("cli_agent.py", "Enhanced CLI"),
    ]

    table = Table(title="Project Structure")
    table.add_column("File", style="cyan")
    table.add_column("Status", style="green")

    all_good = True
    for path, description in required_paths:
        file_path = Path(path)
        if file_path.exists():
            table.add_row(description, "✅ Exists")
        else:
            table.add_row(description, "❌ Missing")
            all_good = False

    console.print(table)
    return all_good


def check_agent_components():
    """Check if agent components can be initialized."""
    console.print("\n[bold cyan]Checking Agent Components...[/bold cyan]")

    table = Table(title="Component Initialization")
    table.add_column("Component", style="cyan")
    table.add_column("Status", style="green")

    all_good = True

    try:
        from agent import CodingAgent

        agent = CodingAgent()
        table.add_row("CodingAgent", "✅ OK")

        # Check sub-components
        if hasattr(agent, "planner"):
            table.add_row("TaskPlanner", "✅ OK")
        else:
            table.add_row("TaskPlanner", "❌ Missing")
            all_good = False

        if hasattr(agent, "executor"):
            table.add_row("TaskExecutor", "✅ OK")
        else:
            table.add_row("TaskExecutor", "❌ Missing")
            all_good = False

        if hasattr(agent, "router"):
            table.add_row("ModelRouter", "✅ OK")
        else:
            table.add_row("ModelRouter", "❌ Missing")
            all_good = False

        if hasattr(agent, "retriever"):
            table.add_row("CodeRetriever", "✅ OK")
        else:
            table.add_row("CodeRetriever", "❌ Missing")
            all_good = False

    except Exception as e:
        table.add_row("CodingAgent", f"❌ Error: {e}")
        all_good = False

    console.print(table)
    return all_good


def check_ollama():
    """Check if Ollama is running and models are available."""
    console.print("\n[bold cyan]Checking Ollama...[/bold cyan]")

    table = Table(title="Ollama Status")
    table.add_column("Check", style="cyan")
    table.add_column("Status", style="green")

    all_good = True

    try:
        import ollama

        client = ollama.Client()

        # Check if Ollama is running
        try:
            models = client.list()
            table.add_row("Ollama Service", "✅ Running")

            # Check for required models
            model_list = []
            if isinstance(models, dict):
                model_list = models.get("models", [])
            elif isinstance(models, list):
                model_list = models

            model_names = [
                m.get("name") or m.get("model", "") for m in model_list if isinstance(m, dict)
            ]

            # Check primary model
            if any("qwen2.5-coder" in name for name in model_names):
                table.add_row("Primary Model (Qwen)", "✅ Available")
            else:
                table.add_row("Primary Model (Qwen)", "❌ Not found")
                console.print(
                    "[yellow]Run: ollama pull qwen2.5-coder:7b-instruct-q4_K_M[/yellow]"
                )
                all_good = False

            # Check embedding model
            if any("nomic-embed-text" in name for name in model_names):
                table.add_row("Embedding Model", "✅ Available")
            else:
                table.add_row("Embedding Model", "❌ Not found")
                console.print("[yellow]Run: ollama pull nomic-embed-text[/yellow]")
                all_good = False

        except Exception as e:
            table.add_row("Ollama Service", f"❌ Not running")
            console.print(f"[yellow]Error: {e}[/yellow]")
            console.print("[yellow]Make sure Ollama is running[/yellow]")
            all_good = False

    except ImportError:
        table.add_row("Ollama Package", "❌ Not installed")
        all_good = False

    console.print(table)
    return all_good


def check_rag():
    """Check if RAG system is set up."""
    console.print("\n[bold cyan]Checking RAG System...[/bold cyan]")

    table = Table(title="RAG Status")
    table.add_column("Check", style="cyan")
    table.add_column("Status", style="green")

    all_good = True

    try:
        from knowledge.retriever import CodeRetriever

        retriever = CodeRetriever()
        stats = retriever.get_stats()

        if stats.get("status") == "Ready":
            table.add_row("RAG System", "✅ Ready")
        else:
            table.add_row("RAG System", "⚠️  No index")
            all_good = False

        chunks = stats.get("total_chunks", 0)
        if chunks > 0:
            table.add_row("Indexed Chunks", f"✅ {chunks}")
        else:
            table.add_row("Indexed Chunks", "❌ 0 (not indexed)")
            console.print("[yellow]Run: python scripts/index_repo.py[/yellow]")
            all_good = False

    except Exception as e:
        table.add_row("RAG System", f"❌ Error: {e}")
        all_good = False

    console.print(table)
    return all_good


def main():
    """Run all verification checks."""
    console.print(Panel.fit(
        "[bold cyan]Phase 3 Setup Verification[/bold cyan]\n\n"
        "Checking if all components are properly set up...",
        border_style="cyan",
    ))

    results = []

    # Run all checks
    results.append(("Imports", check_imports()))
    results.append(("Project Structure", check_project_structure()))
    results.append(("Agent Components", check_agent_components()))
    results.append(("Ollama", check_ollama()))
    results.append(("RAG System", check_rag()))

    # Summary
    console.print("\n" + "=" * 60)
    console.print("\n[bold cyan]Summary:[/bold cyan]\n")

    all_passed = all(result[1] for result in results)

    for check, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        console.print(f"{status} - {check}")

    console.print()

    if all_passed:
        console.print(Panel.fit(
            "[bold green]✅ All checks passed![/bold green]\n\n"
            "Your Phase 3 setup is complete and ready to use.\n\n"
            "Next steps:\n"
            "1. Run: python test_quick.py\n"
            "2. Run: python test_phase3.py\n"
            "3. Try: python cli_agent.py -i",
            border_style="green",
        ))
    else:
        console.print(Panel.fit(
            "[bold yellow]⚠️  Some checks failed[/bold yellow]\n\n"
            "Please fix the issues above before proceeding.\n\n"
            "Common fixes:\n"
            "1. pip install -r requirements.txt\n"
            "2. ollama pull qwen2.5-coder:7b-instruct-q4_K_M\n"
            "3. python scripts/index_repo.py",
            border_style="yellow",
        ))


if __name__ == "__main__":
    main()
