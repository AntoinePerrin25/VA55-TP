#!/usr/bin/env pybricks-micropython

from pybricks.tools import wait
from pybricks.parameters import Color

from controleur_moteurs import ControleurMoteurs
from capteur_distance import CapteurDistance
from capteur_couleur import CapteurCouleur
from etat_robot import EtatRobot
from afficheur_lcd import AfficheurLCD
from logger import Logger
from son_lumiere import SonLumiere
from gestion_evenements import GestionnaireEvenements, SurveillanceZone, SurveillanceProximite


BLACK = 9
WHITE = 85
SEUIL_PROXIMITE = 20  
NB_ITERATIONS = 30
PERIODE_MS = 200


def on_changement_zone(donnee):
    print("Changement de zone:", donnee["ancienne_zone"], "->", donnee["nouvelle_zone"])


def on_proximite(donnee):
    print("Objet proche detecte, distance =", donnee["distance"])


def main():
    # Initialisation de toutes les classes
    moteurs = ControleurMoteurs()
    capteur_dist = CapteurDistance()
    capteur_coul = CapteurCouleur(black=BLACK, white=WHITE)
    etat = EtatRobot()
    lcd = AfficheurLCD()
    logger = Logger("test_main_log.csv")
    signal = SonLumiere()

    gestionnaire = GestionnaireEvenements()
    gestionnaire.abonner("changement_zone", on_changement_zone)
    gestionnaire.abonner("proximite_atteinte", on_proximite)
    surveillance_zone = SurveillanceZone(capteur_coul, gestionnaire)
    surveillance_prox = SurveillanceProximite(capteur_dist, SEUIL_PROXIMITE, gestionnaire)

    print("Type de capteur de distance detecte:", capteur_dist.type_capteur)
    signal.bip(600, 150)
    lcd.message("Test TP1 en cours...")

    moteurs.forward(150)
    wait(1000)
    moteurs.stop()
    wait(300)
    moteurs.rotate(90, 90)
    moteurs.stop()

    for i in range(NB_ITERATIONS):
        etat.maj_distance(capteur_dist.distance())
        etat.maj_couleur(capteur_coul.color(), capteur_coul.reflection())

        surveillance_zone.verifier()
        surveillance_prox.verifier()

        logger.log(etat)
        lcd.status(etat)

        wait(PERIODE_MS)

    moteurs.drive(100, 0)
    wait(1000)
    moteurs.drive_stop()

    # Fin 
    logger.fermer()
    signal.signal_alerte()
    lcd.message("Test termine")


if __name__ == "__main__":
    main()
