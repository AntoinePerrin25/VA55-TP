#!/usr/bin/env python3

import socket


class ServeurWifi:
    """Serveur tournant sur l'ordinateur"""

    def __init__(self, port=9999, max_clients=5):
        self.socket_serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket_serveur.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.socket_serveur.bind(("0.0.0.0", port))
        self.socket_serveur.listen(max_clients)
        self.clients = []  # liste de tuples (connexion, adresse)

    def attendre_connexion(self):
        connexion, adresse = self.socket_serveur.accept()
        self.clients.append((connexion, adresse))
        return connexion, adresse

    def send(self, connexion, message):
        connexion.sendall(message.encode("utf-8"))

    def receive(self, connexion, taille_buffer=1024):
        donnees = connexion.recv(taille_buffer)
        return donnees.decode("utf-8") if donnees else None

    def diffuser(self, message, sauf=None):
        for connexion, _ in self.clients:
            if connexion is not sauf:
                self.send(connexion, message)

    def fermer(self):
        for connexion, _ in self.clients:
            connexion.close()
        self.socket_serveur.close()


class ClientWifi:
    """Client tournant sur un robot, qui se connecte au serveur (point d'acces)"""

    def __init__(self, adresse_serveur, port=9999):
        self.socket_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket_client.connect((adresse_serveur, port))

    def send(self, message):
        self.socket_client.sendall(message.encode("utf-8"))

    def receive(self, taille_buffer=1024):
        donnees = self.socket_client.recv(taille_buffer)
        return donnees.decode("utf-8") if donnees else None

    def fermer(self):
        self.socket_client.close()
