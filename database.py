import pymysql
from pymysql.cursors import DictCursor

# Configure your DB settings here
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "simple_store",
    "cursorclass": DictCursor
}


def get_connection():
    return pymysql.connect(**DB_CONFIG)
