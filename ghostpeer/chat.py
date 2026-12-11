
"""GhostPeer - Ephemeral encrypted terminal chat."""

import socket
import threading

from cryptography.exceptions import InvalidTag

from ghostpeer.crypto import SecureChannel
from ghostpeer.protocol import (
    ProtocolError,
    receive_frame,
    send_frame,
)


MAX_MESSAGE_BYTES = 4096


def run_chat(
    connection: socket.socket,
    channel: SecureChannel,
    is_host: bool,
) -> None:
    """Run an encrypted chat until either peer disconnects."""

    local_name = "User1" if is_host else "User2"
    peer_name = "User2" if is_host else "User1"

    stop_event = threading.Event()
    sender_failed = threading.Event()

    print(f"\n[INFO] Connected as {local_name}.")
    print("[INFO] Private chat started.")
    print("[INFO] Type /quit to close the session.\n")

    def send_messages() -> None:
        """Read terminal input and send encrypted messages."""

        try:
            while not stop_event.is_set():
                message = input(f"{local_name}> ")

                if stop_event.is_set():
                    break

                if message.strip().lower() in ("/quit", "/exit"):
                    print("[INFO] Closing the chat...")
                    break

                if not message.strip():
                    continue

                plaintext = message.encode("utf-8")

                if len(plaintext) > MAX_MESSAGE_BYTES:
                    print(
                        "[ERROR] Message exceeds "
                        "the 4096-byte limit."
                    )
                    continue

                encrypted = channel.encrypt(plaintext)

                send_frame(connection, encrypted)

        except (EOFError, KeyboardInterrupt):
            print("\n[INFO] Terminal input closed.")

        except (
            OSError,
            ValueError,
            TypeError,
            OverflowError
        ) as error:
            sender_failed.set()
            print(f"\n[ERROR] Unable to send message: {error}")

        finally:
            stop_event.set()

            try:
                connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

    input_thread = threading.Thread(
        target=send_messages,
        name="GhostPeerInput",
        daemon=True,
    )

    input_thread.start()

    exit_code = 0

    try:
        while not stop_event.is_set():
            frame = receive_frame(connection)

            if frame is None:
                if not stop_event.is_set():
                    print("\n[INFO] The peer disconnected.")
                break

            try:
                plaintext = channel.decrypt(frame)
                message = plaintext.decode("utf-8")

            except (InvalidTag, ValueError, UnicodeDecodeError):
                print(
                    "\n[SECURITY] Invalid encrypted message. "
                    "Closing session."
                )
                exit_code = 1
                break

            print(f"\n{peer_name}: {message}")

    except (OSError, ProtocolError) as error:
        if not stop_event.is_set():
            print(f"\n[ERROR] Connection interrupted: {error}")
            exit_code = 1

    except KeyboardInterrupt:
        print("\n[INFO] Session interrupted by user.")

    finally:
        stop_event.set()

        try:
            connection.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

        print("[INFO] GhostPeer session ended.")

    if sender_failed.is_set():
        exit_code = 1

    raise SystemExit(exit_code)
