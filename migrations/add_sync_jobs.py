"""
Migration: add sync_jobs table and sync_job_id column to sync_code_history.
Run once against the live database.
"""
import sqlite3
import sys

DB_PATH = '/root/schlage-app/data/schlage.db'

def migrate():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    cur = conn.cursor()

    # 1. Create sync_jobs table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sync_jobs (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            group_id         INTEGER NOT NULL REFERENCES groups(id) ON DELETE CASCADE,
            access_code_id   INTEGER NOT NULL REFERENCES access_codes(id) ON DELETE CASCADE,
            target_lock_id   INTEGER NOT NULL REFERENCES group_locks(id) ON DELETE CASCADE,
            action           TEXT NOT NULL,  -- create | update | delete
            state            TEXT NOT NULL DEFAULT 'pending',  -- pending | running | completed | failed | skipped | deleted
            error_message    TEXT,
            created_at       TEXT NOT NULL DEFAULT (datetime('now')),
            updated_at       TEXT NOT NULL DEFAULT (datetime('now')),
            completed_at     TEXT,
            UNIQUE(group_id, access_code_id, target_lock_id, action)
        )
    """)
    print("Created sync_jobs table")

    # 2. Add sync_job_id column to sync_code_history if it doesn't exist
    cur.execute("PRAGMA table_info(sync_code_history)")
    existing_cols = [r[1] for r in cur.fetchall()]
    if 'sync_job_id' not in existing_cols:
        cur.execute("ALTER TABLE sync_code_history ADD COLUMN sync_job_id INTEGER REFERENCES sync_jobs(id) ON DELETE SET NULL")
        print("Added sync_job_id column to sync_code_history")
    else:
        print("sync_job_id column already exists")

    # 3. Create index for fast lookup
    cur.execute("CREATE INDEX IF NOT EXISTS idx_sj_group ON sync_jobs(group_id, state)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_sj_access ON sync_jobs(access_code_id)")
    print("Created indexes")

    conn.commit()
    conn.close()
    print("Migration complete")

if __name__ == '__main__':
    migrate()
