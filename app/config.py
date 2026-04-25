from pydantic import BaseModel
import os


class Settings(BaseModel):
    database_url: str = os.getenv("DATABASE_URL", "postgresql://challenge_user:challenge_pass@db:5432/challenge_db")
    secret_key: str = os.getenv("SECRET_KEY", "super_secret_change_me")
    algorithm: str = os.getenv("ALGORITHM", "HS256")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    admin_username: str = os.getenv("ADMIN_USERNAME", "admin")
    admin_password: str = os.getenv("ADMIN_PASSWORD", "admin123")
    collector_user_agent: str = os.getenv("COLLECTOR_USER_AGENT", "ChallengeGatewayBot/1.0")
    collector_delay_seconds: int = int(os.getenv("COLLECTOR_DELAY_SECONDS", "1"))


settings = Settings()
