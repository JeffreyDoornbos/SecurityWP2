from flask import Blueprint, Config, redirect, render_template, request, flash, url_for, session
from controllers.controller import Controller
from models.users_model import UserModel
from utils import process_input
from hasher import Hasher

class UserController(Controller):
    def __init__(self, cfg: Config):
        self._model = UserModel()
        self._blueprint = Blueprint('users_blueprint', __name__, url_prefix="/users", template_folder="../templates/users")
        super().__init__(cfg)

    def add_routes(self):
        self.blueprint.route('/')(self.vf_dashboard)
        self.blueprint.route('/login/')(self.vf_login)
        self.blueprint.route('/logout/')(self.logout)
        self.blueprint.route('/check_login/', methods=["GET", "POST"])(self.check_login)
        self.blueprint.route('/details/<user_id>')(self.vf_details)
        self.blueprint.route('/edit/<user_id>', methods=['GET', 'POST'])(self.vf_edit)
        self.blueprint.route('/add/', methods=['GET', 'POST'])(self.vf_add)
        self.blueprint.route('/delete/<user_id>')(self.vf_delete)

    def vf_login(self):
        return render_template("login.html")
    
    def logout(self):
        self.model.logout()
        return redirect(url_for("users_blueprint.vf_login"))

    def check_login(self):
        if request.method == "POST":
            if request.form.get("login") and request.form.get("password"): # request.form.get zodat geen KeyError kan voorkomen, als de key niet bestaat (niks is ingevuld) is de return None
                login = process_input(request.form.get("login"))
                password = process_input(request.form.get("password"))
                key = self.model.get_user_key(login)
                if not key:
                    session.clear()
                    flash("Login mislukt, controleer uw gegevens", "danger")
                    return redirect(url_for("users_blueprint.vf_login"))
                hashed, salt = self.__hash_password(password, key)
                user = self.model.check_user_input(login, hashed)
                if user:
                    flash("Login succesvol", "success")
                    return redirect(url_for('questions_blueprint.vf_overview'))
            session.clear()
            flash("Login mislukt, controleer uw gegevens", "danger")
            return redirect(url_for("users_blueprint.vf_login"))
        else:
            session.clear()
            return redirect(url_for("users_blueprint.vf_login"))

    def vf_dashboard(self):
        """The view function to handle rendering for the current admin dashboard page"""
        search_term = process_input(request.args.get('search', '')) # Get search param
        user_filter = process_input(request.args.get('user_filter', ''))
        user_sort = process_input(request.args.get('user_sort', 'asc'))
        page = int(process_input(request.args.get('page', '1')))
        items_per_page = 10
        offset = (page - 1) * items_per_page # query offset

        # Fetch users for the current page
        users, total_users = self.model.load_user_overview(search_term, user_filter, user_sort, True, offset, items_per_page)

        # Pagination data
        total_pages = (total_users // items_per_page) + (1 if total_users else 0)

        return render_template(
            "admin_dashboard.html",
            users=users,
            total_pages=total_pages,
            current_page=page,
            items_per_page=items_per_page,
            search_term=search_term,
            user_filter=user_filter,
            user_sort=user_sort
        )

    def vf_details(self, user_id):
        """The view function to handle rendering for the current user details page"""
        user = self.model.get_user(user_id)
        return render_template("user_details.html", user=user)

    def vf_edit(self, user_id):
        """The view function to handle rendering and editing for the user edit page"""
        if request.method == "POST":
            login = process_input(request.form.get("email"))
            key = self.model.get_user_key(login)
            if not key:
                flash("Wijzigen mislukt, probeer het opnieuw", "danger")
                user = self.model.get_user(user_id)
                return render_template("edit_user.html", user=user)
            password = process_input(request.form.get("password"))
            display_name = process_input(request.form.get("name"))
            is_admin = process_input(request.form.get("is_admin")) == "on" # Convert checkbox to boolean
            hashed, salt = self.__hash_password(password, key)
            result = self.model.edit_user(user_id, login, hashed, display_name, is_admin)
            if result:
                flash("Wijzigingen zijn toegepast.")
                return redirect(url_for("users_blueprint.vf_dashboard"))
            flash("Wijzigen mislukt, probeer het opnieuw.")

        user = self.model.get_user(user_id)

        return render_template("edit_user.html", user=user)

    def vf_add(self):
        """The view function to handle rendering and adding new users."""
        if request.method == "POST":
            login = process_input(request.form.get("email"))
            password = process_input(request.form.get("password"))
            display_name = process_input(request.form.get("name"))
            is_admin = process_input(request.form.get("is_admin")) == "on"  # Convert checkbox to boolean
            hashed, salt = self.__hash_password(password)
            result = self.model.add_user(login, hashed, salt, display_name, is_admin)
            if result:
                flash("Gebruiker is aangepast.", "success")
                return redirect(url_for("users_blueprint.vf_dashboard"))
            flash("Toevoegen mislukt, probeer het opnieuw.")
            return redirect(url_for("users_blueprint.vf_add"))

        return render_template("add_user.html")

    def vf_delete(self, user_id):
        """Handle deleting a user."""
        result = self.model.delete_user(user_id)
        if result:
            flash("Gebruiker is verwijderd.", "success")
        else:
            flash("Gebruiker verwijderen mislukt.", "danger")

        return redirect(url_for('users_blueprint.vf_dashboard'))
    
    def __hash_password(self, password, salt:str|None=None):
        hasher = Hasher(salt)
        hashed = hasher.hash_password(password)
        return hashed, hasher.decode()
