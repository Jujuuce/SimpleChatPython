import os, socket, sys, select

cheminFifo = "killer.fifo" + str(os.getpid())
cheminLog = "killer.log" + str(os.getpid())

os.mkfifo(cheminFifo)

outputFile = os.open(cheminLog, os.O_TRUNC | os.O_WRONLY | os.O_CREAT)

MAXBYTES = 4096

if len(sys.argv) != 3:
    print('Usage:', sys.argv[0], 'hote port')
    sys.exit(1)

HOST = sys.argv[1]
PORT = int(sys.argv[2])
pseudo = input("Donnez votre pseudo : ")
sockaddr = (HOST, PORT)
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect(sockaddr)
print('connected to:', sockaddr)

s.send(pseudo.encode())

pid = os.fork()
print(pid)
if pid == 0 :
    print(str(os.getpid))

    pid1 = os.fork()

    if pid1 == 0:
        os.execv("/usr/bin/xterm", ["xterm", "-e", "cat > " + cheminFifo])

    else:

        pid2 = os.fork()

        if pid2 == 0:
            os.execv("/usr/bin/xterm", ["xterm", "-e", "tail -f "+ cheminLog])

        else:

            inputFile = os.open(cheminFifo, os.O_RDONLY)

            inputs = [s, inputFile]
            outputs = []

            while inputs:
                readable, writable, exceptional = select.select(inputs, outputs, inputs)

                for sock in readable:
                    if sock is s:
                        data = s.recv(MAXBYTES)
                        if not data:
                            print("Connection closed by server.")
                            inputs.remove(s)
                        else:
                            os.write(outputFile, data)
                    else:
                        line = os.read(sock, MAXBYTES)
                        if not line:
                            inputs.remove(sys.stdin)
                        else:
                            s.send(line)

                for sock in exceptional:
                    print("Exceptional condition on", sock.getpeername())
                    inputs.remove(sock)
                    if sock in outputs:
                        outputs.remove(sock)
                    sock.close()

sys.exit(0)