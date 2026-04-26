import psycopg2
from config import config

def connect():
    try:
        conn = psycopg2.connect(**config)
        # **config = “распаковать словарь”
        return conn
    except Exception as e:
        print("Error connecting to database:", e)
        return None