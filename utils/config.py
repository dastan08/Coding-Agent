"""Configuration management using Pydantic settings."""

from pathlib import Path
from typing import List, Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Model Settings
    primary_model: str = Field(
        default="qwen2.5-coder:7b-instruct-q4_K_M",
        description="Primary local model for coding tasks",
    )
    embedding_model: str = Field(
        default="nomic-embed-text", description="Model for generating embeddings"
    )
    fallback_model: Optional[str] = Field(
        default=None, description="Fallback model (e.g., Claude) for complex tasks"
    )

    # Ollama Configuration
    ollama_host: str = Field(default="http://localhost:11434", description="Ollama server URL")
    ollama_num_ctx: int = Field(default=8192, description="Context window size")
    ollama_num_gpu: int = Field(default=1, description="Number of GPUs to use")
    ollama_num_thread: int = Field(default=6, description="Number of CPU threads")
    ollama_temperature: float = Field(default=0.2, description="Sampling temperature")
    ollama_top_p: float = Field(default=0.95, description="Top-p sampling")

    # API Keys
    anthropic_api_key: Optional[str] = Field(default=None, description="Anthropic API key")

    # Agent Behavior
    max_iterations: int = Field(default=10, description="Maximum agent iterations")
    max_execution_time: int = Field(default=300, description="Maximum execution time (seconds)")
    enable_reflection: bool = Field(default=True, description="Enable self-reflection")
    enable_self_correction: bool = Field(default=True, description="Enable self-correction")

    # Safety Settings
    allow_terminal_execution: bool = Field(default=True, description="Allow terminal commands")
    require_confirmation_for_dangerous_ops: bool = Field(
        default=True, description="Require confirmation for dangerous operations"
    )
    max_file_size_mb: int = Field(default=10, description="Maximum file size to process (MB)")
    enable_file_backups: bool = Field(default=True, description="Create backups before editing")
    backup_dir: Path = Field(default=Path("./data/backups"), description="Backup directory")

    # Memory & Context
    max_context_tokens: int = Field(default=8192, description="Maximum context tokens")
    conversation_memory_size: int = Field(
        default=50, description="Number of messages to keep in memory"
    )
    enable_long_term_memory: bool = Field(default=True, description="Enable long-term memory")

    # Vector Database
    chroma_persist_dir: Path = Field(
        default=Path("./data/chroma"), description="ChromaDB persistence directory"
    )
    chroma_collection_name: str = Field(default="codebase", description="ChromaDB collection name")

    # Redis
    redis_host: str = Field(default="localhost", description="Redis host")
    redis_port: int = Field(default=6379, description="Redis port")
    redis_db: int = Field(default=0, description="Redis database number")
    enable_redis_cache: bool = Field(default=False, description="Enable Redis caching")

    # Repository Settings
    workspace_root: Path = Field(default=Path("."), description="Workspace root directory")
    index_on_startup: bool = Field(default=True, description="Index repository on startup")
    auto_reindex_on_change: bool = Field(
        default=True, description="Auto-reindex when files change"
    )
    excluded_dirs: List[str] = Field(
        default=[
            "node_modules",
            ".git",
            "__pycache__",
            "venv",
            ".venv",
            "dist",
            "build",
            ".next",
            "target",
        ],
        description="Directories to exclude from indexing",
    )
    excluded_files: List[str] = Field(
        default=["*.pyc", "*.pyo", "*.so", "*.dylib", "*.dll", "*.exe"],
        description="File patterns to exclude",
    )
    supported_extensions: List[str] = Field(
        default=[
            ".py",
            ".js",
            ".ts",
            ".jsx",
            ".tsx",
            ".java",
            ".cpp",
            ".c",
            ".h",
            ".hpp",
            ".cs",
            ".go",
            ".rs",
            ".rb",
            ".php",
            ".swift",
            ".kt",
            ".scala",
            ".r",
            ".sql",
            ".sh",
            ".bash",
            ".yaml",
            ".yml",
            ".json",
            ".xml",
            ".html",
            ".css",
            ".scss",
            ".md",
        ],
        description="Supported file extensions",
    )

    # API Server
    api_host: str = Field(default="0.0.0.0", description="API server host")
    api_port: int = Field(default=8000, description="API server port")
    api_reload: bool = Field(default=False, description="Enable auto-reload")
    enable_cors: bool = Field(default=True, description="Enable CORS")
    log_level: str = Field(default="INFO", description="Logging level")

    # Performance
    embedding_batch_size: int = Field(default=32, description="Batch size for embeddings")
    chunk_size: int = Field(default=512, description="Chunk size for code splitting (tokens)")
    chunk_overlap: int = Field(default=50, description="Overlap between chunks (tokens)")
    rag_top_k: int = Field(default=5, description="Number of RAG results to retrieve")

    # Logging
    log_dir: Path = Field(default=Path("./logs"), description="Log directory")
    log_file: str = Field(default="agent.log", description="Log file name")
    log_rotation: str = Field(default="10 MB", description="Log rotation size")
    log_retention: str = Field(default="30 days", description="Log retention period")

    # Fine-tuning
    training_data_dir: Path = Field(
        default=Path("./training/datasets"), description="Training data directory"
    )
    model_output_dir: Path = Field(
        default=Path("./models/custom"), description="Model output directory"
    )
    lora_r: int = Field(default=16, description="LoRA rank")
    lora_alpha: int = Field(default=32, description="LoRA alpha")
    lora_dropout: float = Field(default=0.05, description="LoRA dropout")
    training_batch_size: int = Field(default=1, description="Training batch size")
    gradient_accumulation_steps: int = Field(
        default=8, description="Gradient accumulation steps"
    )
    learning_rate: float = Field(default=2e-4, description="Learning rate")
    num_epochs: int = Field(default=3, description="Number of training epochs")

    # Monitoring
    enable_metrics: bool = Field(default=True, description="Enable metrics collection")
    metrics_port: int = Field(default=9090, description="Metrics server port")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create directories if they don't exist
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        self.chroma_persist_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.training_data_dir.mkdir(parents=True, exist_ok=True)
        self.model_output_dir.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()
