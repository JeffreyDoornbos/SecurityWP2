from models.model import Model
from constants import TAXONOMIES, TAXONOMIZED_QUESTIONS_PATH
import json
import os


class QuestionsModel(Model):
    
    def load_question_overview(self) -> tuple:
        # Load all questions
        questions = self.open_connection().query("SELECT * FROM questions WHERE bloom IS NULL OR rtti IS NULL;").close_connection().result
        # Get question amount
        question_amount = self.open_connection().query("SELECT COUNT(*) as question_amount FROM questions WHERE bloom IS NULL OR rtti IS NULL;").close_connection().first_result
        # Get amount of question that we can export
        export_amount = self.open_connection().query("SELECT COUNT(*) as export_amount FROM questions WHERE bloom IS NOT NULL AND rtti IS NOT NULL AND exported = FALSE;").close_connection().first_result
        return questions, question_amount, export_amount
    
    def load_question(self, question_id):
        query = "SELECT * FROM questions WHERE question_id = ?;"
        return self.open_connection().query(query, question_id).close_connection().first_result
    
    def import_questions(self, file):
        question_amount_pre = self.open_connection().query("SELECT COUNT(*) as question_amount FROM questions WHERE bloom IS NULL OR rtti IS NULL;").close_connection().first_result
        data = json.load(file)
        extracted_data = []
                    
        for column in data:
            row = (
                column["question_id"],
                column["question"],
                column["answer"],
                column["vak"],
                column["onderwijsniveau"],
                column["leerjaar"]
            )
            extracted_data.append(row) # Van de geimporteerde data wordt elke rij toegevoegd aan de extracted_data list
            
        query = """
            INSERT OR IGNORE INTO questions (
                question_id,
                question,
                answer,
                vak,
                onderwijsniveau,
                leerjaar)
            VALUES (?, ?, ?, ?, ?, ?);
        """
        
        self.open_connection().query_many(query, *extracted_data).close_connection() # *extracted_data zorgt ervoor dat elke tuple als apart argument wordt gegeven
        
        question_amount_post = self.open_connection().query("SELECT COUNT(*) as question_amount FROM questions WHERE bloom IS NULL OR rtti IS NULL;").close_connection().first_result
        return bool(question_amount_post[0] > question_amount_pre[0])
        
    def load_prompt(self, prompt_id):
        query = "SELECT * FROM prompts WHERE prompt_id = ?;"
        prompt = self.open_connection().query(query, prompt_id).close_connection().first_result
        return prompt 
         
    def load_prompts(self, taxonomy) -> list[dict]:
        query = "SELECT * FROM prompts WHERE taxonomy = ?;"
        list_of_prompts = self.open_connection().query(query, taxonomy).close_connection().result
        return self.add_prompt_accuracy([dict(prompt) for prompt in list_of_prompts])
    
    def is_valid_taxonomy(self, taxonomy: str) -> bool:
        return taxonomy in TAXONOMIES
    
    def is_valid_model(self, model: str, models: set) -> bool:
        if model is None:
            return False
        return model in models
    
    def is_valid_taxonomy_attempt(self, taxonomy: str, prompt_id: int) -> bool:
        query = "SELECT * FROM prompts WHERE taxonomy = ? AND prompt_id = ?;"
        return bool(self.open_connection().query(query, taxonomy, prompt_id).close_connection().first_result)
    
    def update_question(self, taxonomy: str, user_id: int, result: dict, question: dict, prompt: dict):
        prompt_type_id = f"prompt_{prompt['taxonomy']}_id"
        query = f"""
            UPDATE questions
            SET {taxonomy} = ?, {prompt_type_id} = ?, user_id = ?
            WHERE question_id = ?;
        """
        self.open_connection().query(query, result["niveau"] if result else None, prompt["prompt_id"], user_id, question["question_id"] if question else None).close_connection()
        
    def update_prompt(self, prompt: dict, questions_correct: bool):
        query = """
            UPDATE prompts
            SET questions_count = ?, questions_correct = ?
            WHERE prompt_id = ?;
        """
        self.open_connection().query(query, prompt["questions_count"]+1, prompt["questions_correct"]+int(questions_correct), prompt["prompt_id"]).close_connection()
        
    def export_questions(self):
        r_query = """
            SELECT question_id, prompt_bloom_id, prompt_rtti_id, question, answer,  bloom, rtti
            FROM questions
            WHERE bloom IS NOT NULL
            AND rtti IS NOT NULL
            AND exported = FALSE;
        """
        questions = self.open_connection().query(r_query).close_connection().result
        
        u_query = """
            UPDATE questions
            SET exported = TRUE
            WHERE bloom IS NOT NULL
            AND rtti IS NOT NULL;
        """
        self.open_connection().query(u_query).close_connection()
        
        if questions:
            data = [dict(question) for question in questions]
        
            if not os.path.exists(TAXONOMIZED_QUESTIONS_PATH):
                with open(TAXONOMIZED_QUESTIONS_PATH, "w") as file:
                    json_data = json.dumps(data, indent=4)
                    file.write(json_data)
            else:
                with open(TAXONOMIZED_QUESTIONS_PATH, "r") as file:
                    taxonomized_questions = json.load(file)     
                           
                    for t_question in taxonomized_questions:
                        
                        question_dict = {
                            "question_id": t_question["question_id"],
                            "prompt_bloom_id": t_question["prompt_bloom_id"],
                            "prompt_rtti_id": t_question["prompt_rtti_id"],
                            "question": t_question["question"],
                            "answer": t_question["answer"],
                            "bloom": t_question["bloom"],
                            "rtti": t_question["rtti"]
                        }
                        data.append(question_dict)

                with open(TAXONOMIZED_QUESTIONS_PATH, "w") as file:
                    json_data = json.dumps(data, indent=4)
                    file.write(json_data)
        return bool(questions)
                    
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