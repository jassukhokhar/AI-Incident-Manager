# tests/test_phase8_auth.py
"""Revision test for Phase 8 — Authentication (password hashing + JWT).

Pure functions: NO database, NO API calls, NO quota. Run as many times as you like.

Run from the project root:
    python -m tests.test_phase8_auth
"""

from src.auth.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)


def test_password_hashing():
    plain = "hunter2"
    hashed = hash_password(plain)

    # A hash must never equal the plain text, and must not contain it.
    assert hashed != plain
    assert plain not in hashed
    # Correct password verifies; wrong password does not.
    assert verify_password(plain, hashed) is True
    assert verify_password("wrong-password", hashed) is False
    print("  [ok] hashing: correct verifies, wrong rejects")


def test_salt_makes_hashes_unique():
    # bcrypt salts each hash, so the SAME password hashes to DIFFERENT strings,
    # yet both still verify. (This is why you can't just compare hashes.)
    h1 = hash_password("same-password")
    h2 = hash_password("same-password")
    assert h1 != h2
    assert verify_password("same-password", h1)
    assert verify_password("same-password", h2)
    print("  [ok] salt: same password -> different hashes, both verify")


def test_jwt_roundtrip():
    token = create_access_token(user_id=42, role="admin")
    payload = decode_access_token(token)

    assert payload is not None
    assert payload["sub"] == "42"        # 'sub' is stored as a string
    assert payload["role"] == "admin"
    assert "exp" in payload              # expiry claim is present
    print("  [ok] JWT: encodes + decodes, carries sub/role/exp")


def test_jwt_tampering_rejected():
    token = create_access_token(user_id=1, role="viewer")
    # Flip the last character to simulate tampering / a bad signature.
    tampered = token[:-1] + ("A" if token[-1] != "A" else "B")
    assert decode_access_token(tampered) is None
    # Total garbage is also rejected (returns None, never crashes).
    assert decode_access_token("not-a-real-token") is None
    print("  [ok] JWT: tampered/garbage tokens rejected (None, no crash)")


def main():
    print("PHASE 8 - Auth (hashing + JWT)")
    test_password_hashing()
    test_salt_makes_hashes_unique()
    test_jwt_roundtrip()
    test_jwt_tampering_rejected()
    print("ALL PHASE 8 TESTS PASSED")


if __name__ == "__main__":
    main()
