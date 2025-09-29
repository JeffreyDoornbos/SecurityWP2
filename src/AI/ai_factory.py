from AI.llama import Llama
from AI.chatgpt import ChatGPT

class AIFactory:
    @staticmethod
    def create_ai_connection(llm: str, **kwargs):
        if llm == "chatgpt":
            endpoint = kwargs.get("endpoint")
            api_key = kwargs.get("api_key")
            model = kwargs.get("model")
            if not endpoint or not api_key or not model:
                raise ValueError("Endpoint, api_key and model are required for a connection.")
            return ChatGPT(endpoint, api_key, model)
        elif llm == "llama":
            endpoint = kwargs.get("endpoint")
            model = kwargs.get("model")
            if not endpoint or not model:
                raise ValueError("Both endpoint and model are required for a connection.")
            return Llama(endpoint, model)
        else:
            raise ValueError("Unknown LLM.")