"""Operator-provisioned accounts for fictional rehearsals only."""
from hashlib import scrypt
from secrets import token_bytes, token_urlsafe


def verifier(password, salt):
    return scrypt(password.encode(), salt=salt, n=2**15, r=8, p=3, maxmem=64*1024*1024)


def provision(database, email, password):
    email = email.strip().lower()
    if not 12 <= len(password) <= 256 or not 3 <= len(email) <= 254 or email.count("@") != 1:
        raise ValueError("Enter an email and a 12-256 character password.")
    salt = token_bytes(16)
    hashed = verifier(password, salt)
    with database.transaction() as db:
        db.execute("INSERT INTO pharmacists VALUES(?,?,?,?,?)",
                   (email, "reviewer-" + token_urlsafe(12), "fictional-" + token_urlsafe(16), salt, hashed))
