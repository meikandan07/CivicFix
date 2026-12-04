
from dotenv import load_dotenv
import os
from werkzeug.security import check_password_hash

load_dotenv(override=True)

username = os.getenv("CIVICFIX_ADMIN_USERNAME")
password_hash = os.getenv("CIVICFIX_ADMIN_PASSWORD_HASH")

print("Username loaded:", bool(username))
print("Hash loaded:", bool(password_hash))

password = input("Enter admin password: ")

if username and password_hash:
    print("Password correct:",
          check_password_hash(password_hash, password))
else:
    print("Credentials missing in .env")
