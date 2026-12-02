#!/usr/bin/env pybricks-micropython

from pybricks.tools import StopWatch


class Logger:
    """Ecrit l'etat du robot dans un fichier .csv"""

    def __init__(self, chemin_fichier="log.csv"):
        self.chemin_fichier = chemin_fichier
        self.chrono = StopWatch()
        self.fichier = open(self.chemin_fichier, "w")
        # En-tete du csv
        self.fichier.write("temps_ms,erreur,vitesse,vitesse_rotation,distance,reflection\n")

    def log(self, etat_robot):
        temps_ms = self.chrono.time()
        ligne = "{},{},{},{},{},{}\n".format(
            temps_ms,
            etat_robot.erreur,
            etat_robot.vitesse,
            etat_robot.vitesse_rotation,
            etat_robot.distance,
            etat_robot.reflection,
        )
        self.fichier.write(ligne)
        self.fichier.flush()

    def fermer(self):
        self.fichier.close()


if __name__ == "__main__":
    # Exemple d'utilisation
    from etat_robot import EtatRobot
    from pybricks.tools import wait

    etat = EtatRobot()
    logger = Logger("test_log.csv")

    for i in range(5):
        etat.maj_erreur(i * 2)
        logger.log(etat)
        wait(100)

    logger.fermer()
