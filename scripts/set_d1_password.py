import os
import sys
from getpass import getpass

import bcrypt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db.d1_client import D1Client

ACCOUNT_ID = os.environ["CF_ACCOUNT_ID"]
DATABASE_ID = os.environ["CF_DATABASE_ID"]

token = os.environ.get("CF_D1_TOKEN")
if not token:
    sys.exit("Set CF_D1_TOKEN first.")

username = input("Username: ").strip().lower()
pw = getpass("New password: ")
if pw != getpass("Repeat password: "):
    sys.exit("Passwords do not match.")
if len(pw) < 8:
    sys.exit("Use at least 8 characters.")
force = input("Force change at next login? [Y/n]: ").strip().lower() != "n"

hashed = bcrypt.hashpw(pw.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
client = D1Client(ACCOUNT_ID, DATABASE_ID, token)
rows = (
    client.table("users")
    .update({"passwordhash": hashed, "mustchangepassword": force})
    .eq("username", username)
    .execute()
    .data
)
print(f"Updated {len(rows)} user(s).")