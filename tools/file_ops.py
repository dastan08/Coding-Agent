"""File operations tool for reading, writing, and editing files."""

import difflib
from pathlib import Path
from typing import Dict, List, Optional

from langchain.tools import BaseTool
from pydantic import BaseModel, Field

from utils import get_logger, settings
from utils.safety import safety_validator

logger = get_logger(__name__)


class FileReadInput(BaseModel):
    """Input for file read operation."""

    path: str = Field(description="Path to the file to read")


class FileWriteInput(BaseModel):
    """Input for file write operation."""

    path: str = Field(description="Path to the file to write")
    content: str = Field(description="Content to write to the file")
    create_backup: bool = Field(default=True, description="Create backup before writing")


class FileEditInput(BaseModel):
    """Input for file edit operation."""

    path: str = Field(description="Path to the file to edit")
    old_content: str = Field(description="Content to replace")
    new_content: str = Field(description="New content")
    create_backup: bool = Field(default=True, description="Create backup before editing")


class FileOperationsTool(BaseTool):
    """Tool for file operations."""

    name: str = "file_operations"
    description: str = """
    Perform file operations: read, write, edit files.
    
    Operations:
    - read: Read file contents
    - write: Write content to file
    - edit: Replace specific content in file
    - list: List files in directory
    """

    def _run(self, operation: str, **kwargs) -> str:
        """Execute file operation."""
        try:
            if operation == "read":
                return self.read_file(kwargs.get("path"))
            elif operation == "write":
                return self.write_file(
                    kwargs.get("path"),
                    kwargs.get("content"),
                    kwargs.get("create_backup", True),
                )
            elif operation == "edit":
                return self.edit_file(
                    kwargs.get("path"),
                    kwargs.get("old_content"),
                    kwargs.get("new_content"),
                    kwargs.get("create_backup", True),
                )
            elif operation == "list":
                return self.list_directory(kwargs.get("path", "."))
            else:
                return f"Unknown operation: {operation}"

        except Exception as e:
            logger.error(f"File operation failed: {e}")
            return f"Error: {str(e)}"

    def read_file(self, path: str) -> str:
        """
        Read file contents.

        Args:
            path: File path

        Returns:
            File contents
        """
        try:
            # Validate path
            validated_path = safety_validator.validate_file_path(path)

            # Check if file exists
            if not validated_path.exists():
                return f"Error: File not found: {path}"

            if not validated_path.is_file():
                return f"Error: Not a file: {path}"

            # Read file
            with open(validated_path, "r", encoding="utf-8") as f:
                content = f.read()

            logger.info(f"Read file: {validated_path}")
            return content

        except Exception as e:
            logger.error(f"Failed to read file {path}: {e}")
            return f"Error reading file: {str(e)}"

    def write_file(self, path: str, content: str, create_backup: bool = True) -> str:
        """
        Write content to file.

        Args:
            path: File path
            content: Content to write
            create_backup: Create backup if file exists

        Returns:
            Success message
        """
        try:
            # Validate path and operation
            validated_path = safety_validator.validate_file_path(path)
            is_safe, reason = safety_validator.validate_file_operation(
                "write", validated_path, content
            )

            if not is_safe:
                return f"Error: {reason}"

            # Create backup if file exists
            if create_backup and validated_path.exists():
                backup_path = safety_validator.create_backup(validated_path)
                if backup_path:
                    logger.info(f"Created backup: {backup_path}")

            # Create parent directories if needed
            validated_path.parent.mkdir(parents=True, exist_ok=True)

            # Write file
            with open(validated_path, "w", encoding="utf-8") as f:
                f.write(content)

            logger.info(f"Wrote file: {validated_path} ({len(content)} bytes)")
            return f"Successfully wrote {len(content)} bytes to {path}"

        except Exception as e:
            logger.error(f"Failed to write file {path}: {e}")
            return f"Error writing file: {str(e)}"

    def edit_file(
        self, path: str, old_content: str, new_content: str, create_backup: bool = True
    ) -> str:
        """
        Edit file by replacing content.

        Args:
            path: File path
            old_content: Content to replace
            new_content: New content
            create_backup: Create backup before editing

        Returns:
            Success message with diff
        """
        try:
            # Read current content
            current_content = self.read_file(path)
            if current_content.startswith("Error"):
                return current_content

            # Check if old content exists
            if old_content not in current_content:
                return f"Error: Content to replace not found in file"

            # Replace content
            updated_content = current_content.replace(old_content, new_content)

            # Write updated content
            result = self.write_file(path, updated_content, create_backup)

            if result.startswith("Error"):
                return result

            # Generate diff
            diff = self._generate_diff(current_content, updated_content, path)

            return f"{result}\n\nChanges:\n{diff}"

        except Exception as e:
            logger.error(f"Failed to edit file {path}: {e}")
            return f"Error editing file: {str(e)}"

    def list_directory(self, path: str = ".") -> str:
        """
        List files in directory.

        Args:
            path: Directory path

        Returns:
            List of files
        """
        try:
            validated_path = safety_validator.validate_file_path(path)

            if not validated_path.exists():
                return f"Error: Directory not found: {path}"

            if not validated_path.is_dir():
                return f"Error: Not a directory: {path}"

            # List files
            files = []
            for item in sorted(validated_path.iterdir()):
                # Skip excluded directories
                if item.is_dir() and item.name in settings.excluded_dirs:
                    continue

                # Get file info
                if item.is_file():
                    size = item.stat().st_size
                    files.append(f"  {item.name} ({size} bytes)")
                else:
                    files.append(f"  {item.name}/")

            return f"Contents of {path}:\n" + "\n".join(files)

        except Exception as e:
            logger.error(f"Failed to list directory {path}: {e}")
            return f"Error listing directory: {str(e)}"

    def _generate_diff(self, old: str, new: str, filename: str) -> str:
        """Generate unified diff."""
        old_lines = old.splitlines(keepends=True)
        new_lines = new.splitlines(keepends=True)

        diff = difflib.unified_diff(
            old_lines, new_lines, fromfile=f"a/{filename}", tofile=f"b/{filename}", lineterm=""
        )

        return "".join(diff)
