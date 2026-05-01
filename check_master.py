from backend.database import get_db
conn = get_db()
# Check codes on the master lock for group 10
master_lock = '3c6a1dec-376c-5c71-8458-3ba8d1cf8158'
cur = conn.execute("SELECT id, name, code_value, schlage_lock_id, schlage_code_id FROM access_codes WHERE schlage_lock_id = ?", (master_lock,))
print(f"=== Codes on master lock {master_lock} ===")
for r in cur.fetchall():
    print(f"  id={r[0]} name={r[1]} val={r[2]} schlage_code={r[4]}")

# Also check child locks for Prod Test
print("\n=== 'Prod Test' on child locks ===")
cur = conn.execute("SELECT id, name, code_value, schlage_lock_id FROM access_codes WHERE name='Prod Test' AND group_id=10")
for r in cur.fetchall():
    print(f"  id={r[0]} name={r[1]} val={r[2]} lock={r[3]}")
conn.close()
