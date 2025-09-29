from sqlite3 import connect, Connection, Row
from pathlib import Path

class Model:
    __conn: Connection | None = None
    __result: list[any] | None = None

    @property
    def path_to_database(self):
        path_to_file = Path(__file__)
        parent_folder = path_to_file.parent.resolve()
        project_root = parent_folder.parent.parent
        return project_root / "databases" / "database.db"
    
    @property
    def result(self):
        return self.__result
    
    @property
    def first_result(self):
        return self.__result[0] if len(self.__result) > 0 else None
    
    def open_connection(self):
        self.__result = None
        self.__conn = connect(self.path_to_database)
        self.__conn.row_factory = Row
        return self

    def query(self, query:str, *args):
        cursor = self.__conn.cursor()
        cursor.execute(query, args)
        self.__conn.commit()
        self.__result = cursor.fetchall()
        return self
    
    def query_many(self, query:str, *args):
        cursor = self.__conn.cursor()
        cursor.executemany(query, args)
        self.__conn.commit()
        self.__result = cursor.fetchall()
        return self

    def close_connection(self):
        if self.__conn is not None:
            self.__conn.close()
            self.__conn = None
        return self
    
    # Context manager methods
    def __enter__(self):
        return self.open_connection()

    def __exit__(self, exc_type, exc_value, traceback):
        self.close_connection()
