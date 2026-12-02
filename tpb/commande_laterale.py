#!/usr/bin/env pybricks-micropython

"""Commandes laterales pour le suivi de ligne"""

TAU = 0.1  # periode d'echantillonnage en secondes (100ms)

class CommandeBangBang:
    """le robot tourne à un angle fixe "delta", a droite ou à gauche selon le signe de l'erreur"""

    def __init__(self, delta):
        self.delta = delta

    def calculer(self, erreur):
        return self.delta if erreur > 0 else -self.delta


class CommandeP:

    def __init__(self, kp):
        self.kp = kp

    def calculer(self, erreur):
        return self.kp * erreur


class CommandePI:

    def __init__(self, kp, ki, delta_max, tau=TAU):
        self.kp = kp
        self.ki = ki
        self.delta_max = delta_max
        self.tau = tau
        self.integrale = 0  # somme(e(n)) * tau, deja au format ki*tau*sum(e)

    def _maj_integrale(self, erreur):
        self.integrale += erreur * self.tau
        if self.ki != 0:
            borne = self.delta_max / self.ki
            if self.integrale > borne:
                self.integrale = borne
            elif self.integrale < -borne:
                self.integrale = -borne

    def _borner(self, delta):
        if delta > self.delta_max:
            return self.delta_max
        if delta < -self.delta_max:
            return -self.delta_max
        return delta

    def calculer(self, erreur):
        self._maj_integrale(erreur)
        delta = self.kp * erreur + self.ki * self.integrale
        return self._borner(delta)

    def reinitialiser(self):
        self.integrale = 0


class CommandePID(CommandePI):
    """commande PID, ajoute la derivee de l'erreur a la commande PI"""

    def __init__(self, kp, ki, kd, delta_max, tau=TAU):
        super().__init__(kp, ki, delta_max, tau)
        self.kd = kd
        self.erreur_precedente = 0

    def calculer(self, erreur):
        self._maj_integrale(erreur)
        derivee = (erreur - self.erreur_precedente) / self.tau
        self.erreur_precedente = erreur

        delta = self.kp * erreur + self.ki * self.integrale + self.kd * derivee
        return self._borner(delta)

    def reinitialiser(self):
        super().reinitialiser()
        self.erreur_precedente = 0
