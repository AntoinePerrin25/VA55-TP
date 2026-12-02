#!/usr/bin/env pybricks-micropython


class GestionnaireEvenements:
    """Gestion simple d'evenements par abonnement (pattern observateur)"""

    def __init__(self):
        self.abonnes = {}  # {nom_evenement: [callback, ...]}

    def abonner(self, nom_evenement, callback):
        self.abonnes.setdefault(nom_evenement, []).append(callback)

    def declencher(self, nom_evenement, donnee=None):
        for callback in self.abonnes.get(nom_evenement, []):
            callback(donnee)


class SurveillanceZone:
    """Declenche un evenement quand la zone detectee par le capteur couleur change par rapport a la derniere mesure"""

    def __init__(self, capteur_couleur, gestionnaire):
        self.capteur_couleur = capteur_couleur
        self.gestionnaire = gestionnaire
        self.zone_precedente = None

    def verifier(self):
        zone_actuelle = self.capteur_couleur.zone()
        if zone_actuelle != self.zone_precedente:
            self.gestionnaire.declencher("changement_zone", {
                "ancienne_zone": self.zone_precedente,
                "nouvelle_zone": zone_actuelle,
            })
            self.zone_precedente = zone_actuelle


class SurveillanceProximite:
    """Declenche un evenement quand la distance mesuree passe sous un seuil donne"""

    def __init__(self, capteur_distance, seuil, gestionnaire):
        self.capteur_distance = capteur_distance
        self.seuil = seuil
        self.gestionnaire = gestionnaire
        self.deja_declenche = False

    def verifier(self):
        distance = self.capteur_distance.distance()
        if distance < self.seuil and not self.deja_declenche:
            self.gestionnaire.declencher("proximite_atteinte", {"distance": distance})
            self.deja_declenche = True
        elif distance >= self.seuil:
            self.deja_declenche = False


if __name__ == "__main__":
    # Exemple d'utilisation
    from capteur_couleur import CapteurCouleur
    from pybricks.tools import wait

    def on_changement_zone(donnee):
        print("Zone changee:", donnee["ancienne_zone"], "->", donnee["nouvelle_zone"])

    gestionnaire = GestionnaireEvenements()
    gestionnaire.abonner("changement_zone", on_changement_zone)

    capteur = CapteurCouleur()
    surveillance = SurveillanceZone(capteur, gestionnaire)

    while True:
        surveillance.verifier()
        wait(100)
