import sqlite3
import os

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DB_PATH = os.path.join(ROOT_DIR, 'data', 'banking.db')

PATH_SCHEMA = os.path.join(ROOT_DIR, 'database', 'schema.sql')

def read_schema(PATH_SCHEMA):
    with open(PATH_SCHEMA, 'r') as file:
        return file.read()
    

def create_database(DB_PATH, PATH_SCHEMA):
    print (f"Create Database as:{DB_PATH}")

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("PRAGMA foreign_keys = ON")

        schema = read_schema(PATH_SCHEMA)
        connection.executescript(schema)

        print("Schema created successfully")

        cursor = connection.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()

        print("\nTables created:")
        for table in tables:
            print(f"  - {table[0]}")

if __name__ == "__main__":
    create_database(DB_PATH, PATH_SCHEMA)