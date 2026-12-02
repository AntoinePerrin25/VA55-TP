#!/usr/bin/env pybricks-micropython

from pybricks.tools import StopWatch


class EtatRobot:
    """Represente l'etat courant du robot"""

    def __init__(self):
        self.distance = None
        self.couleur = None
        self.reflection = None
        self.erreur = 0
        self.erreur_precedente = 0
        self.integrale_erreur = 0
        self.vitesse = 0
        self.vitesse_rotation = 0
        self.chrono = StopWatch()

    def maj_distance(self, valeur):
        self.distance = valeur

    def maj_couleur(self, couleur, reflection=None):
        self.couleur = couleur
        if reflection is not None:
            self.reflection = reflection

    def maj_erreur(self, erreur):
        self.erreur_precedente = self.erreur
        self.erreur = erreur

    def maj_vitesse(self, vitesse, vitesse_rotation):
        self.vitesse = vitesse
        self.vitesse_rotation = vitesse_rotation

    def temps_ecoule(self):
        return self.chrono.time()

    def __str__(self):
        return "d={} c={} refl={} e={} v={} vr={}".format(
            self.distance, self.couleur, self.reflection,
            self.erreur, self.vitesse, self.vitesse_rotation
        )
