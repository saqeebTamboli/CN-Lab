
import socket
import os
import threading

HOST = '127.0.0.1'
PORT = 5016
MAX_SIZE = 60000

server_ready = threading.Event()


def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:

        server.bind((HOST, PORT))

        print(f"UDP Server listening on {HOST}:{PORT}")
        server_ready.set()

        while True:
            data, address = server.recvfrom(1024)

            filename = data.decode('utf-8')

            print("Client requested file:", filename)

            if os.path.basename(filename) != filename:
                response = b"ERROR: Invalid filename"

            elif os.path.isfile(filename):
                with open(filename, 'rb') as file:
                    content = file.read()

                if len(content) + 1 > MAX_SIZE:
                    response = b"ERROR: File too large"
                else:
                    response = b"1" + content

            else:
                response = b"0File not found."

            server.sendto(response, address)


def run_client(filename):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:

        client.settimeout(5)

        client.sendto(filename.encode('utf-8'), (HOST, PORT))

        try:
            data, address = client.recvfrom(MAX_SIZE)

            print("\n--- File Content ---")

            if data.startswith(b"1"):
                print(data[1:].decode('utf-8', errors='replace'))
            else:
                print(data[1:].decode('utf-8', errors='replace'))

        except socket.timeout:
            print("Server not responding.")


# Create sample file
with open("sample.txt", "w") as f:
    f.write("Hello!\n")
    f.write("Welcome to Computer Networks Lab.\n")
    f.write("This is a UDP file transfer program.")

# Start UDP server
server_thread = threading.Thread(
    target=start_server,
    daemon=True
)

server_thread.start()
server_ready.wait()

# Start UDP client
filename = input("\nEnter filename to request: ")

run_client(filename)
