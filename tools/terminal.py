"""Terminal execution tool with safety checks."""

import subprocess
from typing import Optional

from langchain.tools import BaseTool
from pydantic import BaseModel, Field

from utils import get_logger, settings
from utils.safety import safety_validator

logger = get_logger(__name__)


class TerminalInput(BaseModel):
    """Input for terminal command execution."""

    command: str = Field(description="Command to execute")
    timeout: int = Field(default=30, description="Timeout in seconds")
    require_approval: bool = Field(
        default=True, description="Whether to require user approval"
    )


class TerminalTool(BaseTool):
    """Tool for executing terminal commands safely."""

    name: str = "terminal"
    description: str = """
    Execute terminal commands safely.
    
    Use this to:
    - Run tests
    - Check git status
    - List files
    - Run build commands
    - Execute scripts
    
    IMPORTANT: Dangerous commands will require user approval.
    """

    def _run(
        self,
        command: str,
        timeout: int = 30,
        require_approval: bool = True,
    ) -> str:
        """
        Execute a terminal command.

        Args:
            command: Command to execute
            timeout: Timeout in seconds
            require_approval: Whether to require approval for dangerous commands

        Returns:
            Command output or error message
        """
        try:
            # Validate command
            is_safe, reason = safety_validator.validate_command(command)

            if not is_safe:
                if require_approval:
                    return f"⚠️  Command requires approval: {reason}\n\nCommand: {command}\n\nPlease run manually if needed."
                else:
                    return f"❌ Command blocked: {reason}"

            # Execute command
            logger.info(f"Executing command: {command}")

            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=str(settings.workspace_root),
            )

            # Format output
            output_parts = []

            if result.stdout:
                output_parts.append("STDOUT:")
                output_parts.append(result.stdout)

            if result.stderr:
                output_parts.append("\nSTDERR:")
                output_parts.append(result.stderr)

            if result.returncode != 0:
                output_parts.append(f"\n❌ Exit code: {result.returncode}")
            else:
                output_parts.append(f"\n✅ Exit code: 0")

            return "\n".join(output_parts)

        except subprocess.TimeoutExpired:
            logger.error(f"Command timed out: {command}")
            return f"❌ Command timed out after {timeout} seconds"

        except Exception as e:
            logger.error(f"Command execution failed: {e}")
            return f"❌ Error: {str(e)}"

    async def _arun(
        self,
        command: str,
        timeout: int = 30,
        require_approval: bool = True,
    ) -> str:
        """Async version of _run."""
        return self._run(command, timeout, require_approval)
