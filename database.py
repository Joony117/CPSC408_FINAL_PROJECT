from contextlib import contextmanager
import mysql.connector


class AppError(Exception):
    pass


class Database:
    def __init__(self, settings):
        self.settings = settings
    # <AI DISCLOSURE> claude helped me brainstorm and refine this part of the code
    @contextmanager
    def transaction(self):
        # If a check fails, closing the connection rolls back the unfinished transaction.
        with mysql.connector.connect(**self.settings) as connection:
            with connection.cursor(dictionary=True) as cursor:
                yield cursor
                connection.commit()
       # </AI DISCLOSURE>
       
    def query(self, sql, values=()):
        with self.transaction() as cursor:
            cursor.execute(sql, values)
            return cursor.fetchall()

    def execute(self, sql, values):
        with self.transaction() as cursor:
            cursor.execute(sql, values)
            return cursor.rowcount
