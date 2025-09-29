from models.model import Model
from flask import session


class UserModel(Model):

    def load_user_overview(self, search_term=None, user_filter=None, user_sort=None, limit_enabled=False, offset=0, limit=10):
        """Fetch users from the database with optional search term, filter, and pagination. And user_count"""
        base_user_query = "SELECT user_id, display_name, login, is_admin FROM users"
        user_query = self.add_conditions(base_user_query, search_term, user_filter)
        
        # Alleen ASC of DESC toestaan als sorteer richting
        order_dir = "DESC"
        if user_sort and isinstance(user_sort, str) and user_sort.upper() in ("ASC", "DESC"):
            order_dir = user_sort.upper()

        # Alleen vooraf gedefinieerde kolommen toestaan voor ORDER BY
        toegestane_kolommen = {"user_id", "display_name", "login", "is_admin"}
        order_column = "user_id"
        if hasattr(self, "_order_column") and self._order_column in toegestane_kolommen:
            order_column = self._order_column

        user_query += f" ORDER BY {order_column} {order_dir}"
        
        # LIMIT en OFFSET forceren naar integers en als parameters gebruiken
        if limit_enabled:
            try:
                limit_val = int(limit)
                offset_val = int(offset)
            except Exception:
                limit_val = 10
                offset_val = 0
            user_query += " LIMIT ? OFFSET ?"
            params = (limit_val, offset_val)
        else:
            params = None

        users = self.open_connection().query(user_query, *params if params else ()).close_connection().result
        
        base_user_count_query = "SELECT COUNT(*) FROM users"
        query = self.add_conditions(base_user_count_query, search_term, user_filter)
        user_count = self.open_connection().query(query).close_connection().first_result
        
        return users, user_count[0] if user_count else 0

    def add_conditions(self, query, search_term, user_filter):
        conditions = " WHERE "
        condition_count = 0

        if search_term:
            conditions += self.add_search_term(search_term)
            condition_count += 1

        if condition_count > 0 and user_filter:
            conditions += " AND "
            
        if user_filter:
            conditions += self.add_user_filter(user_filter)

        if search_term or user_filter:
            query += conditions
        return query
        
    def add_search_term(self, search_term):
        return f"(login LIKE '%{search_term}%' OR display_name LIKE '%{search_term}%')"
        
    def add_user_filter(self, user_filter):
        if user_filter == "is_admin":
            return "is_admin = TRUE"
        
        if user_filter == "is_user":
            return "is_admin = FALSE"
        
    def check_user_input(self, login, password):
        """Fetch user info, if login credentials match."""
        query = "SELECT * FROM users WHERE login = ? AND password = ?;"
        user = self.open_connection().query(query, login, password).close_connection().first_result
        if user:
             # Van deze user de gegevens opslaan in de sessie, zodat deze data kan worden opgeslagen als cookie en beschikbaar is binnen onze webapp, zolang de sessie voortduurt
            session["user_id"] = user["user_id"]
            session["display_name"] = user["display_name"]
            session["is_admin"] = user["is_admin"]
            return user
        return None

    def get_user(self, user_id):
        """Fetch specific user from the database."""
        return self.open_connection().query("SELECT user_id, login, display_name, is_admin FROM users WHERE user_id = ?", user_id).close_connection().first_result

    def get_user_key(self, login):
        query = "SELECT key FROM users WHERE login=?"
        user = self.open_connection().query(query, login).close_connection().first_result
        if user and 'key' in user.keys():
            return user['key']
        return None


    def add_user(self, login, password, key, display_name, is_admin=False):
        """Add a user to the database"""
        query = """
        INSERT INTO users (login, password, key, display_name, is_admin)
        VALUES (?, ?, ?, ?, ?);
        """
        try:
            return self.open_connection().query(query, login, password, key, display_name, is_admin).close_connection()
        except Exception as e:
            print(f"Error occurred while adding User: {e}")
            return None

    def edit_user(self, user_id, login, password, display_name, is_admin):
        """Edit a user in the database"""
        try:
            query = """
                UPDATE users 
                SET login = ?,
                    password = ?,
                    display_name = ?,
                    is_admin = ?
                WHERE user_id = ?
            """
            return self.open_connection().query(query, login, password, display_name, is_admin, user_id).close_connection()
        except Exception as e:
            print(f"Error occurred while adding User: {e}")
            return None

    def delete_user(self, user_id):
        """Delete a user by user_id"""
        with self:
            try:
                return self.open_connection().query("DELETE FROM users WHERE user_id = ?", user_id).close_connection()
            except Exception as e:
                print(f"Error occurred while adding User: {e}")
                return None

    def logout(self):
        session.clear()