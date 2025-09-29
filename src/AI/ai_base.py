import json

class AI:
    def _get_message_list(self, question, prompt):
        messages = [
            {
                "role": "system", 
                "content": prompt
            },
            {
                "role": "user",
                "content": question
            }
        ]
        return messages

    def _parse_json_response(self, response: str|None):
        if response is None:
            return None
        json_str = self.__find_json_str(response)

        try:
            result = json.loads(json_str)
        except json.JSONDecodeError as e:
            print(json_str)
            raise e
        return result

    def __find_json_str(self, response: str):
        start = response.find('{')
        end = response.rfind('}')

        if start == -1 or end == -1:
            raise ValueError("No valid JSON string found in response")
        
        json_str = response[start:end+1]
        return json_str