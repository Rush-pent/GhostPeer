"""GhostPeer - Command Line Interface."""




def ask_port():
    while True:
        value = input("Port (1024-655335): ").strip()

        try:
            port = int(value)

            if 1024 <= port <= 65535:
                return port

            print("[ERROR] Port must be between 1024 and 65535.")

        except ValueError:
            print("[ERROR] Please enter a valid port number.")


def create_session():
    port = ask_port()

    from ghostpeer.session import host_session

    host_session(port)

def connect_to_peer():
    address = input("Peer IP address or hostname: ").strip()

    if not address:
        print("[ERROR] Peer address is required.")
        return

    port = ask_port()


    from ghostpeer.session import join_session

    join_session(address, port)



def run():
    while True:
        print("\n========== GHOSTPEER ==========")
        print("Private | Encrypted | Ephemeral")
        print("===============================")
        print("[1] Create Session")
        print("[2] Join Session")
        print("[0] Exit")
        print("===============================")

        choice = input("Select an option: ").strip()

        if choice == "1":
            create_session()

        elif choice == "2":
            connect_to_peer()

        elif choice == "0":
            print("GhostPeer closed.")
            break

        else:
            print("[ERROR] Invalid option.")


            