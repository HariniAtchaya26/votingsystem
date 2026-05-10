"""Database initialization script. Run once before first use."""
from database.db_manager import DatabaseManager


def setup():
    db = DatabaseManager()
    db.init_schema()

    # Insert NOTA candidate if not exists
    existing = db.fetch_one(
        "SELECT 1 FROM candidates WHERE is_nota = 1"
    )
    if not existing:
        db.execute(
            "INSERT INTO candidates (name, party, is_nota) VALUES (?, ?, ?)",
            ("NOTA", "None of the Above", 1)
        )

    print("Database initialized successfully.")
    print(f"Database path: {db.db_path}")
    db.close()


if __name__ == "__main__":
    setup()
