#!/usr/bin/env pybricks-micropython

""" Ici c'est le code pour verifier la frequence 100ms et tester la commande bang-bang sur une ligne droite"""

from pybricks.hubs import EV3Brick
from pybricks.tools import wait, StopWatch

from controleur_moteurs import ControleurMoteurs
from capteur_couleur import CapteurCouleur
from etat_robot import EtatRobot
from logger import Logger
from commande_laterale import CommandeBangBang

BLACK = 9.3
WHITE = 68

VITESSE_ROBOT = 100   
DELTA_BANG_BANG = 80  
PERIODE_MS = 100        


def bouton_presse(ev3):
    return any(ev3.buttons.pressed())


def main():
    ev3 = EV3Brick()
    moteurs = ControleurMoteurs()
    capteur = CapteurCouleur(black=BLACK, white=WHITE)
    etat = EtatRobot()
    logger = Logger("log_bang_bang.csv")
    commande = CommandeBangBang(delta=DELTA_BANG_BANG)

    chrono = StopWatch()

    try:
        while not bouton_presse(ev3):
            debut_iteration = chrono.time()

            erreur = capteur.erreur()
            turn_rate = commande.calculer(erreur)
            moteurs.drive(VITESSE_ROBOT, turn_rate)

            etat.maj_erreur(erreur)
            etat.maj_vitesse(VITESSE_ROBOT, turn_rate)
            etat.maj_distance(moteurs.base.distance())
            etat.maj_couleur(None, capteur.reflection())
            logger.log(etat)

            # respecte la periode d'echantillonnage de 100ms (question 1)
            temps_ecoule = chrono.time() - debut_iteration
            wait(max(0, PERIODE_MS - temps_ecoule))
    finally:
        moteurs.drive_stop()
        logger.fermer()
        print("Log ecrit dans log_bang_bang.csv")


if __name__ == "__main__":
    main()
