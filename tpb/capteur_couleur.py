#!/usr/bin/env pybricks-micropython

from pybricks.ev3devices import ColorSensor
from pybricks.parameters import Port


class CapteurCouleur:
    """Capteur de couleur EV3."""
    def __init__(self, port=Port.S1, black=9, white=85):
        self.capteur = ColorSensor(port)
        self.black = black
        self.white = white
        self.threshold = (black + white) / 2

    def color(self):
        return self.capteur.color()

    def reflection(self):
        return self.capteur.reflection()

    def zone(self):
        return "noir" if self.reflection() < self.threshold else "blanc"

    def erreur(self, consigne=None):
        xc = consigne if consigne is not None else self.threshold
        return self.reflection() - xc

if __name__ == "__main__":
    from pybricks.tools import wait

    capteur = CapteurCouleur()
    for _ in range(10):
        print("couleur:", capteur.color(), "reflection:", capteur.reflection())
        wait(500)
