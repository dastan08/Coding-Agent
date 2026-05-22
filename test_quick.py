"""Quick test script for Phase 3 components."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from rich.console import Console
from agent import CodingAgent

console = Console()


async def quick_test():
    """Quick test of the autonomous agent."""
    console.print("\n[bold cyan]Quick Phase 3 Test[/bold cyan]\n")

    agent = CodingAgent()

    # Test 1: Simple chat
    console.print("[yellow]Test 1: Simple Chat[/yellow]")
    response = await agent.chat("What is the CodingAgent class?")
    console.print(f"✅ Response: {response[:150]}...\n")

    # Test 2: Check components
    console.print("[yellow]Test 2: Component Check[/yellow]")
    console.print(f"✅ Planner: {type(agent.planner).__name__}")
    console.print(f"✅ Executor: {type(agent.executor).__name__}")
    console.print(f"✅ Router: {type(agent.router).__name__}")
    console.print(f"✅ Retriever: {type(agent.retriever).__name__}\n")

    # Test 3: Task classification
    console.print("[yellow]Test 3: Task Classification[/yellow]")
    tasks = [
        "How does X work?",
        "Create a function",
        "Fix the bug",
    ]
    for task in tasks:
        task_type = agent.planner.classify_task(task)
        console.print(f"✅ '{task}' → {task_type}")

    console.print("\n[yellow]Test 4: Simple Autonomous Task[/yellow]")
    console.print("Running: 'Explain what the agent state management does'\n")

    result = await agent.run("Explain what the agent state management does")

    if result["success"]:
        console.print(f"[green]✅ Success![/green]")
        console.print(f"Task type: {result['task_type']}")
        console.print(f"Plan steps: {len(result.get('plan', []))}")
        console.print(f"Steps completed: {result['steps_completed']}")
        console.print(f"\nPlan:")
        for i, step in enumerate(result.get('plan', []), 1):
            console.print(f"  {i}. {step}")
        console.print(f"\nAnswer preview:")
        console.print(f"{result['final_answer'][:300]}...")
    else:
        console.print(f"[red]❌ Failed: {result.get('error')}[/red]")

    console.print("\n[bold green]✅ Quick test complete![/bold green]\n")


if __name__ == "__main__":
    asyncio.run(quick_test())
