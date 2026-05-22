"""Check if Ollama is using GPU."""

import subprocess
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

sys.path.insert(0, str(Path(__file__).parent))

console = Console()


def check_ollama_gpu():
    """Check Ollama GPU configuration."""
    console.print("\n[bold cyan]Checking Ollama GPU Configuration[/bold cyan]\n")

    # Check model info
    try:
        result = subprocess.run(
            ["ollama", "show", "qwen2.5-coder:7b-instruct-q4_K_M"],
            capture_output=True,
            text=True,
        )

        console.print("[yellow]Model Information:[/yellow]")
        console.print(result.stdout)

    except Exception as e:
        console.print(f"[red]Error checking model: {e}[/red]")

    # Check Ollama process
    try:
        result = subprocess.run(
            ["ollama", "ps"],
            capture_output=True,
            text=True,
        )

        console.print("\n[yellow]Running Models:[/yellow]")
        console.print(result.stdout if result.stdout else "No models currently loaded")

    except Exception as e:
        console.print(f"[red]Error checking processes: {e}[/red]")

    # Test inference speed
    console.print("\n[yellow]Testing Inference Speed...[/yellow]")

    import time

    start = time.time()

    try:
        result = subprocess.run(
            [
                "ollama",
                "run",
                "qwen2.5-coder:7b-instruct-q4_K_M",
                "Say 'Hello' in one word",
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )

        elapsed = time.time() - start

        console.print(f"\n[green]Response time: {elapsed:.2f}s[/green]")
        console.print(f"Response: {result.stdout[:100]}")

        # Estimate tokens/sec (rough)
        # Assuming ~10 tokens in response
        tokens = 10
        tok_per_sec = tokens / elapsed if elapsed > 0 else 0

        console.print(f"\n[cyan]Estimated speed: {tok_per_sec:.1f} tokens/sec[/cyan]")

        if tok_per_sec < 10:
            console.print(
                "\n[red]⚠️  SLOW! Likely running on CPU[/red]"
            )
            console.print("[yellow]Expected GPU speed: 15-25 tok/s[/yellow]")
            console.print("[yellow]Current speed suggests CPU usage[/yellow]")
        else:
            console.print("\n[green]✅ Speed looks good! Likely using GPU[/green]")

    except Exception as e:
        console.print(f"[red]Error testing inference: {e}[/red]")

    # Recommendations
    console.print("\n" + "=" * 60)
    console.print(Panel.fit(
        """[bold cyan]GPU Acceleration Tips[/bold cyan]

For AMD RX 9060 XT:

1. **Check GPU Driver:**
   - Ensure latest AMD drivers installed
   - Adrenalin 23.x or newer

2. **Enable ROCm in Ollama:**
   ```powershell
   Stop-Service Ollama
   [System.Environment]::SetEnvironmentVariable('OLLAMA_GPU_DRIVER', 'rocm', 'Machine')
   Start-Service Ollama
   ```

3. **Verify in Task Manager:**
   - Run a query
   - Check GPU usage in Task Manager
   - Should see GPU activity

4. **Alternative: Use CPU Optimizations:**
   If GPU doesn't work, optimize CPU:
   - Increase threads: OLLAMA_NUM_THREAD=12
   - Reduce context: OLLAMA_NUM_CTX=4096

5. **Check Ollama Logs:**
   - Look for GPU initialization messages
   - Check if ROCm is detected
""",
        border_style="cyan",
    ))


if __name__ == "__main__":
    check_ollama_gpu()
