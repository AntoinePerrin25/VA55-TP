#!/usr/bin/env pybricks-micropython

""" Log de l'erreur et le temps de parcours sur le tapis de course, avec la commande laterale DEFINITIVE (PID ici)"""

from pybricks.hubs import EV3Brick
from pybricks.tools import wait, StopWatch

from controleur_moteurs import ControleurMoteurs
from capteur_couleur import CapteurCouleur
from etat_robot import EtatRobot
from logger import Logger
from son_lumiere import SonLumiere
from commande_laterale import CommandePID

BLACK = 9.3
WHITE = 68

USE_ADAPTATIF = False
VITESSE_MAX = 250      
VITESSE_MIN = 220     
TURN_REF = 100             # commande de rotation à partir de laquelle on freine au maximum
PERIODE_MS = 20
TAU_REEL = 0.022           # periode reelle mesurée
LOG_UN_SUR = 5

# Gains PID 
KP = 1.8
KI = 0.0
KD = 0.2
DELTA_MAX = 220


def bouton_presse(ev3):
    return any(ev3.buttons.pressed())

def vitesse_adaptative(turn_rate):
    if not USE_ADAPTATIF:
        return VITESSE_MAX
    charge = min(1, abs(turn_rate) / TURN_REF)
    return VITESSE_MAX - (VITESSE_MAX - VITESSE_MIN) * charge

def main():
    ev3 = EV3Brick()
    moteurs = ControleurMoteurs()
    capteur = CapteurCouleur(black=BLACK, white=WHITE)
    etat = EtatRobot()
    logger = Logger("log_tapis_course.csv")
    signal = SonLumiere()
    commande = CommandePID(kp=KP, ki=KI, kd=KD, delta_max=DELTA_MAX, tau=TAU_REEL)

    moteurs.base.reset()
    chrono = StopWatch()

    # ajout
    i = 0

    try:
        while not bouton_presse(ev3):
            debut_iteration = chrono.time()

            erreur = capteur.erreur()
            turn_rate = commande.calculer(erreur)
            # vitesse = vitesse_adaptative(erreur)
            vitesse = vitesse_adaptative
            moteurs.drive(vitesse, turn_rate)

            i += 1
            if i % LOG_UN_SUR == 0:
             etat.maj_erreur(erreur)
             etat.maj_vitesse(vitesse, turn_rate)
             etat.maj_distance(moteurs.base.distance())
             etat.maj_couleur(None, capteur.reflection())
             logger.log(etat)

            temps_ecoule = chrono.time() - debut_iteration
            wait(max(0, PERIODE_MS - temps_ecoule))

        temps_total_ms = chrono.time()
        print("Chrono arrete a : {} ms".format(temps_total_ms))

    finally:
        moteurs.drive_stop()
        logger.fermer()
        signal.signal_alerte()


if __name__ == "__main__":
    main()