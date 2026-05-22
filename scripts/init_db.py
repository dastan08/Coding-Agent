"""Initialize databases and directory structure."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils import get_logger, settings

logger = get_logger(__name__)


def create_directories():
    """Create necessary directories."""
    directories = [
        settings.backup_dir,
        settings.chroma_persist_dir,
        settings.log_dir,
        settings.training_data_dir,
        settings.model_output_dir,
        Path("data/memory"),
        Path("data/cache"),
    ]

    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        logger.info(f"Created directory: {directory}")


def initialize_chroma():
    """Initialize ChromaDB."""
    try:
        import chromadb
        from chromadb.config import Settings as ChromaSettings

        client = chromadb.PersistentClient(
            path=str(settings.chroma_persist_dir),
            settings=ChromaSettings(anonymized_telemetry=False),
        )

        # Create or get collection
        collection = client.get_or_create_collection(
            name=settings.chroma_collection_name,
            metadata={"description": "Code embeddings for RAG"},
        )

        logger.info(f"Initialized ChromaDB collection: {settings.chroma_collection_name}")
        logger.info(f"Collection size: {collection.count()} documents")

    except Exception as e:
        logger.error(f"Failed to initialize ChromaDB: {e}")
        raise


def initialize_sqlite():
    """Initialize SQLite database for conversation memory."""
    try:
        import sqlite3

        db_path = Path("data/memory/conversations.db")
        db_path.parent.mkdir(parents=True, exist_ok=True)

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Create conversations table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                tokens INTEGER,
                model TEXT
            )
        """
        )

        # Create index
        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_session 
            ON conversations(session_id)
        """
        )

        # Create sessions table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                title TEXT,
                metadata TEXT
            )
        """
        )

        conn.commit()
        conn.close()

        logger.info(f"Initialized SQLite database: {db_path}")

    except Exception as e:
        logger.error(f"Failed to initialize SQLite: {e}")
        raise


def check_ollama():
    """Check if Ollama is running and models are available."""
    try:
        import ollama

        client = ollama.Client(host=settings.ollama_host)

        # List models
        models = client.list()
        # Handle different response formats
        if isinstance(models, dict):
            model_list = models.get("models", [])
        else:
            model_list = models if isinstance(models, list) else []
        
        available_models = [m.get("name") or m.get("model", "") for m in model_list if isinstance(m, dict)]

        logger.info(f"Ollama is running at {settings.ollama_host}")
        logger.info(f"Available models: {', '.join(available_models)}")

        # Check if primary model is available
        if settings.primary_model not in available_models:
            logger.warning(
                f"Primary model '{settings.primary_model}' not found. "
                f"Run: ollama pull {settings.primary_model}"
            )

        # Check if embedding model is available
        if settings.embedding_model not in available_models:
            logger.warning(
                f"Embedding model '{settings.embedding_model}' not found. "
                f"Run: ollama pull {settings.embedding_model}"
            )

    except Exception as e:
        logger.error(f"Failed to connect to Ollama: {e}")
        logger.error("Make sure Ollama is running: ollama serve")
        raise


def create_env_file():
    """Create .env file if it doesn't exist."""
    env_file = Path(".env")
    env_example = Path(".env.example")

    if not env_file.exists() and env_example.exists():
        import shutil

        shutil.copy(env_example, env_file)
        logger.info("Created .env file from .env.example")
        logger.info("Please edit .env with your configuration")
    elif env_file.exists():
        logger.info(".env file already exists")
    else:
        logger.warning(".env.example not found")


def main():
    """Main initialization function."""
    print("=" * 60)
    print("AI Coding Agent - Database Initialization")
    print("=" * 60)
    print()

    try:
        # Create .env file
        print("📝 Checking environment configuration...")
        create_env_file()
        print()

        # Create directories
        print("📁 Creating directories...")
        create_directories()
        print()

        # Initialize ChromaDB
        print("🗄️  Initializing ChromaDB...")
        initialize_chroma()
        print()

        # Initialize SQLite
        print("💾 Initializing SQLite...")
        initialize_sqlite()
        print()

        # Check Ollama
        print("🤖 Checking Ollama...")
        check_ollama()
        print()

        print("=" * 60)
        print("✅ Initialization complete!")
        print("=" * 60)
        print()
        print("Next steps:")
        print("1. Edit .env with your configuration")
        print("2. Pull models: ollama pull qwen2.5-coder:7b-instruct-q4_K_M")
        print("3. Pull embeddings: ollama pull nomic-embed-text")
        print("4. Run the agent: python cli.py 'Your question'")
        print()

    except Exception as e:
        print()
        print("=" * 60)
        print("❌ Initialization failed!")
        print("=" * 60)
        print(f"Error: {e}")
        print()
        print("Please check the logs for more details.")
        sys.exit(1)


if __name__ == "__main__":
    main()
