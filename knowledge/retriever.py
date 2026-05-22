"""Semantic code retrieval using RAG."""

from typing import Dict, List, Optional

import chromadb
from chromadb.config import Settings as ChromaSettings

from models.local import EmbeddingModel
from utils import get_logger, settings

logger = get_logger(__name__)


class CodeRetriever:
    """Retrieve relevant code using semantic search."""

    def __init__(self):
        """Initialize code retriever."""
        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(
            path=str(settings.chroma_persist_dir),
            settings=ChromaSettings(anonymized_telemetry=False),
        )

        # Get collection
        try:
            self.collection = self.client.get_collection(name=settings.chroma_collection_name)
            logger.info(f"Loaded collection: {settings.chroma_collection_name}")
        except Exception as e:
            logger.warning(f"Collection not found: {e}")
            self.collection = None

        # Initialize embedding model
        self.embedding_model = EmbeddingModel()

    def search(
        self,
        query: str,
        n_results: int = 5,
        filter_metadata: Optional[Dict] = None,
    ) -> List[Dict]:
        """
        Search for relevant code.

        Args:
            query: Search query
            n_results: Number of results to return
            filter_metadata: Optional metadata filters

        Returns:
            List of relevant code chunks with metadata
        """
        if not self.collection:
            logger.error("No collection available for search")
            return []

        try:
            # Perform search
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                where=filter_metadata,
            )

            # Format results
            formatted_results = []
            if results and results["documents"]:
                for i in range(len(results["documents"][0])):
                    formatted_results.append(
                        {
                            "content": results["documents"][0][i],
                            "metadata": results["metadatas"][0][i],
                            "distance": results["distances"][0][i] if "distances" in results else None,
                        }
                    )

            logger.debug(f"Found {len(formatted_results)} results for query: {query[:50]}...")
            return formatted_results

        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []

    def get_file_content(self, file_path: str, start_line: int, end_line: int) -> Optional[str]:
        """
        Get specific lines from a file.

        Args:
            file_path: Relative path to file
            start_line: Starting line number
            end_line: Ending line number

        Returns:
            File content or None
        """
        try:
            full_path = settings.workspace_root / file_path
            with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
                return "".join(lines[start_line - 1 : end_line])
        except Exception as e:
            logger.error(f"Failed to read {file_path}: {e}")
            return None

    def search_by_file(self, file_path: str, query: str, n_results: int = 3) -> List[Dict]:
        """
        Search within a specific file.

        Args:
            file_path: Path to file
            query: Search query
            n_results: Number of results

        Returns:
            Relevant chunks from the file
        """
        return self.search(
            query=query,
            n_results=n_results,
            filter_metadata={"file_path": file_path},
        )

    def search_by_language(self, language: str, query: str, n_results: int = 5) -> List[Dict]:
        """
        Search within files of a specific language.

        Args:
            language: Programming language (e.g., 'py', 'js')
            query: Search query
            n_results: Number of results

        Returns:
            Relevant chunks from files of that language
        """
        return self.search(
            query=query,
            n_results=n_results,
            filter_metadata={"language": language},
        )

    def get_context_for_query(self, query: str, max_tokens: int = 3000) -> str:
        """
        Get relevant context for a query, formatted for LLM.

        Args:
            query: User query
            max_tokens: Maximum tokens to include

        Returns:
            Formatted context string
        """
        results = self.search(query, n_results=settings.rag_top_k)

        if not results:
            return "No relevant code found in the repository."

        context_parts = []
        total_tokens = 0

        for i, result in enumerate(results, 1):
            metadata = result["metadata"]
            content = result["content"]

            # Estimate tokens (rough: 4 chars = 1 token)
            chunk_tokens = len(content) // 4

            if total_tokens + chunk_tokens > max_tokens:
                break

            context_part = f"""
## Result {i}: {metadata['file_path']} (lines {metadata['start_line']}-{metadata['end_line']})

```{metadata.get('language', '')}
{content}
```
"""
            context_parts.append(context_part)
            total_tokens += chunk_tokens

        return "\n".join(context_parts)

    def get_stats(self) -> Dict:
        """
        Get retriever statistics.

        Returns:
            Statistics about the collection
        """
        if not self.collection:
            return {"status": "No collection available"}

        count = self.collection.count()
        return {
            "total_chunks": count,
            "collection_name": settings.chroma_collection_name,
            "status": "Ready",
        }
