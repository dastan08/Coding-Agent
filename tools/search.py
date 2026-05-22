"""Code search tool for finding relevant code in repository."""

import subprocess
from pathlib import Path
from typing import Dict, List, Optional

from langchain.tools import BaseTool
from pydantic import BaseModel, Field

from knowledge.retriever import CodeRetriever
from utils import get_logger, settings

logger = get_logger(__name__)


class CodeSearchInput(BaseModel):
    """Input for code search."""

    query: str = Field(description="Search query or description of what to find")
    file_pattern: Optional[str] = Field(
        default=None, description="Optional file pattern to filter (e.g., '*.py')"
    )
    n_results: int = Field(default=5, description="Number of results to return")


class CodeSearchTool(BaseTool):
    """Tool for searching code in the repository."""

    name: str = "code_search"
    description: str = """
    Search for code in the repository using semantic search.
    
    Use this to:
    - Find relevant code examples
    - Locate where functionality is implemented
    - Discover related code
    - Understand codebase structure
    
    The search uses semantic understanding, so you can describe what you're looking for
    in natural language.
    """
    
    # Class variable to hold retriever
    _retriever: Optional[CodeRetriever] = None

    def __init__(self):
        """Initialize code search tool."""
        super().__init__()
        if CodeSearchTool._retriever is None:
            CodeSearchTool._retriever = CodeRetriever()
    
    @property
    def retriever(self) -> CodeRetriever:
        """Get the retriever instance."""
        if CodeSearchTool._retriever is None:
            CodeSearchTool._retriever = CodeRetriever()
        return CodeSearchTool._retriever

    def _run(self, query: str, file_pattern: Optional[str] = None, n_results: int = 5) -> str:
        """
        Search for code.

        Args:
            query: Search query
            file_pattern: Optional file pattern filter
            n_results: Number of results

        Returns:
            Formatted search results
        """
        try:
            # Perform search
            results = self.retriever.search(query, n_results=n_results)

            if not results:
                return f"No results found for: {query}"

            # Format results
            output = [f"Found {len(results)} results for: {query}\n"]

            for i, result in enumerate(results, 1):
                metadata = result["metadata"]
                content = result["content"]

                output.append(f"\n## Result {i}")
                output.append(f"File: {metadata['file_path']}")
                output.append(f"Lines: {metadata['start_line']}-{metadata['end_line']}")
                output.append(f"Language: {metadata.get('language', 'unknown')}")
                output.append(f"\n```{metadata.get('language', '')}")
                output.append(content)
                output.append("```\n")

            return "\n".join(output)

        except Exception as e:
            logger.error(f"Code search failed: {e}")
            return f"Error during search: {str(e)}"

    async def _arun(self, query: str, file_pattern: Optional[str] = None, n_results: int = 5) -> str:
        """Async version of _run."""
        return self._run(query, file_pattern, n_results)


class GrepSearchTool(BaseTool):
    """Tool for exact text search using grep."""

    name: str = "grep_search"
    description: str = """
    Search for exact text matches in files using grep.
    
    Use this for:
    - Finding exact function/class names
    - Locating specific strings or patterns
    - Fast text-based search
    
    This is faster than semantic search but requires exact matches.
    """

    def _run(self, pattern: str, file_pattern: str = "*", case_sensitive: bool = False) -> str:
        """
        Search using grep.

        Args:
            pattern: Text pattern to search for
            file_pattern: File pattern (e.g., '*.py')
            case_sensitive: Whether search is case-sensitive

        Returns:
            Search results
        """
        try:
            # Build grep command
            cmd = ["grep", "-r", "-n"]  # Recursive, show line numbers

            if not case_sensitive:
                cmd.append("-i")  # Case insensitive

            cmd.extend([pattern, str(settings.workspace_root)])

            # Add file pattern if specified
            if file_pattern != "*":
                cmd.extend(["--include", file_pattern])

            # Execute
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30,
            )

            if result.returncode == 0:
                lines = result.stdout.strip().split("\n")
                if len(lines) > 50:
                    return f"Found {len(lines)} matches (showing first 50):\n" + "\n".join(
                        lines[:50]
                    )
                return f"Found {len(lines)} matches:\n{result.stdout}"
            elif result.returncode == 1:
                return f"No matches found for: {pattern}"
            else:
                return f"Search error: {result.stderr}"

        except FileNotFoundError:
            # Grep not available, fall back to Python search
            return self._python_grep(pattern, file_pattern, case_sensitive)
        except Exception as e:
            logger.error(f"Grep search failed: {e}")
            return f"Error: {str(e)}"

    def _python_grep(self, pattern: str, file_pattern: str, case_sensitive: bool) -> str:
        """Fallback Python-based grep."""
        try:
            matches = []
            pattern_lower = pattern if case_sensitive else pattern.lower()

            for file_path in settings.workspace_root.rglob(file_pattern):
                if not file_path.is_file():
                    continue

                # Skip excluded directories
                if any(excluded in file_path.parts for excluded in settings.excluded_dirs):
                    continue

                try:
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        for line_num, line in enumerate(f, 1):
                            line_check = line if case_sensitive else line.lower()
                            if pattern_lower in line_check:
                                rel_path = file_path.relative_to(settings.workspace_root)
                                matches.append(f"{rel_path}:{line_num}:{line.rstrip()}")

                                if len(matches) >= 50:
                                    break
                except Exception:
                    continue

                if len(matches) >= 50:
                    break

            if matches:
                return f"Found {len(matches)} matches:\n" + "\n".join(matches)
            return f"No matches found for: {pattern}"

        except Exception as e:
            return f"Error: {str(e)}"

    async def _arun(
        self, pattern: str, file_pattern: str = "*", case_sensitive: bool = False
    ) -> str:
        """Async version of _run."""
        return self._run(pattern, file_pattern, case_sensitive)
