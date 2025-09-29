import sqlite3
from pathlib import Path
import sys

class WP2DatabaseGenerator:
    def __init__(self, database_file, overwrite=False, initial_data=False):
        self.database_file = Path(database_file)
        self.create_initial_data = initial_data
        self.database_overwrite = overwrite
        self.test_file_location()
        self.conn = sqlite3.connect(self.database_file)

    def generate_database(self):
        self.create_table_questions()
        self.create_table_users()
        self.create_table_prompts()
        if self.create_initial_data:
            self.insert_users()
            self.insert_prompts()

    def create_table_users(self):
        create_statement = """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT NOT NULL,
            password TEXT NOT NULL,
            key TEXT NOT NULL,
            display_name TEXT NOT NULL,
            date_created DATETIME DEFAULT CURRENT_TIMESTAMP,
            is_admin INTEGER DEFAULT 0);
        """
        self.__execute_transaction_statement(create_statement)
        print("✅ Users table created")

    def create_table_prompts(self):
        create_statement = """
        CREATE TABLE IF NOT EXISTS prompts (
            prompt_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            prompt_name TEXT NOT NULL,
            prompt TEXT NOT NULL,
            taxonomy TEXT NOT NULL,
            questions_count INTEGER DEFAULT 0,
            questions_correct INTEGER DEFAULT 0,
            date_created DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)            
            );
        """
        self.__execute_transaction_statement(create_statement)
        print("✅ Prompts table created")
        
    def create_table_questions(self):
        create_statement = """
        CREATE TABLE IF NOT EXISTS questions (
            question_id TEXT PRIMARY KEY,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            vak TEXT NOT NULL,
            onderwijsniveau TEXT NOT NULL,
            leerjaar INTEGER NOT NULL,
            user_id INTEGER,
            prompt_bloom_id INTEGER,
            prompt_rtti_id INTEGER,
            bloom TEXT,
            rtti TEXT,
            exported BOOLEAN DEFAULT FALSE,
            date_created DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (prompt_bloom_id) REFERENCES prompts(prompt_id),            
            FOREIGN KEY (prompt_rtti_id) REFERENCES prompts(prompt_id)            
            );
        """
        self.__execute_transaction_statement(create_statement)
        print("✅ Questions table created")

    def insert_users(self):
        from hasher import Hasher
        def __hash_password(password):
            hasher = Hasher()
            return hasher.hash_password(password), hasher.decode()
        alex_pass, alex_salt = __hash_password("testcorrect")
        admin_pass, admin_salt = __hash_password("admin")
        user_pass, user_salt = __hash_password("user")
        users = [
            ( "alex.karlas@test-correct.nl", alex_pass, alex_salt, "Alex Karlas", 1),
            ( "admin@test-correct.nl", admin_pass, admin_salt, "Admin", 1),
            ( "user@test-correct.nl", user_pass, user_salt, "User", 0)
        ]
        insert_statement = "INSERT INTO users (login, password, key, display_name, is_admin) VALUES (?, ?, ?, ?, ?);"
        self.__execute_many_transaction_statement(insert_statement, users)
        print("✅ Default users created")
        
    def insert_prompts(self):
        prompts = [
            ( 1, "Bloom_prompt_1", """Analyseer de volgende vraag en identificeer het kennisniveau op basis van de taxonomie van Bloom. De taxonomie van Bloom onderscheidt zes niveaus, die oplopen in moeilijkheidsgraad:
            1. Onthouden, 
            2. Begrijpen, 
            3. Toepassen, 
            4. Analyseren, 
            5. Evalueren, 
            6. Creëren 
            Geef aan welk kennisniveau de vraag weerspiegelt en leg uit waarom. Geef altijd antwoord in een RFC8259 JSON met de volgende opmaak:
            { 
                "niveau": "Onthouden" OF "Begrijpen" OF "Toepassen" OF "Analyseren" OF "Evalueren" OF "Creëren", 
                "uitleg": "Uitleg"
            }
            """, "bloom", 0, 0),
            ( 1, "RTTI_prompt_1", """Analyseer de volgende vraag en identificeer het cognitieve niveau op basis van de taxonomie van RTTI. De RTTI-taxonomie, brengt vier cognitieve niveaus van leren in kaart.
            R: Reproductie – vragen gericht op het onthouden van leerstof, zoals feiten, begrippen en regels.
            T1: Trainingsgericht toepassen – vragen over het toepassen van leerstof met een bekende procedure in een vertrouwde context.
            T2: Transfergericht toepassen – vragen over het toepassen van leerstof in nieuwe situaties of combinaties.
            I: Inzicht en innovatie – vragen die diepgaand analyseren en probleemoplossend vermogen vanuit verschillende perspectieven vereisen.
            Geef aan welk cognitieve niveau de vraag weerspiegelt en leg uit waarom. Geef altijd antwoord in een RFC8259 JSON met de volgende opmaak:
            { 
                "niveau": "R" OF "T1" OF "T2" OF "I", 
                "uitleg": "Uitleg"
            }
            """, "rtti", 0, 0)
        ]
        insert_statement = "INSERT INTO prompts (user_id, prompt_name, prompt, taxonomy, questions_count, questions_correct) VALUES (?, ?, ?, ?, ?, ?);"
        self.__execute_many_transaction_statement(insert_statement, prompts)
        print("✅ Default prompts created")
        
    # Transacties zijn duur, dat wil zeggen, ze kosten veel tijd en CPU kracht. Als je veel insert doet
    # bundel je ze in één transactie, of je gebruikt de SQLite executemany methode.
    def __execute_many_transaction_statement(
        self, create_statement, list_of_parameters=()
    ):
        c = self.conn.cursor()
        c.executemany(create_statement, list_of_parameters)
        self.conn.commit()

    def __execute_transaction_statement(self, create_statement, parameters=()):
        c = self.conn.cursor()
        c.execute(create_statement, parameters)
        self.conn.commit()

    def test_file_location(self):
        if not self.database_file.parent.exists():
            raise ValueError(
                f"Database file location {self.database_file.parent} does not exist"
            )
        if self.database_file.exists():
            if not self.database_overwrite:
                raise ValueError(
                    f"Database file {self.database_file} already exists, set overwrite=True to overwrite"
                )
            else:
                # Unlink verwijdert een bestand
                self.database_file.unlink()
                print("✅ Database already exists, deleted")
        if not self.database_file.exists():
            try:
                self.database_file.touch()
                print("✅ New database setup")
            except Exception as e:
                raise ValueError(
                    f"Could not create database file {self.database_file} due to error {e}"
                )


if __name__ == "__main__":
    my_path = Path(__file__).parent.resolve()
    project_root = my_path.parent.parent
    # Deze slashes komen uit de "Path" module. Dit is een module die je kan gebruiken
    # om paden te maken. Dit is handig omdat je dan niet zelf hoeft te kijken of je
    # een / (mac) of een \ (windows) moet gebruiken.
    database_path = project_root / "databases" / "database.db"
    database_generator = WP2DatabaseGenerator(
        database_path, overwrite=True, initial_data=True
    )
    database_generator.generate_database()
