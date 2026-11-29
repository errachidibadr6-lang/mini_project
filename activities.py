"""Une seance sportive : constructeur, attributs et methodes."""

from datetime import datetime
from math import isfinite


class Activity:
    """Represente une seule activite sportive."""

    def __init__(self, num, sport, date, duree, distance=None):
        # On verifie les valeurs avant de creer l'objet.
        self.id = int(num)
        if self.id <= 0 or str(self.id) != str(num):
            raise ValueError("L'identifiant doit etre un entier positif.")

        self.sport = str(sport).strip().capitalize()
        if not self.sport:
            raise ValueError("Le sport ne peut pas etre vide.")

        jour = datetime.strptime(date, "%Y-%m-%d")
        if jour.strftime("%Y-%m-%d") != date:
            raise ValueError("La date doit respecter le format AAAA-MM-JJ.")
        self.date = date

        self.duree = float(duree)
        if not isfinite(self.duree) or self.duree <= 0:
            raise ValueError("La duree doit etre un nombre positif et fini.")

        self.distance = None
        if distance is not None and distance != "":
            self.distance = float(distance)
            if not isfinite(self.distance) or self.distance < 0:
                raise ValueError("La distance doit etre positive ou nulle et finie.")

    def en_dict(self):
        """Transforme l'objet en dictionnaire pour construire un DataFrame."""
        return {
            "id": self.id,
            "sport": self.sport,
            "date": self.date,
            "duration_minutes": self.duree,
            "distance_km": self.distance,
        }

    def __str__(self):
        """Permet d'afficher une activite avec print(act)."""
        distance = "non renseignee"
        if self.distance is not None:
            distance = f"{self.distance:g} km"
        return (
            f"[{self.id}] {self.date} | {self.sport} | "
            f"{self.duree:g} min | Distance : {distance}"
        )
