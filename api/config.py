import os

# Database — use /tmp for Vercel serverless (ephemeral but functional for MVP)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:////tmp/legal_ai.db")

# File uploads
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "/tmp/uploads")

# JWT
SECRET_KEY = os.getenv("SECRET_KEY", "legal-ai-secret-change-in-prod-32chars-min")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = int(os.getenv("ACCESS_TOKEN_EXPIRE_HOURS", "168"))  # 1 week

# NVIDIA NIM / kimi-k2-instruct
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "")
NVIDIA_BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
NVIDIA_MODEL = os.getenv("NVIDIA_MODEL", "moonshotai/kimi-k2-instruct")

# Rate limiting
MAX_UPLOADS_PER_HOUR = 10
