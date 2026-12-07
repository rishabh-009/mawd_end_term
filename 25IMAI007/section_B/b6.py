import hashlib
import secrets

PASSWORD_ITERATIONS = 100000


def HashPassword(password):
    salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt.encode(), PASSWORD_ITERATIONS,
    )
    return "$".join((salt, hashed.hex()))



def VerifyPassword(password, saved):
    try:
        salt, hashed = saved.split("$")

        new_hash = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), salt.encode(), PASSWORD_ITERATIONS,
        )

        return secrets.compare_digest(new_hash.hex(), hashed)
    except (ValueError, AttributeError):
        return False

