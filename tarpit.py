"""A small TCP tarpit for slowing and observing connection attempts."""

import socket
import threading
import time
from typing import Optional


def tarpit_connection(
    client_socket: socket.socket,
    address,
    delay=1,
    banner=b"FORTRESS\n",
) -> None:
    """Drain a connected client slowly without serving application data."""
    if delay < 0:
        raise ValueError("delay must be non-negative")

    try:
        if banner:
            client_socket.sendall(banner)
        while True:
            data = client_socket.recv(1024)
            if not data:
                break
            time.sleep(delay)
    except (socket.timeout, ConnectionResetError, BrokenPipeError, OSError):
        pass
    finally:
        client_socket.close()


def start_tarpit(
    host="127.0.0.1",
    port=2222,
    delay=1,
    banner=b"FORTRESS\n",
    stop_event: Optional[threading.Event] = None,
    max_connections=100,
) -> socket.socket:
    """Start a tarpit server and block while accepting connections."""
    if isinstance(port, bool) or not isinstance(port, int) or not 0 <= port <= 65535:
        raise ValueError("port must be an integer between 0 and 65535")
    if delay < 0:
        raise ValueError("delay must be non-negative")
    if (
        isinstance(max_connections, bool)
        or not isinstance(max_connections, int)
        or max_connections < 1
    ):
        raise ValueError("max_connections must be a positive integer")

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((host, port))
        server.listen()
        server.settimeout(0.25)
        connection_slots = threading.BoundedSemaphore(max_connections)

        def run_worker(client, address):
            try:
                tarpit_connection(client, address, delay, banner)
            finally:
                connection_slots.release()

        try:
            while stop_event is None or not stop_event.is_set():
                try:
                    client, address = server.accept()
                except socket.timeout:
                    continue

                if not connection_slots.acquire(blocking=False):
                    client.close()
                    continue

                worker = threading.Thread(
                    target=run_worker,
                    args=(client, address),
                    daemon=True,
                )
                try:
                    worker.start()
                except RuntimeError:
                    client.close()
                    connection_slots.release()
        except KeyboardInterrupt:
            pass
    finally:
        server.close()

    return server


def main():
    start_tarpit()


if __name__ == "__main__":
    main()