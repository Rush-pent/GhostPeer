
"""GhostPeer - Secure P2P session management."""

import socket

from cryptography.exceptions import InvalidTag

from ghostpeer.connection import (
    create_listener,
    accept_peer,
    connect_peer,
    close_peer,
)

from ghostpeer.protocol import (
    send_frame,
    receive_frame,
    ProtocolError,
)

from ghostpeer.crypto import (
    SecureChannel,
    generate_keypair,
    establish_channel,
)

from ghostpeer.verification import verify_peer


PROTOCOL_MAGIC = b"GHOSTPEER/1\x00"
HANDSHAKE_TIMEOUT = 30
CONFIRMATION_TIMEOUT = 180
READY_MESSAGE = b"GHOSTPEER_READY_V1"


def establish_secure_session(
    connection: socket.socket,
    is_host: bool
) -> SecureChannel | None:
    """Establish and verify an encrypted P2P session."""

    connection.settimeout(HANDSHAKE_TIMEOUT)

    print("[INFO] Generating ephemeral keys...")

    private_key, public_key = generate_keypair()

    send_frame(
        connection,
        PROTOCOL_MAGIC + public_key
    )

    peer_hello = receive_frame(connection)

    if peer_hello is None:
        raise ConnectionError(
            "Peer disconnected during key exchange."
        )

    expected_length = len(PROTOCOL_MAGIC) + 32

    if (
        len(peer_hello) != expected_length
        or not peer_hello.startswith(PROTOCOL_MAGIC)
    ):
        raise ProtocolError(
            "Invalid or unsupported handshake."
        )

    peer_public_key = peer_hello[len(PROTOCOL_MAGIC):]

    channel, fingerprint = establish_channel(
        private_key,
        public_key,
        peer_public_key,
        is_host=is_host
    )

    del private_key

    print("[INFO] Cryptographic keys established.")

    if not verify_peer(fingerprint):
        print("[SECURITY] Peer verification rejected.")
        return None

    connection.settimeout(CONFIRMATION_TIMEOUT)

    send_frame(
        connection,
        channel.encrypt(READY_MESSAGE)
    )

    encrypted_confirmation = receive_frame(connection)

    if encrypted_confirmation is None:
        raise ConnectionError(
            "Peer disconnected during confirmation."
        )

    confirmation = channel.decrypt(
        encrypted_confirmation
    )

    if confirmation != READY_MESSAGE:
        raise ProtocolError(
            "Invalid encrypted peer confirmation."
        )

    connection.settimeout(None)

    print("[SUCCESS] Secure session established.")

    return channel


def start_secure_chat(
    connection: socket.socket,
    is_host: bool
) -> None:
    """Start the chat only after successful verification."""

    channel = establish_secure_session(
        connection,
        is_host
    )

    if channel is None:
        return

    from ghostpeer.chat import run_chat

    run_chat(
        connection,
        channel,
        is_host
    )


def host_session(port: int) -> None:
    """Host a temporary GhostPeer session."""

    listener = None
    connection = None

    try:
        listener = create_listener(port)

        print(f"[INFO] Listening on TCP port {port}...")
        print("[INFO] Waiting for User2...")

        connection, address = accept_peer(listener)

        print("[INFO] Peer connected.")

        start_secure_chat(
            connection,
            is_host=True
        )

    except (KeyboardInterrupt, EOFError):
        print("\n[INFO] Session interrupted.")

    except (
        OSError,
        ValueError,
        TypeError,
        ProtocolError,
        InvalidTag
    ) as error:
        print(f"[ERROR] Session failed: {error}")

    finally:
        if connection is not None:
            close_peer(connection)

        if listener is not None:
            listener.close()

        print("[INFO] Session closed.")


def join_session(address: str, port: int) -> None:
    """Connect to a remote GhostPeer host."""

    connection = None

    try:
        print(f"[INFO] Connecting to {address}:{port}...")

        connection = connect_peer(
            address,
            port
        )

        print("[INFO] TCP connection established.")

        start_secure_chat(
            connection,
            is_host=False
        )

    except (KeyboardInterrupt, EOFError):
        print("\n[INFO] Session interrupted.")

    except (
        OSError,
        ValueError,
        TypeError,
        ProtocolError,
        InvalidTag
    ) as error:
        print(f"[ERROR] Session failed: {error}")

    finally:
        if connection is not None:
            close_peer(connection)

        print("[INFO] Session closed.")
