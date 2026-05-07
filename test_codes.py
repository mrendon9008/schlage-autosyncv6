import sys
sys.path.insert(0, "/root/schlage-app")

from backend.auth import get_current_session

session = get_current_session()
if not session:
    print("No session found in DB")
    sys.exit(1)

print(f"Session username: {session.username}")
print(f"Has encrypted password: {session._encrypted_password is not None}")
print(f"Has nonce: {session._nonce is not None}")

session.login()
print("Login successful!")

locks = session.get_locks()
print(f"Locks: {len(locks)}")

if locks:
    device_id = locks[0]["device_id"]
    name = locks[0]["name"]
    print(f"\nTesting codes on: {name} ({device_id})")
    
    try:
        codes = session.get_access_codes(device_id)
        print(f"Codes found: {len(codes)}")
        for c in codes:
            print(f"  {c}")
    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()