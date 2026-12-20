import os
from pathlib import Path

from db import connect


def init():
    name = os.getenv("DB_NAME", "flexislot")
    conn = connect(database=False)
    with conn.cursor() as cur:
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{name}` CHARACTER SET utf8mb4")
        cur.execute(f"USE `{name}`")
        for statement in Path(__file__).with_name("schema.sql").read_text(encoding="utf-8").split(";"):
            if statement.strip():
                cur.execute(statement)
    conn.commit()
    conn.close()


if __name__ == "__main__":
    init()
    print("Database ready")
