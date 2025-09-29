from flask import Blueprint, Config, render_template, request, redirect, url_for, session
from models.prompts_model import PromptsModel
from controllers.controller import Controller

class PromptsController(Controller):
    def __init__(self, cfg:Config):
        self._model = PromptsModel()
        self._blueprint = Blueprint("prompts_blueprint", __name__, url_prefix="/prompts", template_folder="../templates/prompts")
        super().__init__(cfg)

    def add_routes(self):
        """Defines and adds routes to the Flask blueprint."""
        self.blueprint.route('/')(self.vf_overview)
        self.blueprint.route('/details/<int:prompt_id>')(self.vf_details)
        self.blueprint.route('/add/', methods=['GET', 'POST'])(self.vf_add)
        self.blueprint.route('/delete/<int:prompt_id>', methods=['POST'])(self.vf_delete)

    def vf_overview(self):
        """Handles the overview page for prompts."""
        prompts = self._model.get_all_prompts()
        return render_template('prompt_overview.html', prompts=prompts)

    def vf_details(self, prompt_id):
        """Handles the details view of a specific prompt."""
        prompt_details = self._model.get_prompt_details(prompt_id)
        if not prompt_details:
            return "Prompt not found", 404
        return render_template('prompt_details.html', prompt=prompt_details)

    def vf_delete(self, prompt_id):
        """Handles the deletion of a specific prompt."""
        self._model.delete_prompt(prompt_id)
        return redirect(url_for('prompts_blueprint.vf_overview'))

    def vf_add(self):
        """Handles adding a new prompt."""
        if request.method == 'POST':
            title = request.form.get('title')
            taxonomy = request.form.get('taxonomy')
            prompt_content = request.form.get('promptContent')
            user_id = session.get("user_id", "1")
            # Insert new prompt
            self._model.add_prompt(title, user_id, prompt_content, taxonomy)

            return redirect(url_for('prompts_blueprint.vf_overview'))
        
        return render_template('add_prompt.html')
