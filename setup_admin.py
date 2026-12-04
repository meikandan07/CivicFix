
from pathlib import Path
from getpass import getpass
from dotenv import load_dotenv
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
import os

# Get new credentials
username = input("Enter admin username: ").strip()
password = getpass("Create a new password: ")
confirm = getpass("Confirm password: ")

if not username or len(password) < 12:
    raise ValueError("Username required; password must be at least 12 characters.")

if password != confirm:
    raise ValueError("Passwords do not match!")

# Generate hash
password_hash = generate_password_hash(password)

# Save to project folder
env_path = Path(__file__).resolve().parent / ".env"

with open(env_path, "w", encoding="utf-8") as file:
    file.write(f"CIVICFIX_ADMIN_USERNAME={username}\n")
    file.write(f"CIVICFIX_ADMIN_PASSWORD_HASH={password_hash}\n")

# Reload and verify
load_dotenv(dotenv_path=env_path, override=True)

saved_hash = os.getenv("CIVICFIX_ADMIN_PASSWORD_HASH")
saved_username = os.getenv("CIVICFIX_ADMIN_USERNAME")

print("Username loaded:", bool(saved_username))
print("Hash loaded:", bool(saved_hash))
print("Password verification:",
      check_password_hash(saved_hash, password))

print("Admin credentials successfully saved!")
