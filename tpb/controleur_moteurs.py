#!/usr/bin/env pybricks-micropython

from pybricks.ev3devices import Motor
from pybricks.parameters import Port, Stop
from pybricks.robotics import DriveBase


class ControleurMoteurs:
    """Pilotage du robot (deux moteurs, entrainement differentiel)"""

    def __init__(self, port_droit=Port.C, port_gauche=Port.B,
                 diametre_roue=55.5, entraxe=104):
        self.moteur_droit = Motor(port_droit)
        self.moteur_gauche = Motor(port_gauche)
        self.diametre_roue = diametre_roue
        self.entraxe = entraxe
        # DriveBase attend (left_motor, right_motor, ...) dans cet ordre
        self.base = DriveBase(self.moteur_gauche, self.moteur_droit,
                               wheel_diameter=diametre_roue, axle_track=entraxe)

    def forward(self, speed):
        self.moteur_droit.run(speed)
        self.moteur_gauche.run(speed)

    def rotate(self, angle, aSpeed):
        angle_moteur = angle * self.entraxe / self.diametre_roue
        vitesse_moteur = abs(aSpeed) * self.entraxe / self.diametre_roue

        # NOTE : le sens (quelle roue avance/recule) depend du branchement.
        # Si le robot tourne dans le mauvais sens, inverser les signes ci-dessous.
        self.moteur_droit.run_angle(vitesse_moteur, angle_moteur, wait=False)
        self.moteur_gauche.run_angle(vitesse_moteur, -angle_moteur, wait=True)

    def stop(self):
        self.moteur_droit.stop(Stop.BRAKE)
        self.moteur_gauche.stop(Stop.BRAKE)

    def drive(self, vitesse_entrainement, vitesse_rotation):
        self.base.drive(vitesse_entrainement, vitesse_rotation)

    def drive_stop(self):
        self.base.stop()


if __name__ == "__main__":
    from pybricks.tools import wait

    ctrl = ControleurMoteurs()
    ctrl.forward(200)
    wait(2000)
    ctrl.stop()
    ctrl.rotate(90, 100)
    ctrl.stop()
