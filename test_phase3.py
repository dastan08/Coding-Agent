"""Comprehensive Phase 3 testing suite."""

import asyncio
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

sys.path.insert(0, str(Path(__file__).parent))

from agent import CodingAgent
from agent.planner import TaskPlanner
from agent.executor import TaskExecutor
from knowledge.retriever import CodeRetriever

console = Console()


async def test_1_basic_chat():
    """Test 1: Basic chat with RAG."""
    console.print("\n[bold cyan]Test 1: Basic Chat with RAG[/bold cyan]")
    console.print("=" * 60)

    agent = CodingAgent()

    questions = [
        "What is the purpose of the TaskPlanner class?",
        "How does the repository indexer work?",
        "Explain the agent state management",
    ]

    for i, question in enumerate(questions, 1):
        console.print(f"\n[yellow]Question {i}:[/yellow] {question}")

        try:
            response = await agent.chat(question, use_rag=True)
            console.print(f"[green]✅ Response ({len(response)} chars):[/green]")
            console.print(f"[dim]{response[:200]}...[/dim]")
        except Exception as e:
            console.print(f"[red]❌ Error: {e}[/red]")

    console.print("\n[green]✅ Test 1 Complete[/green]")


async def test_2_task_classification():
    """Test 2: Task classification."""
    console.print("\n[bold cyan]Test 2: Task Classification[/bold cyan]")
    console.print("=" * 60)

    planner = TaskPlanner()

    test_tasks = [
        ("How does async/await work?", "question"),
        ("Create a function to validate emails", "code_generation"),
        ("Refactor the indexer to use async", "refactor"),
        ("Fix the bug in the search tool", "debug"),
        ("Review the executor code", "review"),
    ]

    for task, expected_type in test_tasks:
        task_type = planner.classify_task(task)
        status = "✅" if task_type == expected_type else "❌"
        console.print(f"{status} Task: {task[:40]}...")
        console.print(f"   Expected: {expected_type}, Got: {task_type}")

    console.print("\n[green]✅ Test 2 Complete[/green]")


async def test_3_planning():
    """Test 3: Task planning."""
    console.print("\n[bold cyan]Test 3: Task Planning[/bold cyan]")
    console.print("=" * 60)

    planner = TaskPlanner()

    tasks = [
        "Add error handling to the file operations tool",
        "Create a new search feature for finding functions",
        "Explain how the LangGraph orchestrator works",
    ]

    for task in tasks:
        console.print(f"\n[yellow]Task:[/yellow] {task}")

        try:
            plan = await planner.create_plan(task)
            console.print(f"[green]✅ Created plan with {len(plan)} steps:[/green]")
            for i, step in enumerate(plan, 1):
                console.print(f"   {i}. {step}")

            complexity = planner.estimate_complexity(plan)
            console.print(f"   Complexity: {complexity}")
        except Exception as e:
            console.print(f"[red]❌ Error: {e}[/red]")

    console.print("\n[green]✅ Test 3 Complete[/green]")


async def test_4_rag_retrieval():
    """Test 4: RAG retrieval."""
    console.print("\n[bold cyan]Test 4: RAG Retrieval[/bold cyan]")
    console.print("=" * 60)

    retriever = CodeRetriever()

    # Check if index exists
    stats = retriever.get_stats()
    console.print(f"Index status: {stats.get('status', 'Unknown')}")
    console.print(f"Total chunks: {stats.get('total_chunks', 0)}")

    if stats.get('total_chunks', 0) == 0:
        console.print("[yellow]⚠️  No index found. Run: python scripts/index_repo.py[/yellow]")
        return

    queries = [
        "configuration settings",
        "file operations and safety",
        "agent orchestration workflow",
    ]

    for query in queries:
        console.print(f"\n[yellow]Query:[/yellow] {query}")

        try:
            results = retriever.search(query, n_results=3)
            console.print(f"[green]✅ Found {len(results)} results[/green]")

            for i, result in enumerate(results[:2], 1):
                metadata = result['metadata']
                console.print(f"   {i}. {metadata['file_path']}:{metadata['start_line']}-{metadata['end_line']}")
        except Exception as e:
            console.print(f"[red]❌ Error: {e}[/red]")

    console.print("\n[green]✅ Test 4 Complete[/green]")


async def test_5_autonomous_simple():
    """Test 5: Simple autonomous task."""
    console.print("\n[bold cyan]Test 5: Simple Autonomous Task[/bold cyan]")
    console.print("=" * 60)

    agent = CodingAgent()

    task = "Explain what the TaskExecutor class does"
    console.print(f"[yellow]Task:[/yellow] {task}")

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task_id = progress.add_task("Running autonomous task...", total=None)

            result = await agent.run(task)

            progress.update(task_id, description="✅ Complete!", completed=True)

        if result["success"]:
            console.print(f"\n[green]✅ Task completed successfully![/green]")
            console.print(f"Task type: {result['task_type']}")
            console.print(f"Steps in plan: {len(result.get('plan', []))}")
            console.print(f"Steps completed: {result['steps_completed']}")
            console.print(f"\nPlan:")
            for i, step in enumerate(result.get('plan', []), 1):
                console.print(f"  {i}. {step}")
            console.print(f"\nFinal answer preview:")
            console.print(f"[dim]{result['final_answer'][:300]}...[/dim]")
        else:
            console.print(f"[red]❌ Task failed: {result.get('error')}[/red]")

    except Exception as e:
        console.print(f"[red]❌ Error: {e}[/red]")

    console.print("\n[green]✅ Test 5 Complete[/green]")


async def test_6_autonomous_complex():
    """Test 6: Complex autonomous task."""
    console.print("\n[bold cyan]Test 6: Complex Autonomous Task[/bold cyan]")
    console.print("=" * 60)

    agent = CodingAgent()

    task = "Analyze the agent architecture and explain how the different components work together"
    console.print(f"[yellow]Task:[/yellow] {task}")

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task_id = progress.add_task("Running complex autonomous task...", total=None)

            result = await agent.run(task)

            progress.update(task_id, description="✅ Complete!", completed=True)

        if result["success"]:
            console.print(f"\n[green]✅ Task completed successfully![/green]")
            console.print(f"Task type: {result['task_type']}")
            console.print(f"Steps completed: {result['steps_completed']}/{len(result.get('plan', []))}")
            console.print(f"\nExecution plan:")
            for i, step in enumerate(result.get('plan', []), 1):
                console.print(f"  {i}. {step}")
        else:
            console.print(f"[red]❌ Task failed: {result.get('error')}[/red]")

    except Exception as e:
        console.print(f"[red]❌ Error: {e}[/red]")

    console.print("\n[green]✅ Test 6 Complete[/green]")


async def test_7_model_routing():
    """Test 7: Model routing."""
    console.print("\n[bold cyan]Test 7: Model Routing[/bold cyan]")
    console.print("=" * 60)

    agent = CodingAgent()

    # Check model info
    info = agent.router.get_active_model_info()
    console.print(f"Local model: {info['local_model'].get('name', 'Unknown')}")
    console.print(f"Claude available: {info['claude_available']}")

    # Test complexity assessment
    from models.router import TaskComplexity

    test_cases = [
        ("What is Python?", TaskComplexity.SIMPLE),
        ("Refactor the code to use async/await", TaskComplexity.MEDIUM),
        ("Design a scalable microservices architecture", TaskComplexity.COMPLEX),
    ]

    for task, expected in test_cases:
        complexity = agent.router.assess_complexity(task)
        status = "✅" if complexity == expected else "❌"
        console.print(f"{status} Task: {task[:40]}...")
        console.print(f"   Expected: {expected.value}, Got: {complexity.value}")

    console.print("\n[green]✅ Test 7 Complete[/green]")


async def test_8_error_handling():
    """Test 8: Error handling."""
    console.print("\n[bold cyan]Test 8: Error Handling[/bold cyan]")
    console.print("=" * 60)

    agent = CodingAgent()

    # Test with invalid/edge cases
    edge_cases = [
        "",  # Empty task
        "a" * 1000,  # Very long task
        "🤖💻🚀",  # Emoji only
    ]

    for i, task in enumerate(edge_cases, 1):
        console.print(f"\n[yellow]Edge case {i}:[/yellow] {task[:50]}...")

        try:
            if not task.strip():
                console.print("[dim]Skipping empty task[/dim]")
                continue

            response = await agent.chat(task, use_rag=False)
            console.print(f"[green]✅ Handled gracefully ({len(response)} chars)[/green]")
        except Exception as e:
            console.print(f"[yellow]⚠️  Exception (expected): {type(e).__name__}[/yellow]")

    console.print("\n[green]✅ Test 8 Complete[/green]")


async def run_all_tests():
    """Run all tests."""
    console.print(Panel.fit(
        """[bold cyan]Phase 3 Comprehensive Test Suite[/bold cyan]

Testing:
1. Basic chat with RAG
2. Task classification
3. Task planning
4. RAG retrieval
5. Simple autonomous task
6. Complex autonomous task
7. Model routing
8. Error handling
""",
        border_style="cyan",
    ))

    tests = [
        test_1_basic_chat,
        test_2_task_classification,
        test_3_planning,
        test_4_rag_retrieval,
        test_5_autonomous_simple,
        test_6_autonomous_complex,
        test_7_model_routing,
        test_8_error_handling,
    ]

    for test in tests:
        try:
            await test()
        except Exception as e:
            console.print(f"\n[red]❌ Test failed with exception: {e}[/red]")

    console.print("\n" + "=" * 60)
    console.print(Panel.fit(
        "[bold green]✅ All Tests Complete![/bold green]\n\n"
        "Review the results above to verify Phase 3 functionality.",
        border_style="green",
    ))


if __name__ == "__main__":
    asyncio.run(run_all_tests())
