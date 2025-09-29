import re
from flask import Blueprint, Config, Request, session, request, redirect, url_for, abort, flash
from models.model import Model

class Controller:
    _config: Config
    _model: Model
    _blueprint: Blueprint

    def __init__(self, cfg: Config):
        self._config = cfg
        self.add_routes()
        self._blueprint.before_request(self.authorize) if self._blueprint else None

    @property
    def config(self)->Config:
        return self._config

    @property
    def model(self)->Model:
        return self._model

    @property
    def blueprint(self):
        return self._blueprint
    
    def add_routes(self):
        """Add all url sub routes for the current controller"""
        pass

    def _is_browser_request(self, request: Request):
        """A function which scans the user-agent header to (attempt) to determine whether the request was made through the browser or through an api"""
        return re.search("^((Mozilla\/[0-9\.]*).*)$", request.user_agent.string) is not None

    def authorize(self):
        """Checks if the user is authorized to view a page"""
        open_routes = {
            "users_blueprint.vf_login", 
            "users_blueprint.check_login"
        }
        
        admin_routes = {
            "users_blueprint.vf_dashboard",
            "users_blueprint.vf_details",
            "users_blueprint.vf_edit",
            "users_blueprint.vf_add",
            "users_blueprint.vf_delete"
        }
        
        user = session.get("user_id")
        is_admin = session.get("is_admin")
        
        if not user and request.endpoint not in open_routes:
            return redirect(url_for("users_blueprint.vf_login"))
        
        if user:
            if request.endpoint == "prompts_blueprint.vf_delete" and not is_admin:
                flash("U beschikt niet over de bevoegdheid om prompts te verwijderen.", "danger")
                return redirect(url_for("prompts_blueprint.vf_overview"))
            if request.endpoint in admin_routes and not is_admin:
                abort(403)
