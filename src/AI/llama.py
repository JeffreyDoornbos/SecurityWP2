from AI.ai_base import AI
from ollama import Client

class Llama(AI):
    def __init__(self, endpoint, model):
        self._model = model
        self.__connection = Client(host=endpoint)  
        
    def get_response(self, question: str, prompt: str) -> dict|None:
        response = None
        try:
            response = self.__prompt(question, prompt)
            response = self._parse_json_response(response)
        except Exception as e:
            print(e)
            response = None
        return response
    
    def __prompt(self, question, prompt):
        if not self.__connection or not self._model:
            return None
        messages = self._get_message_list(question, prompt)
        response = self.__connection.chat(self._model, messages=messages)
        if "message" not in response or "content" not in response["message"]:
            print(response)
            raise ValueError("No response from Ollama received")
        
        raw = response["message"]["content"]
        return raw
