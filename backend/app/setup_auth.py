import getpass
import hashlib
import os
import secrets
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = PROJECT_ROOT / ".env"


def hash_password(password: str) -> str:
    salt = os.urandom(16)

    derived_key = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        600_000,
    )

    return f"pbkdf2_sha256$600000${salt.hex()}${derived_key.hex()}"


def update_env(username: str, password_hash: str):
    existing = {}

    if ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            line = line.strip()

            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            existing[key] = value

    existing["AUTH_USERNAME"] = username
    existing["AUTH_PASSWORD_HASH"] = password_hash

    if not existing.get("SESSION_SECRET"):
        existing["SESSION_SECRET"] = secrets.token_hex(32)

    lines = [
        f"{key}={value}"
        for key, value in existing.items()
    ]

    ENV_FILE.write_text("\n".join(lines) + "\n")


def main():
    print()
    print("Linux System Health Dashboard")
    print("Authentication setup")
    print("--------------------------------")
    print()

    username = input("Enter username: ").strip()

    if not username:
        raise SystemExit("Username cannot be empty.")

    password = getpass.getpass("Enter password: ")
    confirmation = getpass.getpass("Confirm password: ")

    if not password:
        raise SystemExit("Password cannot be empty.")

    if password != confirmation:
        raise SystemExit("Passwords do not match.")

    password_hash = hash_password(password)

    update_env(username, password_hash)

    print()
    print("Authentication credentials updated successfully.")
    print(f"Username: {username}")
    print("Password: configured securely")
    print()


if __name__ == "__main__":
    main()