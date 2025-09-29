from AI.ai_base import AI
from openai import OpenAI

class ChatGPT(AI):
    def __init__(self, endpoint, api_key, model):
        self._model = model
        self.__connection = OpenAI(base_url=endpoint, api_key=api_key)
          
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
        completion = self.__connection.chat.completions.create(
            model=self._model,
            messages=self._get_message_list(question, prompt)
        )
        if len(completion.choices) <= 0:
            raise ValueError("No response from OpenAI received")
        
        raw = completion.choices[0].message.content
        return raw