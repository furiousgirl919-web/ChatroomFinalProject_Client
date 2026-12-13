import socket
import threading

HOST = "146.86.116.89" #make host something user enters personally??
#my personal IP address is 146.86.116.89
PORT = 3500

client_socket = socket.socket(
    socket.AF_INET,
    socket.SOCK_STREAM
)

client_socket.connect((HOST, PORT))
joined = False
online_users = set()
join_response = threading.Event()
message_response = threading.Event()
exit_response = threading.Event()

def receive_messages():
    while True:
        try:
            message = client_socket.recv(1024)
            if not message:
                print("Disconnected from server.")
                break

            decoded = message.decode("utf-8")
            for line in decoded.splitlines():
                print(
                    f"DEBUG RECEIVED: {repr(line)}"
                )
                handle_status_code(line)
            print(f"RAW SERVER DATA: {repr(decoded)}")

        except Exception as e:
            print("Connection lost: ", e)
            break

receiver_thread = threading.Thread(
    target=receive_messages,
    daemon=True
)

receiver_thread.start()

def handle_status_code(message):
    global joined
    if message.startswith("100"):
        print("You are logged into the chatroom!")
        joined = True
        join_response.set()
        
    elif message.startswith("101"):
        print("There is already someone in the chatroom with that username!")
        joined = False
        join_response.set()
    elif message.startswith("102"):
        print("Your username is too long! It is a maximum of 16 characters")
        join_response.set()
    elif message.startswith("103"):
        print("Your username contains an invalid charecter! Usernames can only contain a-z, A-Z and/or 0-9")
        joined = False
        join_response.set()
    elif message.startswith("104"):
        print("You have not entered a username")
        joined = False
        join_response.set()

    elif message.startswith("JOINED"):
        username = message.removeprefix("JOINED ")
        online_users.add(username)
        print(f"\n{username} joined the chatroom.")
        #print(f"Current users: {online_users}")

    elif message.startswith("LEFT"):
        username = message.removeprefix("LEFT ")
        online_users.remove(username)
        print(f"\n{username} left the chatroom.")
        #print(f"Current users: {online_users}")

    elif message.startswith("PRIVATE"):
        print(f"\n{message}")

    elif message.startswith("PUBLIC"):
        print(f"\n{message}")

    elif message.startswith("200"):
        print("you left the chatroom")
        exit_response.set()
        
    elif message.startswith("300") or message.startswith("400"):
        print("Your message was sent successfully")
        message_response.set()
    elif message.startswith("301") or message.startswith("402"):
        print("The message you entered was too long")
        message_response.set()
    elif message.startswith("401"):
        print("The reciver username you entered cannot be found!")
        message_response.set()
    elif message.startswith("403"):
        print("The recipient username you entered is invalid")
        message_response.set()
    elif message.startswith("500"):
        print("an error has occured")
        

if __name__ == "__main__":
    print("\nChat Room Login")
    while not joined:
        username = input("Enter your username to join chatroom: ")

        protocol_message = f"JOIN {username}\n"
        join_response.clear()
        client_socket.sendall(
            protocol_message.encode("utf-8")
        )

        join_response.wait()
        
    while True:
        print("\n ~Chatroom Menu~ \n1. Send a public message\n2. Send a private message\n3. Leave the chatroom")
        choice = input("Enter the number corresponding to the action you want to do: ")

        if choice == "1":
            message = input("Enter message: ")
            protocol_message = f"PUBLIC {message}\n"
            message_response.clear()
            client_socket.sendall(
                protocol_message.encode("utf-8")
            )
            message_response.wait()
        elif choice == "2":
            reciver = input("Who do you want to send a message to? ")
            message = input("Enter message: ")
            protocol_message = f"PRIVATE {reciver} {message}\n"
            message_response.clear()
            client_socket.sendall(
                protocol_message.encode("utf-8")
            )
            message_response.wait()
        elif choice == "3":
            print("You logged out of the chatroom")
            client_socket.sendall(
                b"EXIT\n"
            )
            exit_response.wait()
            break
        else:
            print("That was an invalid choice. Please enter 1, 2, or 3")

        
