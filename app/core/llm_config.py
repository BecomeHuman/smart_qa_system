from pydantic_settings import BaseSettings


class LLMSettings(BaseSettings):
    api_key: str = ""
    model: str = "deepseek-chat"
    base_url: str = "https://api.deepseek.com"

    class Config:
        env_file = ".env"
        env_prefix = "LLM_"
        extra = "allow"


llm_config = LLMSettings()
