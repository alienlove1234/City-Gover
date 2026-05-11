from openai import OpenAI

from app.config.settings import settings


class LLMClient:
    def __init__(self) -> None:
        if not settings.deepseek_api_key:
            raise ValueError("未找到 DEEPSEEK_API_KEY，请先设置环境变量。")
        self.client = OpenAI(
            api_key=settings.deepseek_api_key,
            base_url=settings.deepseek_base_url,
        )

    def json_chat(self, prompt: str, model: str, temperature: float = 0.0) -> str:
        response = self.client.chat.completions.create(
            model=model,
            temperature=temperature,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": "你只输出合法 JSON，不输出任何额外说明。"},
                {"role": "user", "content": prompt},
            ],
        )
        content = response.choices[0].message.content
        if not content:
            raise ValueError("模型返回为空。")
        return content


def get_llm_client() -> LLMClient:
    return LLMClient()
