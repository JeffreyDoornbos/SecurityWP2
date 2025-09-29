from models.model import Model

class PromptsModel(Model):
    def get_all_prompts(self):
        with self:
            self.query("""
                SELECT 
                    p.prompt_id,
                    p.taxonomy,
                    u.display_name AS user_name, 
                    p.prompt_name, 
                    p.questions_count, 
                    p.questions_correct, 
                    p.date_created
                FROM prompts p
                LEFT JOIN users u ON p.user_id = u.user_id
            """)
            return self.add_prompt_accuracy([dict(prompt) for prompt in self.result])


    def get_prompt_details(self, prompt_id):
        with self:
            self.query("""
                SELECT 
                    p.prompt_id, 
                    p.prompt_name, 
                    u.display_name AS user_name, 
                    p.prompt,
                    p.taxonomy,
                    p.questions_count, 
                    p.questions_correct, 
                    p.date_created 
                FROM prompts p
                LEFT JOIN users u ON p.user_id = u.user_id
                WHERE p.prompt_id = ?
            """, prompt_id)
            return self.add_prompt_accuracy(dict(self.first_result))


    def delete_prompt(self, prompt_id):
        """Delete a specific prompt."""
        with self:
            self.query("DELETE FROM prompts WHERE prompt_id = ?", prompt_id)
            
            
    def add_prompt(self, name, user_id, prompt, taxonomy):
        """Insert a new prompt into the database."""
        with self:
            self.query("""
                INSERT INTO prompts (prompt_name, user_id, prompt, taxonomy)
                VALUES (?, ?, ?, ?)
            """, name, user_id, prompt, taxonomy)
    
    
    def load_prompt(self, prompt_id):
        query = "SELECT * FROM prompts WHERE prompt_id = ?;"
        prompt = self.open_connection().query(query, prompt_id).close_connection().first_result
        return prompt


    def load_prompts(self, taxonomy) -> list[dict]:
        query = "SELECT * FROM prompts WHERE taxonomy = ?;"
        list_of_prompts = self.open_connection().query(query, taxonomy).close_connection().result
        return self.add_prompt_accuracy([dict(prompt) for prompt in list_of_prompts])
    
    
    def add_prompt_accuracy(self, prompt_data):
        if isinstance(prompt_data, dict):
            if prompt_data.get("questions_count", 0) > 0:
                prompt_data["accuracy"] = round((prompt_data["questions_correct"] / prompt_data["questions_count"] * 100), 2)
            else:
                prompt_data["accuracy"] = 0
            return prompt_data
        elif isinstance(prompt_data, list):
            for prompt in prompt_data:
                if prompt.get("questions_count", 0) > 0:
                    prompt["accuracy"] = round((prompt["questions_correct"] / prompt["questions_count"] * 100), 2)
                else:
                    prompt["accuracy"] = 0
            return prompt_data
        else:
            raise TypeError("Input should be either a dictionary or a list of dictionaries.")