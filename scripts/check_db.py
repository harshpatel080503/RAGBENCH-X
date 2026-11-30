import sqlite3
import os
import glob

db_files = glob.glob('**/*.db', recursive=True)
print("Found SQLite databases:", db_files)

for db_path in db_files:
    print(f"\n--- Checking {db_path} ---")
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [t[0] for t in cursor.fetchall()]
        print("Tables:", tables)
        for t in tables:
            cursor.execute(f"SELECT count(*) FROM {t}")
            cnt = cursor.fetchone()[0]
            print(f"  {t}: {cnt} rows")
            if cnt > 0 and t in ['runs', 'experiments', 'run_metrics']:
                cursor.execute(f"SELECT * FROM {t} LIMIT 2")
                print(f"    sample: {cursor.fetchall()}")
        conn.close()
    except Exception as e:
        print("Error:", e)
