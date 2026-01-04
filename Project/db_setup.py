import sqlite3
import os

def create_database():
    db_file = "resumes.db"
    if os.path.exists(db_file):
        os.remove(db_file)
        print(f"Removed existing {db_file}")

    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    create_table_sql = """
    CREATE TABLE IF NOT EXISTS candidates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        skills TEXT,
        educational_qualification TEXT,
        internships TEXT,
        courses_completed TEXT,
        match_score INTEGER,
        eligible TEXT,
        reasoning TEXT,
        missing_skills TEXT
    );
    """
    
    
    cursor.execute(create_table_sql)
    conn.commit()
    conn.close()
    print(f"Database {db_file} created successfully with table 'candidates'.")

if __name__ == "__main__":
    create_database()
