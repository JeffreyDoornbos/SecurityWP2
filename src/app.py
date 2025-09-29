from flask import Flask, redirect, url_for
from controllers.users_controller import UserController
from controllers.prompts_controller import PromptsController
from controllers.questions_controller import QuestionsController
from controllers.errors_controller import ErrorsController
from constants import ENV_PATH
from utils import load_env

app = Flask(__name__)
config = app.make_config()
config.update(load_env(ENV_PATH))

app.register_blueprint(UserController(config).blueprint)
app.register_blueprint(PromptsController(config).blueprint)
app.register_blueprint(QuestionsController(config).blueprint)
ErrorsController(config, app).add_routes() # This controller needs to be loaded with the app instance, because error handlers only work when attached directly to the app

@app.route('/')
def index():
    return redirect(url_for('questions_blueprint.vf_overview'))

if __name__ == "__main__":
    app.secret_key = config.get("SECRET_KEY")
    app.run()