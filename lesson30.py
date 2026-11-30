import socket
import threading

HOST = "127.0.0.1"
PORT = 5060

server_ready = threading.Event()


def calculate(command):
    parts = command.split()
    if len(parts) != 3:
        return "შეცდომა: ფორმატია: ბრძანება რიცხვი რიცხვი"

    operation, first, second = parts

    try:
        a = float(first)
        b = float(second)
    except ValueError:
        return "შეცდომა: არგუმენტები რიცხვები უნდა იყოს"

    if operation == "add":
        result = a + b
    elif operation == "sub":
        result = a - b
    elif operation == "mul":
        result = a * b
    elif operation == "div":
        if b == 0:
            return "შეცდომა: ნულზე გაყოფა"
        result = a / b
    else:
        return f"შეცდომა: უცნობი ბრძანება {operation}"

    return f"{result:g}"


def run_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((HOST, PORT))
        server.listen()
        server_ready.set()

        connection, address = server.accept()
        with connection:
            while True:
                data = connection.recv(1024)
                if not data:
                    break
                command = data.decode()

                if command == "quit":
                    connection.sendall("ნახვამდის".encode())
                    break

                connection.sendall(calculate(command).encode())


def run_client():
    commands = ["add 3 4", "mul 2.5 4", "div 1 0", "pow 2 3", "add 1", "add a b", "quit"]

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
        client.connect((HOST, PORT))
        for command in commands:
            client.sendall(command.encode())
            answer = client.recv(1024).decode()
            print(f"{command} → {answer}")


server_thread = threading.Thread(target=run_server)
server_thread.start()

server_ready.wait()
run_client()

server_thread.join()
