import os
from contextlib import contextmanager
from pathlib import Path

import pymysql
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))


def connect(database=True):
    return pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"), user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""), charset="utf8mb4",
        database=os.getenv("DB_NAME", "flexislot") if database else None,
        cursorclass=pymysql.cursors.DictCursor)


@contextmanager
def transaction():
    """One connection, one transaction: commit on success, roll back on any error."""
    conn = connect()
    try:
        with conn.cursor() as cur:
            yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
