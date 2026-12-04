from pathlib import Path
import secrets

env_path = Path(__file__).resolve().parent / ".env"

content = env_path.read_text(encoding="utf-8")

if "CIVICFIX_SECRET_KEY=" not in content:
    with env_path.open("a", encoding="utf-8") as file:
        file.write(
            f"\nCIVICFIX_SECRET_KEY={secrets.token_hex(32)}\n"
        )

print("Secret key saved successfully!")