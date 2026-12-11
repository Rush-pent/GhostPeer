"""GhostPeer - Peer-to-peer TCP connection management."""


import socket


def create_listener(port: int) -> socket.socket:
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        listener.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_REUSEADDR,
            1
        )

        listener.bind(("0.0.0.0", port))
        listener.listen(1)

        return listener

    except OSError:
        listener.close()
        raise


def accept_peer(listener: socket.socket):
    try:
        connection, address = listener.accept()
        return connection, address

    finally:
        listener.close()


def connect_peer(address: str, port: int) -> socket.socket:
    connection = socket.create_connection(
    (address, port),
    timeout=15
    )

    connection.settimeout(None)

    return connection


def close_peer(connection: socket.socket):
    try:
        connection.shutdown(socket.SHUT_RDWR)

    except OSError:
        pass

    finally:
        connection.close()
