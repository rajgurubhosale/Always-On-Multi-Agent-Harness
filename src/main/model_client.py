from openai import OpenAI

class ModelClient:
    def __init__(self, base_url: str, api_key: str, model: str, max_tokens: int = 4096, temperature: float = 0.2, timeout: int = 60):
        self.client = OpenAI(base_url=base_url, api_key=api_key, timeout=timeout)
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature

    def invoke(self, messages, tools=None):
                
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=messages,
                tools=tools,
            )
        except Exception as e:
            print("ERROR BODY:", getattr(e, "body", e))
            raise


        usage = response.usage
        details = getattr(usage, "prompt_tokens_details", None)

        prompt_details = getattr(usage, "prompt_tokens_details", None)
        comp_details = getattr(usage, "completion_tokens_details", None)

        cached = getattr(prompt_details, "cached_tokens", 0) or 0
        reasoning = getattr(comp_details, "reasoning_tokens", 0) or 0

        metadata = {
            "prompt_tokens": usage.prompt_tokens,
            "completion_tokens": usage.completion_tokens,
            "total_tokens": usage.total_tokens,
            "cached_tokens": cached,
            "reasoning_tokens": reasoning,
        }
        return response.choices[0].message, metadata

