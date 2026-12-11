
"""GhostPeer - TCP message framing protocol."""



import socket
import struct



HEADER_SIZE = 4
MAX_FRAME_SIZE = 64 * 1024


class ProtocolError(Exception):
    """Raised when an invalid frame is received."""


def receive_exact(connection: socket.socket, size: int) -> bytes | None:
    """Receive exactly the requested number of bytes."""

    data = bytearray()

    while len(data) < size:
        chunk = connection.recv(size - len(data))

        if not chunk:
            if not data:
                return None


            raise ConnectionError(
                "Connection closed during frame reception"
            )

        data.extend(chunk)


    return bytes(data)


def send_frame(connection: socket.socket, payload: bytes) -> None:
    """Send a length-prefixed binaryy frame."""

    if not isinstance(payload, bytes):
        raise TypeError("Payload must be bytes.")

    length = len(payload)

    if not 0 < length <= MAX_FRAME_SIZE:
        raise ValueError("Invalid payload size.")


    header = struct.pack("!I", length)

    connection.sendall(header + payload)



def receive_frame(connection: socket.socket) -> bytes | None:
    """Receive and validate a complete binary frame."""



    header = receive_exact(connection, HEADER_SIZE)

    if header is None:
        return None

    length = struct.unpack("!I", header)[0]

    if not 0 < length <= MAX_FRAME_SIZE:
        raise ProtocolError("Invalid frame size received.")

    payload = receive_exact(connection, length)

    if payload is None:
        raise ConnectionError(
            "Connection closed before receiving the payload. "
            )
    return payload