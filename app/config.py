from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "智能填槽对话系统"
    debug: bool = False
    admin_username: str = "admin"
    admin_password: str = "admin"

    class Config:
        env_file = ".env"
        extra = "allow"


settings = Settings()
