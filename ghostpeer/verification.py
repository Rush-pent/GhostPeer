
"""GhostPeer - Out-of-band peer verification."""

import hmac


FINGERPRINT_LENGTH = 64


def normalize_fingerprint(value: str) -> str:
    """Validate and normalize a fingerprint."""

    if not isinstance(value, str):
        raise TypeError("Fingerprint must be a string.")

    fingerprint = value.upper().replace(" ", "").replace("-", "")

    valid_characters = "0123456789ABCDEF"

    if len(fingerprint) != FINGERPRINT_LENGTH:
        raise ValueError("Invalid fingerprint length.")

    if any(char not in valid_characters for char in fingerprint):
        raise ValueError("Invalid fingerprint characters.")

    return fingerprint


def format_fingerprint(fingerprint: str) -> str:
    """Format the fingerprint for terminal display."""

    value = normalize_fingerprint(fingerprint)

    first_line = " ".join(
        value[index:index + 4]
        for index in range(0, 32, 4)
    )

    second_line = " ".join(
        value[index:index + 4]
        for index in range(32, 64, 4)
    )

    return first_line + "\n" + second_line


def verify_peer(fingerprint: str) -> bool:
    """Verify a peer using a trusted external channel."""

    expected = normalize_fingerprint(fingerprint)

    print("\n========== GHOSTPEER ==========")
    print("SECURE PEER VERIFICATION")
    print("================================\n")

    print("Your session fingerprint:\n")
    print(format_fingerprint(expected))

    print("\n[SECURITY] Compare this code with your peer.")
    print("Use a separate, trusted communication channel.")
    print("Never exchange verification codes inside GhostPeer.")

    try:
        peer_code = input(
            "\nEnter your peer's verification code: "
        ).strip()

    except (KeyboardInterrupt, EOFError):
        print("\n[INFO] Verification cancelled.")
        return False

    try:
        received = normalize_fingerprint(peer_code)

    except ValueError:
        print("[ERROR] Invalid verification code.")
        return False

    if not hmac.compare_digest(expected, received):
        print("[ERROR] Fingerprint mismatch.")
        print("[SECURITY] Connection must be terminated.")
        return False

    print("[SUCCESS] Peer verification completed.")
    return True
