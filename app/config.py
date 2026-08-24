from os import getenv

from dotenv import load_dotenv
from pydantic import BaseModel, ValidationError


class Settings(BaseModel):
    database_url: str
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30


load_dotenv()

try:
    settings = Settings(
        database_url=getenv("DATABASE_URL", ""),
        secret_key=getenv("SECRET_KEY", ""),
        algorithm=getenv("ALGORITHM", "HS256"),
        access_token_expire_minutes=int(getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")),
    )
except ValidationError as e:
    raise RuntimeError(f"Missing required environment variables: {e}") from e
