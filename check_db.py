import sqlite3
conn = sqlite3.connect('data/schlage.db')
cur = conn.cursor()

print("=== access_codes ===")
for r in cur.execute("SELECT * FROM access_codes"):
    print(r)

print()
print("=== groups ===")
for r in cur.execute("SELECT * FROM groups"):
    print(r)

print()
print("=== group_locks ===")
for r in cur.execute("SELECT * FROM group_locks"):
    print(r)

conn.close()
