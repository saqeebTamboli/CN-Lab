import argparse
import socket
import struct
from pathlib import Path

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 5015
ROOT = Path.cwd().resolve()
HEADER = struct.Struct("!BQ")


def receive_exact(connection, size):
    chunks = bytearray()
    while len(chunks) < size:
        chunk = connection.recv(size - len(chunks))
        if not chunk:
            raise ConnectionError("The peer closed the connection unexpectedly.")
        chunks.extend(chunk)
    return bytes(chunks)


def serve_file(connection):
    name_size = struct.unpack("!H", receive_exact(connection, 2))[0]
    filename = receive_exact(connection, name_size).decode("utf-8")
    requested_path = (ROOT / filename).resolve()

    if Path(filename).name != filename or requested_path.parent != ROOT:
        status, content = 0, b"Invalid filename."
    elif not requested_path.is_file():
        status, content = 0, b"File not found."
    else:
        status, content = 1, requested_path.read_bytes()

    connection.sendall(HEADER.pack(status, len(content)))
    connection.sendall(content)


def run_server(host, port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((host, port))
        server.listen()
        print(f"TCP file server listening on {host}:{port}; serving files from {ROOT}")

        while True:
            connection, address = server.accept()
            with connection:
                try:
                    serve_file(connection)
                    print(f"Served a request from {address}.")
                except (ConnectionError, UnicodeDecodeError, OSError, struct.error) as error:
                    print(f"Request from {address} failed: {error}")


def run_client(host, port, filename):
    encoded_name = filename.encode("utf-8")
    if not encoded_name or len(encoded_name) > 65535 or Path(filename).name != filename:
        raise ValueError("Enter a filename from the server's current directory.")

    with socket.create_connection((host, port)) as client:
        client.sendall(struct.pack("!H", len(encoded_name)) + encoded_name)
        status, content_size = HEADER.unpack(receive_exact(client, HEADER.size))
        content = receive_exact(client, content_size)

    if status:
        print(content.decode("utf-8", errors="replace"))
    else:
        print(content.decode("utf-8", errors="replace"))


def main():
    parser = argparse.ArgumentParser(description="Transfer a requested file over TCP.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--server", action="store_true", help="start the TCP file server")
    mode.add_argument("--client", metavar="FILENAME", help="request a file from the server")
    parser.add_argument("--host", default=DEFAULT_HOST, help="server address (default: localhost)")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = parser.parse_args()

    if args.server:
        run_server(args.host, args.port)
    else:
        run_client(args.host, args.port, args.client)


if __name__ == "__main__":
    main()