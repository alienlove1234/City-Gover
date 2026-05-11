import os
from dataclasses import dataclass


@dataclass
class Settings:
    deepseek_api_key: str = os.getenv("DEEPSEEK_API_KEY", "")
    deepseek_base_url: str = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    deepseek_model: str = os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash")
    llm_temperature: float = float(os.getenv("LLM_TEMPERATURE", "0"))


settings = Settings()
