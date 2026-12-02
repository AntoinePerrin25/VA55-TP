#!/usr/bin/env pybricks-micropython

from pybricks.hubs import EV3Brick
from pybricks.tools import wait

from capteur_couleur import CapteurCouleur

NB_ECHANTILLONS = 20
PERIODE_MS = 50


def mesurer_moyenne(capteur, ev3):
    total = 0
    for _ in range(NB_ECHANTILLONS):
        total += capteur.reflection()
        wait(PERIODE_MS)
    return total / NB_ECHANTILLONS


def attendre_bouton(ev3):
    while not any(ev3.buttons.pressed()):
        wait(10)
    while any(ev3.buttons.pressed()):
        wait(10)


def main():
    ev3 = EV3Brick()
    capteur = CapteurCouleur()

    ev3.screen.clear()
    ev3.screen.print("Calibration ligne")
    ev3.screen.print("Pose capteur sur")
    ev3.screen.print("le NOIR, appuie")
    ev3.screen.print("sur un bouton.")
    attendre_bouton(ev3)

    black = mesurer_moyenne(capteur, ev3)

    ev3.screen.clear()
    ev3.screen.print("Noir mesure:", black)
    ev3.screen.print("Pose capteur sur")
    ev3.screen.print("le BLANC, appuie")
    ev3.screen.print("sur un bouton.")
    attendre_bouton(ev3)

    white = mesurer_moyenne(capteur, ev3)

    threshold = (black + white) / 2

    ev3.screen.clear()
    ev3.screen.print("BLACK =", round(black, 1))
    ev3.screen.print("WHITE =", round(white, 1))
    ev3.screen.print("threshold =", round(threshold, 1))

    print("BLACK =", black)
    print("WHITE =", white)
    print("threshold =", threshold)

    # Sauvegarde dans un fichier texte pour reutilisation directe dans le TP2
    with open("calibration.txt", "w") as f:
        f.write("BLACK={}\n".format(black))
        f.write("WHITE={}\n".format(white))
        f.write("threshold={}\n".format(threshold))

    wait(5000)

if __name__ == "__main__":
    main()
