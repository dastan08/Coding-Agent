"""Repository indexing for semantic code search."""

import hashlib
from pathlib import Path
from typing import Dict, List, Optional

import chromadb
from chromadb.config import Settings as ChromaSettings

from models.local import EmbeddingModel
from utils import get_logger, settings

logger = get_logger(__name__)


class RepositoryIndexer:
    """Index repository files for semantic search."""

    def __init__(self, repo_path: Optional[Path] = None):
        """
        Initialize repository indexer.

        Args:
            repo_path: Path to repository (defaults to workspace root)
        """
        self.repo_path = repo_path or settings.workspace_root
        self.repo_path = self.repo_path.resolve()

        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(
            path=str(settings.chroma_persist_dir),
            settings=ChromaSettings(anonymized_telemetry=False),
        )

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=settings.chroma_collection_name,
            metadata={"description": "Code embeddings for semantic search"},
        )

        # Initialize embedding model
        self.embedding_model = EmbeddingModel()

        logger.info(f"Initialized indexer for: {self.repo_path}")

    def should_index_file(self, file_path: Path) -> bool:
        """
        Check if file should be indexed.

        Args:
            file_path: Path to file

        Returns:
            True if file should be indexed
        """
        # Check if file exists
        if not file_path.exists() or not file_path.is_file():
            return False

        # Check extension
        if file_path.suffix.lower() not in settings.supported_extensions:
            return False

        # Check if in excluded directory
        for excluded_dir in settings.excluded_dirs:
            if excluded_dir in file_path.parts:
                return False

        # Check excluded file patterns
        for pattern in settings.excluded_files:
            if file_path.match(pattern):
                return False

        # Check file size
        try:
            size_mb = file_path.stat().st_size / (1024 * 1024)
            if size_mb > settings.max_file_size_mb:
                logger.warning(f"Skipping large file: {file_path} ({size_mb:.1f}MB)")
                return False
        except Exception as e:
            logger.error(f"Error checking file size {file_path}: {e}")
            return False

        return True

    def chunk_code(self, content: str, file_path: Path) -> List[Dict[str, str]]:
        """
        Split code into chunks for embedding.

        Args:
            content: File content
            file_path: Path to file

        Returns:
            List of chunks with metadata
        """
        chunks = []
        lines = content.split("\n")

        # Simple chunking by lines
        chunk_size = 50  # lines per chunk
        overlap = 5  # overlapping lines

        for i in range(0, len(lines), chunk_size - overlap):
            chunk_lines = lines[i : i + chunk_size]
            chunk_text = "\n".join(chunk_lines)

            if chunk_text.strip():
                chunks.append(
                    {
                        "text": chunk_text,
                        "start_line": i + 1,
                        "end_line": min(i + chunk_size, len(lines)),
                        "file_path": str(file_path.relative_to(self.repo_path)),
                        "language": file_path.suffix[1:],  # Remove leading dot
                    }
                )

        return chunks

    def index_file(self, file_path: Path) -> int:
        """
        Index a single file.

        Args:
            file_path: Path to file

        Returns:
            Number of chunks indexed
        """
        try:
            # Read file
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            # Chunk content
            chunks = self.chunk_code(content, file_path)

            if not chunks:
                return 0

            # Generate IDs
            ids = []
            texts = []
            metadatas = []

            for i, chunk in enumerate(chunks):
                # Create unique ID
                chunk_id = hashlib.md5(
                    f"{chunk['file_path']}:{chunk['start_line']}".encode()
                ).hexdigest()

                ids.append(chunk_id)
                texts.append(chunk["text"])
                metadatas.append(
                    {
                        "file_path": chunk["file_path"],
                        "start_line": chunk["start_line"],
                        "end_line": chunk["end_line"],
                        "language": chunk["language"],
                    }
                )

            # Add to collection (ChromaDB handles embedding automatically)
            self.collection.add(ids=ids, documents=texts, metadatas=metadatas)

            logger.debug(f"Indexed {len(chunks)} chunks from {file_path}")
            return len(chunks)

        except Exception as e:
            logger.error(f"Failed to index {file_path}: {e}")
            return 0

    def index_repository(self, force_reindex: bool = False) -> Dict[str, int]:
        """
        Index entire repository.

        Args:
            force_reindex: Clear existing index before indexing

        Returns:
            Statistics about indexing
        """
        logger.info(f"Indexing repository: {self.repo_path}")

        # Clear existing index if requested
        if force_reindex:
            logger.info("Clearing existing index...")
            self.client.delete_collection(settings.chroma_collection_name)
            self.collection = self.client.create_collection(
                name=settings.chroma_collection_name,
                metadata={"description": "Code embeddings for semantic search"},
            )

        # Find all files
        files_to_index = []
        for file_path in self.repo_path.rglob("*"):
            if self.should_index_file(file_path):
                files_to_index.append(file_path)

        logger.info(f"Found {len(files_to_index)} files to index")

        # Index files
        total_chunks = 0
        indexed_files = 0
        failed_files = 0

        for i, file_path in enumerate(files_to_index, 1):
            if i % 10 == 0:
                logger.info(f"Progress: {i}/{len(files_to_index)} files")

            chunks = self.index_file(file_path)
            if chunks > 0:
                total_chunks += chunks
                indexed_files += 1
            else:
                failed_files += 1

        stats = {
            "total_files": len(files_to_index),
            "indexed_files": indexed_files,
            "failed_files": failed_files,
            "total_chunks": total_chunks,
        }

        logger.info(f"Indexing complete: {stats}")
        return stats

    def get_stats(self) -> Dict:
        """
        Get indexing statistics.

        Returns:
            Statistics about indexed content
        """
        count = self.collection.count()
        return {
            "total_chunks": count,
            "collection_name": settings.chroma_collection_name,
            "repository_path": str(self.repo_path),
        }
