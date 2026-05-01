from backend.sync_logic import SyncEngine
from backend.database import DB_PATH
import pyschlage
from backend.auth import decrypt_password, get_db

conn = get_db()
row = conn.execute(
    "SELECT us.session_token, us.username FROM user_sessions us JOIN credentials c ON c.username = us.username WHERE c.is_owner = 1 ORDER BY us.last_active_at DESC LIMIT 1"
).fetchone()
username = row["username"]
enc_row = conn.execute(
    "SELECT encrypted_password, nonce FROM credentials WHERE username = ?",
    (username,)
).fetchone()
conn.close()

password = decrypt_password(enc_row["encrypted_password"], enc_row["nonce"])
creds = {"username": username, "password": password}
encrypted_creds = {
    "_encrypted_password": enc_row["encrypted_password"],
    "_nonce": enc_row["nonce"],
}

print("=== Starting discover for group 10 ===", flush=True)
engine = SyncEngine(str(DB_PATH), pyschlage, creds, encrypted_creds=encrypted_creds)
result = engine.discover_codes(group_ids=[10])
print(f"Result: {result}", flush=True)
print("=== Done ===", flush=True)
