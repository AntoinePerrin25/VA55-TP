#!/usr/bin/env pybricks-micropython

from pybricks.hubs import EV3Brick

class AfficheurLCD:
    """Affichage des informations du robot sur l'ecran LCD de la brique EV3."""

    def __init__(self):
        self.ev3 = EV3Brick()

    def status(self, etat_robot):
        self.ev3.screen.clear()
        self.ev3.screen.print("Distance:", etat_robot.distance)
        self.ev3.screen.print("Couleur:", etat_robot.couleur)
        self.ev3.screen.print("Reflection:", etat_robot.reflection)
        self.ev3.screen.print("Erreur:", etat_robot.erreur)
        self.ev3.screen.print("Vitesse:", etat_robot.vitesse)

    def message(self, texte):
        self.ev3.screen.clear()
        self.ev3.screen.print(texte)
