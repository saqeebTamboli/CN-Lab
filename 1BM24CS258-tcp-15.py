
import socket
import struct
import os
import threading

HOST = '127.0.0.1'
PORT = 65432

HEADER = struct.Struct('!BQ')
server_ready = threading.Event()


def receive_exact(conn, size):
    data = b''

    while len(data) < size:
        chunk = conn.recv(size - len(data))

        if not chunk:
            raise ConnectionError("Connection closed unexpectedly")

        data += chunk

    return data


def handle_client(conn, addr):
    try:
        with conn:
            print("Connected by:", addr)

            name_length = struct.unpack(
                '!H', receive_exact(conn, 2)
            )[0]

            filename = receive_exact(
                conn, name_length
            ).decode('utf-8')

            if os.path.basename(filename) != filename:
                status = 0
                content = b"Invalid filename."

            elif not os.path.isfile(filename):
                status = 0
                content = b"File not found."

            else:
                status = 1

                with open(filename, 'rb') as file:
                    content = file.read()

            conn.sendall(HEADER.pack(status, len(content)))
            conn.sendall(content)

            print("Request completed for:", filename)

    except Exception as e:
        print("Server error:", e)


def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:

        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()

        print(f"Server listening on {HOST}:{PORT}")
        server_ready.set()

        while True:
            conn, addr = server.accept()

            client_thread = threading.Thread(
                target=handle_client,
                args=(conn, addr),
                daemon=True
            )

            client_thread.start()


def run_client(filename):
    name = filename.encode('utf-8')

    if not name or len(name) > 65535 or os.path.basename(filename) != filename:
        print("Invalid filename.")
        return

    try:
        with socket.create_connection((HOST, PORT)) as client:

            client.sendall(
                struct.pack('!H', len(name)) + name
            )

            status, content_size = HEADER.unpack(
                receive_exact(client, HEADER.size)
            )

            content = receive_exact(client, content_size)

            print("\n--- File Content ---")

            if status == 1:
                print(content.decode('utf-8', errors='replace'))
            else:
                print(content.decode('utf-8', errors='replace'))

    except Exception as e:
        print("Client error:", e)


# Create sample file
with open("sample.txt", "w") as f:
    f.write("Hello!\n")
    f.write("Welcome to Computer Networks Lab.\n")
    f.write("This is a TCP file transfer program.")

# Start server
server_thread = threading.Thread(
    target=start_server,
    daemon=True
)

server_thread.start()
server_ready.wait()

# Start client
filename = input("\nEnter file name to request: ")

run_client(filename)
