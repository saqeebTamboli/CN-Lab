import argparse
import socket
from pathlib import Path

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 5016
ROOT = Path.cwd().resolve()
MAX_DATAGRAM_SIZE = 60000


def make_response(filename):
    if Path(filename).name != filename:
        return b"\x00Invalid filename."

    requested_path = (ROOT / filename).resolve()
    if requested_path.parent != ROOT or not requested_path.is_file():
        return b"\x00File not found."

    content = requested_path.read_bytes()
    if len(content) + 1 > MAX_DATAGRAM_SIZE:
        return b"\x00File is too large for a single UDP datagram."
    return b"\x01" + content


def run_server(host, port):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind((host, port))
        print(f"UDP file server listening on {host}:{port}; serving files from {ROOT}")

        while True:
            request, address = server.recvfrom(1024)
            try:
                filename = request.decode("utf-8").strip()
                response = make_response(filename)
            except UnicodeDecodeError:
                response = b"\x00Filename must be valid UTF-8."
            server.sendto(response, address)
            print(f"Handled a request from {address}.")


def run_client(host, port, filename):
    if not filename or Path(filename).name != filename:
        raise ValueError("Enter a filename from the server's current directory.")

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(5)
        client.sendto(filename.encode("utf-8"), (host, port))
        response, _ = client.recvfrom(MAX_DATAGRAM_SIZE)

    if not response:
        raise ValueError("The server returned an empty response.")
    if response[0] == 1:
        print(response[1:].decode("utf-8", errors="replace"))
    else:
        print(response[1:].decode("utf-8", errors="replace"))


def main():
    parser = argparse.ArgumentParser(description="Transfer a requested file over UDP.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--server", action="store_true", help="start the UDP file server")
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