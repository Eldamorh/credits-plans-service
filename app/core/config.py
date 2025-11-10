import os

from pydantic import BaseModel, Field


class Settings(BaseModel):
    api_v1_prefix: str = "/api/v1"
    api_key: str = Field(default=os.getenv("API_KEY", "dev-secret"))

    mysql_host: str = Field(default=os.getenv("MYSQL_HOST", "mysql"))
    mysql_port: int = Field(default=int(os.getenv("MYSQL_PORT", 3306)))
    mysql_user: str = Field(default=os.getenv("MYSQL_USER", "appuser"))
    mysql_password: str = Field(default=os.getenv("MYSQL_PASSWORD", "apppass"))
    mysql_db: str = Field(default=os.getenv("MYSQL_DB", "appdb"))

    @property
    def async_db_uri(self) -> str:
        return (
            f"mysql+aiomysql://{self.mysql_user}:{self.mysql_password}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_db}?charset=utf8mb4"
        )


settings = Settings()
