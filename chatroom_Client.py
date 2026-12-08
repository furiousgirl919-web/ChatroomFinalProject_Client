import socket
import threading
HOST = "127.0.0.1" #make host something user enters personally??
#my personal IP address is 146.86.116.89
PORT = 3500

client_socket = socket.socket(
    socket.AF_INET,
    socket.SOCK_STREAM
)

client_socket.connect((HOST, PORT))

def receive_messages():
    while True:
        try:
            message = client_socket.recv(1024)
            if not message:
                print("Disconnected from server.")
                break

            print("\nServer: ", message.decode("utf-8"))

        except:
            print("Connection lost.")
            break

    receiver_thread = threading.Thread(
        target=receive_messages,
        daemon=True
    )

    receiver_thread.start()

def handle_status_code(message):
    if message.startswith("100"):
        print("You are logged into the chatroom!")
    elif message.startswith("101"):
        print("There is already someone in the chatroom with that username!")
    elif message.startswith("102"):
        print("Your username is too long! It is a maximum of 16 characters")
    elif message.startswith("103"):
        print("Your username contains an invalid charecter! Usernames can only contain a-z, A-Z and/or 0-9")
    elif message.startswith("104"):
        print("You have not entered a username")
    elif message.startswith("200"):
        print("you left the chatroom")
    elif message.startswith("300") or message.startswith("400"):
        print("Your message was sent successfully")
    elif message.startswith("301") or message.startswith("402"):
        print("The message you entered was too long")
    elif message.startswith("401"):
        print("The reciver username you entered cannot be found!")
    elif message.startswith("403"):
        print("The recipient username you entered is invalid")
    elif message.startswith("500"):
        print("an error has occured")
    else:
        print("No status code found")

if __name__ == "__main__":
    print("\nChat Room Login")
    while True:
        username = input("Enter your username to join chatroom: ")
        if username.isalnum() == False or len(username) == 0:
            print("That is an invalid username! Make sure it only contains charecters a-z, A-Z or 0-9")
        
        elif len(username) == 0:
            print("You didn't enter a username!!")

        else:
            protocol_message = f"JOIN {username}\n"
            client_socket.sendall(
                protocol_message.encode("utf-8")
            )
            break
    
    while True:
        print("\n ~Chatroom Menu~")
        print("1. Send a public message")
        print("2. Send a private message")
        print("3. Leave the chatroom")
        print("4. Show connected users")

        choice = input("Enter the number corresponding to the action you want to do: ")

        if choice == "1":
            message = input("Enter message: ")
            protocol_message = f"PUBLIC {message}\n"
            client_socket.sendall(
                protocol_message.encode("utf-8")
            )
        elif choice == "2":
            reciver = input("Who do you want to send a message to? ")
            message = input("Enter message: ")
            protocol_message = f"PRIVATE {reciver} {message}\n"
            client_socket.sendall(
                protocol_message.encode("utf-8")
            )
        elif choice == "3":
            print("You logged out of the chatroom")
            client_socket.sendall(
                b"EXIT\n"
            )
            break
        else:
            print("That was an invalid choice. Please enter 1, 2, 3, or 4")

        
