#!/usr/bin/env pybricks-micropython

from pybricks.hubs import EV3Brick
from pybricks.parameters import Color
from pybricks.tools import wait


class SonLumiere:
    """Utilisation du haut-parleur et des LEDs de la brique EV3 pour signaler des infos."""

    def __init__(self):
        self.ev3 = EV3Brick()

    def bip(self, frequence=500, duree=200):
        self.ev3.speaker.beep(frequence, duree)

    def led(self, couleur):
        self.ev3.light.on(couleur)

    def led_off(self):
        self.ev3.light.off()

    def clignoter(self, couleur, nb_clignotements=3, duree_ms=200):
        for _ in range(nb_clignotements):
            self.led(couleur)
            wait(duree_ms)
            self.led_off()
            wait(duree_ms)

    def signal_alerte(self):
        self.bip(1000, 150)
        self.clignoter(Color.RED, nb_clignotements=2, duree_ms=150)
