from backend.database import get_db
conn = get_db()
cur = conn.execute("SELECT id, name, code_value, schlage_lock_id FROM access_codes WHERE group_id=10 ORDER BY id DESC LIMIT 20")
print("=== access_codes for group 10 ===")
for r in cur.fetchall():
    print(f"  id={r[0]} name={r[1]} val={r[2]} lock={r[3]}")
conn.close()
