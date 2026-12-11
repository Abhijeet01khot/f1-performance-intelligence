import os
from getpass import getpass
from pathlib import Path

import mysql.connector


RAW = Path(os.environ.get("F1_RAW_DIR", Path(__file__).resolve().parents[1] / "data" / "raw"))


def connect():
    return mysql.connector.connect(
        host="localhost",
        port=3306,
        user=os.environ.get("F1_MYSQL_USER", "root"),
        password=os.environ.get("F1_MYSQL_PASSWORD") or getpass("Enter your MySQL password: "),
        database=os.environ.get("F1_MYSQL_DATABASE", "f1_performance_intelligence"),
    )
