
import os
from getpass import getpass
from werkzeug.security import generate_password_hash

username = input("Enter admin username: ").strip()
password = getpass("Create admin password: ")

if not username or len(password) < 12:
    print("Username is required and password must be at least 12 characters.")
    raise systemExit

password_hash = generate_password_hash(password)
print("\nADMIN USERNAME:")
print(username)

print("\nADMIN PASSWORD HASH:")
print(password_hash)