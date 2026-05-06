"""
Migration: add job_group and sequence columns to sync_jobs table.
Run this AFTER add_sync_jobs.py has been applied.
"""
import sqlite3

DB_PATH = '/root/schlage-app-v3/data/schlage.db'

def migrate():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # 1. Add job_group column (TEXT — stores UUID linking delete+create pairs)
    cur.execute("PRAGMA table_info(sync_jobs)")
    existing_cols = [r[1] for r in cur.fetchall()]
    if 'job_group' not in existing_cols:
        cur.execute("ALTER TABLE sync_jobs ADD COLUMN job_group TEXT")
        print("Added job_group column to sync_jobs")
    else:
        print("job_group column already exists")

    # 2. Add sequence column (INTEGER — controls processing order within a lock group)
    if 'sequence' not in existing_cols:
        cur.execute("ALTER TABLE sync_jobs ADD COLUMN sequence INTEGER NOT NULL DEFAULT 0")
        print("Added sequence column to sync_jobs")
    else:
        print("sequence column already exists")

    # 3. Create index for fast lock-group ordering
    cur.execute("CREATE INDEX IF NOT EXISTS idx_sync_jobs_lock_sequence ON sync_jobs(target_lock_id, sequence)")

    conn.commit()
    conn.close()
    print("Migration complete")

if __name__ == '__main__':
    migrate()
