#!/usr/bin/env pybricks-micropython

from pybricks.ev3devices import InfraredSensor, UltrasonicSensor
from pybricks.parameters import Port

class CapteurDistance:
    """Capteur de distance generique pour detecter automatiquement le type de capteur branché sur le port donné"""

    def __init__(self, port=Port.S2):
        self.type_capteur = None
        self.capteur = None

        try:
            self.capteur = InfraredSensor(port)
            self.type_capteur = "IR"
        except OSError:
            pass

        if self.capteur is None:
            try:
                self.capteur = UltrasonicSensor(port)
                self.type_capteur = "Ultrason"
            except OSError:
                pass

        if self.capteur is None:
            raise OSError(
                "Aucun capteur IR ou Ultrason detecte sur le port {}".format(port)
            )

    def distance(self):
        return self.capteur.distance()

if __name__ == "__main__":
    from pybricks.tools import wait

    capteur = CapteurDistance()
    print("Type de capteur detecte :", capteur.type_capteur)

    for _ in range(10):
        print(capteur.distance())
        wait(500)
