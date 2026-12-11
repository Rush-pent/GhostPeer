
"""GhostPeer - Ephemeral end-to-end encryption."""

import hashlib
from threading import Lock

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF


PROTOCOL_LABEL = b"GhostPeer-v1-message"
SEQUENCE_SIZE = 8
TAG_SIZE = 16
MAX_SEQUENCE = 1 << 64


class SecureChannel:
    """Encrypt and decrypt messages using independent AES keys."""

    def __init__(self, send_key: bytes, receive_key: bytes):
        self._sender = AESGCM(send_key)
        self._receiver = AESGCM(receive_key)

        self._send_sequence = 0
        self._receive_sequence = 0
        self._send_lock = Lock()

    def encrypt(self, plaintext: bytes) -> bytes:
        """Encrypt a message with a unique nonce."""

        if not isinstance(plaintext, bytes):
            raise TypeError("Message must be bytes.")

        with self._send_lock:
            if self._send_sequence >= MAX_SEQUENCE:
                raise OverflowError(
                    "Session message limit reached."
                )

            sequence_bytes = self._send_sequence.to_bytes(
                SEQUENCE_SIZE, "big"
            )

            nonce = b"\x00" * 4 + sequence_bytes

            ciphertext = self._sender.encrypt(
                nonce,
                plaintext,
                PROTOCOL_LABEL + sequence_bytes
            )

            self._send_sequence += 1

            return sequence_bytes + ciphertext

    def decrypt(self, packet: bytes) -> bytes:
        """Authenticate and decrypt an incoming message."""

        if not isinstance(packet, bytes):
            raise TypeError("Encrypted packet must be bytes.")

        if len(packet) < SEQUENCE_SIZE + TAG_SIZE:
            raise ValueError("Encrypted packet is too short.")

        sequence_bytes = packet[:SEQUENCE_SIZE]
        sequence = int.from_bytes(sequence_bytes, "big")

        if sequence != self._receive_sequence:
            raise ValueError(
                "Unexpected message sequence number."
            )

        nonce = b"\x00" * 4 + sequence_bytes

        plaintext = self._receiver.decrypt(
            nonce,
            packet[SEQUENCE_SIZE:],
            PROTOCOL_LABEL + sequence_bytes
        )

        self._receive_sequence += 1

        return plaintext


def generate_keypair() -> tuple[x25519.X25519PrivateKey, bytes]:
    """Generate a fresh X25519 keypair for one session."""

    private_key = x25519.X25519PrivateKey.generate()

    public_key = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw
    )

    return private_key, public_key


def establish_channel(
    private_key: x25519.X25519PrivateKey,
    own_public_key: bytes,
    peer_public_key: bytes,
    *,
    is_host: bool
) -> tuple[SecureChannel, str]:
    """Derive session keys and a verification fingerprint."""

    if len(own_public_key) != 32 or len(peer_public_key) != 32:
        raise ValueError("X25519 public keys must be 32 bytes.")

    actual_public_key = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw
    )

    if own_public_key != actual_public_key:
        raise ValueError(
            "Local public key does not match local private key."
        )

    peer_key = x25519.X25519PublicKey.from_public_bytes(
        peer_public_key
    )

    shared_secret = private_key.exchange(peer_key)

    if is_host:
        host_public_key = own_public_key
        client_public_key = peer_public_key
    else:
        host_public_key = peer_public_key
        client_public_key = own_public_key

    key_material = HKDF(
        algorithm=hashes.SHA256(),
        length=96,
        salt=None,
        info=(
            b"GhostPeer-v1-key-schedule"
            + host_public_key
            + client_public_key
        )
    ).derive(shared_secret)

    host_to_client_key = key_material[:32]
    client_to_host_key = key_material[32:64]
    verification_key = key_material[64:96]

    fingerprint = hashlib.sha256(
        b"GhostPeer-v1-verify" + verification_key
    ).hexdigest().upper()

    if is_host:
        channel = SecureChannel(
            host_to_client_key,
            client_to_host_key
        )
    else:
        channel = SecureChannel(
            client_to_host_key,
            host_to_client_key
        )

    return channel, fingerprint
