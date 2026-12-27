"""Checks that MySQL and Ollama are ready for KINZO. Run: python check_setup.py"""
import ollama
import pymysql

import config
from app.models.database import get_db_connection


def check_database():
    print("== MySQL ==")
    try:
        connection = get_db_connection()
    except pymysql.MySQLError as error:
        print(f"FAIL: cannot connect to '{config.MYSQL_DATABASE}': {error}")
        return

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT VERSION() AS version")
            print("OK: connected, server", cursor.fetchone()["version"])

            cursor.execute("SHOW TABLES")
            tables = [list(row.values())[0] for row in cursor.fetchall()]

            for table in tables:
                cursor.execute(f"SHOW COLUMNS FROM `{table}`")
                columns = ", ".join(row["Field"] for row in cursor.fetchall())
                print(f"  {table}: {columns}")

            if not tables:
                print("FAIL: no tables. Load database/dashboard_schema.sql")
    finally:
        connection.close()


def check_ollama():
    print("== Ollama ==")
    try:
        installed = [item.model for item in ollama.list().models]
    except Exception as error:
        print(f"FAIL: Ollama is not reachable: {error}")
        return

    for name in ("llama3.2", "nomic-embed-text"):
        found = any(model.split(":")[0] == name for model in installed)
        print(f"{'OK' if found else 'FAIL'}: model {name}")


if __name__ == "__main__":
    check_database()
    check_ollama()