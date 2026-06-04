from pathlib import Path
from pydantic import BaseSettings, Field, AnyUrl

BASE_DIR = Path(__file__).resolve().parent.parent.parent

class Settings(BaseSettings):
    api_prefix: str = '/api/v1'
    app_name: str = 'AgentShield'
    debug: bool = True
    database_url: str = Field('postgresql+asyncpg://postgres:password@localhost:5432/agentshield', env='DATABASE_URL')
    redis_url: str = Field('redis://localhost:6379/0', env='REDIS_URL')
    jwt_public_key: str = Field('', env='JWT_PUBLIC_KEY')
    jwt_algorithm: str = 'RS256'
    azure_openai_endpoint: str = Field('', env='AZURE_OPENAI_ENDPOINT')
    azure_openai_key: str = Field('', env='AZURE_OPENAI_KEY')
    openai_embedding_model: str = 'text-embedding-ada-002'
    openai_classifier_model: str = 'gpt-4o'
    risk_threshold: int = 70
    flag_threshold: int = 40
    websocket_path: str = '/ws/threats'
    redis_pubsub_channel: str = 'threats:live'

    class Config:
        env_file = BASE_DIR / '.env'

settings = Settings()
