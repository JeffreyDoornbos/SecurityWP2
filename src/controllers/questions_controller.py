from flask import Blueprint, Config, redirect, render_template, request, flash, url_for, session
from controllers.controller import Controller
from models.questions_model import QuestionsModel
from AI.ai_factory import AIFactory

class QuestionsController(Controller):
    def __init__(self, cfg: Config):
        self.__chatgpt = AIFactory.create_ai_connection(
            "chatgpt", 
            endpoint=cfg.get("CHATGPT_URL_ENDPOINT"),
            api_key=cfg.get("CHATGPT_API_KEY"),
            model=cfg.get("CHATGPT_MODEL", "gpt-3.5-turbo"))
        
        self.__llama = AIFactory.create_ai_connection(
            "llama", 
            endpoint=cfg.get("LLAMA_API_ENDPOINT"),
            model=cfg.get("LLAMA_MODEL", "llama3.2"))
        
        self.__available_ai_models = {self.__chatgpt._model, self.__llama._model}
        self._model = QuestionsModel()
        self._blueprint = Blueprint("questions_blueprint", __name__, url_prefix="/questions", template_folder="../templates/questions")
        super().__init__(cfg)
    
    def add_routes(self):
        self.blueprint.route('/')(self.vf_overview)
        self.blueprint.route('/upload/', methods=["GET", "POST"])(self.check_uploaded_file)
        self.blueprint.route('/export/', methods=["GET", "POST"])(self.export_file)
        self.blueprint.route('/question/<question_id>')(self.vf_question_details)
        self.blueprint.route('/question/<question_id>/result', methods=["GET", "POST"])(self.vf_question_taxonomy)
        self.blueprint.route('/question/<question_id>/process_user_request', methods=["GET", "POST"])(self.process_user_request)
    
    def vf_overview(self):
        """The view function to handle rendering for the questions overview"""
        questions, question_amount, export_amount = self.model.load_question_overview()

        items_per_page = 10
        current_page = int(request.args.get("page", 1))

        total_pages = max(-(-len(questions) // items_per_page), 1)  # Ensure at least one page exists

        # Enforce valid page boundaries
        if current_page < 1:
            current_page = 1
        elif current_page > total_pages:
            current_page = total_pages

        start_idx = (current_page - 1) * items_per_page
        end_idx = start_idx + items_per_page

        # Slice the questions list for the current page
        paginated_data = questions[start_idx:end_idx]
        
        # Render the template with the required data
        return render_template(
            "question_overview.html",
            questions=paginated_data,
            current_page=current_page,
            total_pages=total_pages,
            user=session.get("display_name"),
            question_amount=question_amount,
            export_amount=export_amount
        )

    
    def vf_question_details(self, question_id):
        """The view function to handle rendering for the question indexing page"""
        question = self.model.load_question(question_id)
        if question:
            bloom_prompts = self.model.load_prompts("bloom")
            rtti_prompts = self.model.load_prompts("rtti")
            return render_template("question.html", question=question, bloom_prompts=bloom_prompts, rtti_prompts=rtti_prompts, config=self.config)
        flash("Er ging iets mis bij het ophalen van de vraag.", "danger")
        return redirect(url_for("questions_blueprint.vf_overview"))
    
    def vf_question_taxonomy(self, question_id):
        if not request.method == "POST":
            flash("Geen data ontvangen...")
            return redirect(url_for('questions_blueprint.vf_question_details', question_id=question_id))
        
        if not request.form.get("taxonomy") or not request.form.get("prompt_id") or not request.form.get("model"):
            flash("Incomplete data ontvangen...", "danger")
            return redirect(url_for('questions_blueprint.vf_question_details', question_id=question_id))
        
        model = request.form.get("model")
        if not self.model.is_valid_model(model, self.__available_ai_models):
            flash("Ingevulde AI model is niet geldig.", "danger")
            return redirect(url_for('questions_blueprint.vf_question_details', question_id=question_id))
        
        taxonomy = request.form.get("taxonomy")
        if not self.model.is_valid_taxonomy(taxonomy):
            flash("Combinatie van gekozen taxonomie en prompt is niet geldig.", "danger")
            return redirect(url_for('questions_blueprint.vf_question_details', question_id=question_id))
            
        prompt_id = request.form.get("prompt_id")
        if not self.model.is_valid_taxonomy_attempt(taxonomy, prompt_id):
            flash("Combinatie van gekozen taxonomie en prompt is niet geldig.", "danger")
            return redirect(url_for('questions_blueprint.vf_question_details', question_id=question_id))
            
        question = dict(self.model.load_question(question_id))
        prompt = dict(self.model.load_prompt(prompt_id))
        qa_context = f"Vraag: {question['question']} Antwoord: {question['answer']}"
        
        if model == self.__chatgpt._model:
            result = self.__chatgpt.get_response(qa_context, prompt["prompt"])
        elif model == self.__llama._model:
            result = self.__llama.get_response(qa_context, prompt["prompt"])
        else:
            result = None
            
        if result:
            session["result"] = result
            session["taxonomy"] = taxonomy
            session["prompt"] = prompt
            session["question"] = question
            flash("Voorstel gegenereerd!", "success")
            return render_template("question_result.html", question_id=question_id, result=result, prompt=prompt, question=question, model=model)
        else:
            flash("Er ging iets mis.", "danger")
            return redirect(url_for('questions_blueprint.vf_question_details', question_id=question_id))
    
    def process_user_request(self, question_id):
        if not request.method == "POST":
            flash("Methode wordt niet ondersteund", "danger")
            return redirect(url_for('questions_blueprint.vf_question_taxonomy', question_id=question_id))
        
        if "decline" in request.form:
            self.model.update_prompt(session.get("prompt"), False)
            flash("Voorstel afgewezen", "info")
            return redirect(url_for('questions_blueprint.vf_question_details', question_id=question_id))
        
        if "accept" in request.form:
            self.model.update_prompt(session.get("prompt"), True)
            self.model.update_question(session.get("taxonomy"),  session.get("user_id"), session.get("result"), session.get("question"), session.get("prompt"))
            flash("Taxonomie toegepast!", "success")
            return redirect(url_for('questions_blueprint.vf_overview'))
            
        return redirect(url_for('questions_blueprint.vf_question_taxonomy', question_id=question_id))
    
    def check_uploaded_file(self):
        if not request.method == "POST":
            flash("Methode wordt niet ondersteund", "danger")
            return redirect(url_for('questions_blueprint.vf_overview'))
        
        if "import" in request.form:
            if "importedQuestions" not in request.files:
                return redirect(url_for('questions_blueprint.vf_overview'))
            
            file = request.files["importedQuestions"]
            
            if file.filename == "":
                return redirect(url_for('questions_blueprint.vf_overview'))
            
            if not file or not file.filename.endswith(".json"):
                flash("Verkeerd bestandstype ontvangen", "danger")
                
            if file and file.filename.endswith(".json"):
                if self.model.import_questions(file):
                    flash("Vragen succesvol geïmporteerd", "success")

            return redirect(url_for('questions_blueprint.vf_overview'))
        
        return redirect(url_for('questions_blueprint.vf_overview'))
    
    def export_file(self): 
        if "export" in request.form:
            if self.model.export_questions():
                flash("Vragen succesvol geëxporteerd", "success")
        return redirect(url_for('questions_blueprint.vf_overview'))