"""Safety checks and validation for agent operations."""

import re
from pathlib import Path
from typing import List, Optional, Tuple

from .config import settings
from .logger import get_logger

logger = get_logger(__name__)


class SecurityError(Exception):
    """Raised when a security violation is detected."""

    pass


class SafetyValidator:
    """Validates operations for safety and security."""

    # Dangerous command patterns
    DANGEROUS_COMMANDS = {
        r"\brm\s+-rf\b",
        r"\bdel\s+/[fF]\b",
        r"\bformat\b",
        r"\bdd\s+if=",
        r"\bsudo\b",
        r"\bchmod\s+777\b",
        r"\b>>\s*/etc/",
        r"\bcurl\b.*\|\s*bash",
        r"\bwget\b.*\|\s*bash",
        r"\beval\b",
        r"\bexec\b",
        r"\b__import__\b",
        r"\bos\.system\b",
        r"\bsubprocess\.call\b.*shell=True",
    }

    # Safe command whitelist
    SAFE_COMMANDS = {
        "ls",
        "dir",
        "cat",
        "type",
        "echo",
        "pwd",
        "cd",
        "git status",
        "git diff",
        "git log",
        "git branch",
        "npm test",
        "npm run",
        "pytest",
        "python -m pytest",
        "cargo test",
        "go test",
        "mvn test",
    }

    # Forbidden paths
    FORBIDDEN_PATHS = {
        "/etc",
        "/sys",
        "/proc",
        "/dev",
        "/boot",
        "C:\\Windows",
        "C:\\Program Files",
        "/System",
        "/Library",
    }

    def __init__(self):
        self.workspace_root = settings.workspace_root.resolve()
        self.max_file_size = settings.max_file_size_mb * 1024 * 1024

    def validate_file_path(self, path: str | Path) -> Path:
        """
        Validate that a file path is safe to access.

        Args:
            path: File path to validate

        Returns:
            Resolved absolute path

        Raises:
            SecurityError: If path is unsafe
        """
        try:
            # Convert to Path and resolve
            if isinstance(path, str):
                path = Path(path)

            # Handle relative paths
            if not path.is_absolute():
                path = self.workspace_root / path

            resolved = path.resolve()

            # Check if path is within workspace
            try:
                resolved.relative_to(self.workspace_root)
            except ValueError:
                raise SecurityError(
                    f"Path '{resolved}' is outside workspace '{self.workspace_root}'"
                )

            # Check forbidden paths
            for forbidden in self.FORBIDDEN_PATHS:
                if str(resolved).startswith(forbidden):
                    raise SecurityError(f"Access to '{forbidden}' is forbidden")

            # Check if file exists and size is acceptable
            if resolved.exists() and resolved.is_file():
                size = resolved.stat().st_size
                if size > self.max_file_size:
                    raise SecurityError(
                        f"File size ({size / 1024 / 1024:.1f}MB) exceeds limit "
                        f"({settings.max_file_size_mb}MB)"
                    )

            return resolved

        except Exception as e:
            if isinstance(e, SecurityError):
                raise
            raise SecurityError(f"Invalid path '{path}': {e}")

    def validate_file_extension(self, path: Path) -> bool:
        """
        Check if file extension is supported.

        Args:
            path: File path to check

        Returns:
            True if extension is supported
        """
        return path.suffix.lower() in settings.supported_extensions

    def is_dangerous_command(self, command: str) -> Tuple[bool, Optional[str]]:
        """
        Check if a command is dangerous.

        Args:
            command: Command to check

        Returns:
            Tuple of (is_dangerous, reason)
        """
        # Check against dangerous patterns
        for pattern in self.DANGEROUS_COMMANDS:
            if re.search(pattern, command, re.IGNORECASE):
                return True, f"Matches dangerous pattern: {pattern}"

        # Check for shell injection attempts
        if any(char in command for char in [";", "&&", "||", "|", "`", "$("]):
            # Allow some safe cases
            if not any(safe in command for safe in ["git", "npm", "pytest"]):
                return True, "Contains shell metacharacters"

        return False, None

    def is_safe_command(self, command: str) -> bool:
        """
        Check if a command is in the safe whitelist.

        Args:
            command: Command to check

        Returns:
            True if command is safe
        """
        command_lower = command.lower().strip()
        return any(command_lower.startswith(safe) for safe in self.SAFE_COMMANDS)

    def validate_command(self, command: str) -> Tuple[bool, Optional[str]]:
        """
        Validate a terminal command for safety.

        Args:
            command: Command to validate

        Returns:
            Tuple of (is_safe, reason_if_unsafe)
        """
        if not settings.allow_terminal_execution:
            return False, "Terminal execution is disabled"

        # Check if command is in safe whitelist
        if self.is_safe_command(command):
            return True, None

        # Check if command is dangerous
        is_dangerous, reason = self.is_dangerous_command(command)
        if is_dangerous:
            return False, reason

        # If not explicitly safe or dangerous, require confirmation
        if settings.require_confirmation_for_dangerous_ops:
            return False, "Command requires user confirmation"

        return True, None

    def validate_file_operation(
        self, operation: str, path: Path, content: Optional[str] = None
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate a file operation.

        Args:
            operation: Operation type (read, write, delete)
            path: File path
            content: File content (for write operations)

        Returns:
            Tuple of (is_safe, reason_if_unsafe)
        """
        try:
            # Validate path
            validated_path = self.validate_file_path(path)

            # Check extension for read/write
            if operation in ["read", "write"]:
                if not self.validate_file_extension(validated_path):
                    return False, f"Unsupported file extension: {validated_path.suffix}"

            # Check content size for write
            if operation == "write" and content:
                content_size = len(content.encode("utf-8"))
                if content_size > self.max_file_size:
                    return (
                        False,
                        f"Content size ({content_size / 1024 / 1024:.1f}MB) exceeds limit",
                    )

            # Delete operations require confirmation
            if operation == "delete" and settings.require_confirmation_for_dangerous_ops:
                return False, "Delete operation requires user confirmation"

            return True, None

        except SecurityError as e:
            return False, str(e)

    def create_backup(self, path: Path) -> Optional[Path]:
        """
        Create a backup of a file before modification.

        Args:
            path: File to backup

        Returns:
            Path to backup file, or None if backup failed
        """
        if not settings.enable_file_backups:
            return None

        if not path.exists():
            return None

        try:
            from datetime import datetime

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"{path.name}.{timestamp}.bak"
            backup_path = settings.backup_dir / backup_name

            # Copy file
            import shutil

            shutil.copy2(path, backup_path)

            logger.info(f"Created backup: {backup_path}")
            return backup_path

        except Exception as e:
            logger.error(f"Failed to create backup for {path}: {e}")
            return None


# Global validator instance
safety_validator = SafetyValidator()
