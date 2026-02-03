import select, socket, sys

if len(sys.argv) != 2:
    print('Usage:', sys.argv[0], 'port')
    sys.exit(1)

HOST = "134.59.2.169"  # or 'localhost' or '' - Standard loopback interface address
PORT = int(sys.argv[1])  # Port to listen on (non-privileged ports are > 1023)
MAXBYTES = 4096
serversocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
serversocket.bind((HOST, PORT))
serversocket.listen()
socketlist = [serversocket]
pseudos = {}  # Dictionnaire pour stocker les pseudos des clients



while len(socketlist) > 0:
    (readable, _, _) = select.select(socketlist, [], [])
    for s in readable:
        if s == serversocket:  # serversocket receives a connection
            (clientsocket, (addr, port)) = s.accept()
            print("connection from:", addr, port)
            socketlist.append(clientsocket)
            # Recevoir le pseudo du client lors de sa première connexion
            pseudo = clientsocket.recv(MAXBYTES).decode().strip()
            pseudos[clientsocket] = pseudo
        else:  # data is sent from given client
            data = s.recv(MAXBYTES)
            message = data.decode().strip()
            mess = message.split()
            if len(message) > 0:
                if message == "voir":
                    for clientsocket, pseudo in pseudos.items():
                        s.sendall(pseudo.encode() + b" est connecte\n")
                elif mess[0][1:] in pseudos:
                    pass
                else:
                    for el in socketlist:
                        if el != serversocket:
                            el.sendall(pseudos[s].encode() + b": " + data)
            else:  # client has disconnected
                s.close()
                socketlist.remove(s)
                del pseudos[s]
serversocket.close()

