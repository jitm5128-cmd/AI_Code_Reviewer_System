import sqlite3


DATABASE_NAME = "review.db"


def get_connection():

    connection = sqlite3.connect(
        DATABASE_NAME
    )

    return connection


def init_db():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS reviews (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            code TEXT NOT NULL,

            risk TEXT,

            confidence REAL,

            review TEXT,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
        """
    )

    connection.commit()

    connection.close()


def save_review(
    code,
    risk,
    confidence,
    review
):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO reviews
        (
            code,
            risk,
            confidence,
            review
        )

        VALUES (?, ?, ?, ?)
        """,
        (
            code,
            risk,
            confidence,
            review
        )
    )

    connection.commit()

    connection.close()