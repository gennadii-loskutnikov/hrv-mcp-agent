import sqlite3
from config import DB_PATH


def main():
    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    print("Tables:", cursor.fetchall())

    cursor.execute("SELECT COUNT(*) FROM participants;")
    print("Participants:", cursor.fetchone())

    connection.close()


if __name__ == "__main__":
    main()
