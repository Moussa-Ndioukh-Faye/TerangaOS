#!/usr/bin/env python3
"""Ouvre une session SSH dans un vrai terminal et répond aux questions.

Usage : terminal-ssh.py <clé> <port> <commande|exit> ["texte attendu=réponse"…]
« exit » : connexion simple, pour voir l'accueil. Affiche tout, sort avec le
code de la commande.
"""
import os
import pty
import select
import sys
import time

cle, port, commande, *questions = sys.argv[1:]
questions = [q.rsplit("=", 1) for q in questions]
arguments = ["ssh", "-tt", "-i", cle, "-p", port, "-o", "StrictHostKeyChecking=no",
             "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=ERROR", "admin@127.0.0.1"]
if commande == "exit":
    questions.append(["$ ", "exit"])
else:
    arguments.append(commande)

pid, fd = pty.fork()
if pid == 0:
    os.environ["TERM"] = "xterm-256color"
    os.execvp("ssh", arguments)

recu, vu, fin = b"", 0, time.time() + 300
while time.time() < fin:
    if select.select([fd], [], [], 1)[0]:
        try:
            bloc = os.read(fd, 4096)
        except OSError:
            break
        if not bloc:
            break
        recu += bloc
    if questions and questions[0][0].encode() in recu[vu:]:
        vu = len(recu)
        time.sleep(0.5)
        os.write(fd, (questions.pop(0)[1] + "\n").encode())
print(recu.decode("utf-8", "replace").replace("\r", ""))
if time.time() >= fin:
    os.kill(pid, 9)
    sys.exit(124)
sys.exit(os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]))
