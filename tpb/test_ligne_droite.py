#!/usr/bin/env pybricks-micropython

from pybricks.hubs import EV3Brick
from pybricks.parameters import Button
from pybricks.tools import wait, StopWatch

from controleur_moteurs import ControleurMoteurs
from capteur_couleur import CapteurCouleur
from etat_robot import EtatRobot
from logger import Logger
from son_lumiere import SonLumiere
from commande_laterale import CommandePID

BLACK = 9.3
WHITE = 68

VITESSE_ROBOT = 180    
PERIODE_MS = 100

# Gains PID 
KP = 2.0
KI = 0.2
KD = 0.03
DELTA_MAX = 150  


def main():
    ev3 = EV3Brick()
    moteurs = ControleurMoteurs()
    capteur = CapteurCouleur(black=BLACK, white=WHITE)
    etat = EtatRobot()
    logger = Logger("log_virage_PID.csv")
    signal = SonLumiere()
    commande = CommandePID(kp=KP, ki=KI, kd=KD, delta_max=DELTA_MAX)

    moteurs.base.reset()
    chrono = StopWatch()

    try:
        # Tourne jusqu'a appui sur le bouton central
        while Button.CENTER not in ev3.buttons.pressed():
            debut_iteration = chrono.time()

            erreur = capteur.erreur()
            turn_rate = commande.calculer(erreur)
            moteurs.drive(VITESSE_ROBOT, turn_rate)

            etat.maj_erreur(erreur)
            etat.maj_vitesse(VITESSE_ROBOT, turn_rate)
            etat.maj_distance(moteurs.base.distance())
            etat.maj_couleur(None, capteur.reflection())
            logger.log(etat)

            temps_ecoule = chrono.time() - debut_iteration
            wait(max(0, PERIODE_MS - temps_ecoule))

        print("Arret. Distance : {} mm".format(moteurs.base.distance()))

    finally:
        moteurs.drive_stop()
        logger.fermer()
        signal.bip(800, 200)


if __name__ == "__main__":
    main()