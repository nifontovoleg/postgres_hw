import os
from dotenv import load_dotenv
import psycopg2


class PostgresDriver:
    def __init__(self, dbname=None, user=None, password=None, host=None, port=None):
        load_dotenv()
        self.dbname = dbname or os.getenv("DB_NAME")
        self.user = user or os.getenv("DB_USER")
        self.password = password or os.getenv("DB_PASSWORD")
        self.host = host or os.getenv("DB_HOST")
        self.port = port or os.getenv("DB_PORT")

        self.conn = psycopg2.connect(
            dbname=self.dbname,
            user=self.user,
            password=self.password,
            host=self.host,
            port=self.port,
        )

    def close(self):
        if self.conn:
            self.conn.close()

    def create_tables(self):
        with self.conn:
            with self.conn.cursor() as cur:
                cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    age INT CHECK (age >= 0)
                );
                """)

                cur.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    id SERIAL PRIMARY KEY,
                    user_id INT NOT NULL
                        REFERENCES users(id)
                        ON DELETE CASCADE,
                    amount NUMERIC(10,2) NOT NULL,
                    created_at TIMESTAMP DEFAULT NOW()
                );
                """)

    def add_user(self, name: str, age: int) -> int:
        with self.conn:
            with self.conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO users (name, age)
                    VALUES (%s, %s)
                    RETURNING id
                    """,
                    (name, age),
                )
                return cur.fetchone()[0]

    def add_order(self, user_id: int, amount: float) -> int:
        with self.conn:
            with self.conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO orders (user_id, amount)
                    VALUES (%s, %s)
                    RETURNING id
                    """,
                    (user_id, amount),
                )
                return cur.fetchone()[0]

    def get_user_totals(self):
        with self.conn.cursor() as cur:
            cur.execute("""
            SELECT
                u.id,
                u.name,
                COALESCE(SUM(o.amount), 0) AS total_amount
            FROM users u
            LEFT JOIN orders o
                ON u.id = o.user_id
            GROUP BY u.id, u.name
            ORDER BY total_amount DESC;
            """)
            return cur.fetchall()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
