"""Gestion des objets, du fichier CSV, des statistiques et des graphiques."""

from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

#### Les graphiques sont enregistres en PNG, sans ouvrir de fenetre.
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from activities import Activity


class Sports:
    COLS = ["id", "sport", "date", "duration_minutes", "distance_km"]

    def __init__(self, fichier):
        self.fichier = Path(fichier)
        self.acts = []
        self.charger()

    def charger(self):
        """Charge le CSV puis reconstruit une liste d'objets Activity."""
        try:

            df = pd.read_csv(self.fichier, dtype=str, keep_default_na=False)
        except FileNotFoundError:
            ##### Premier lancement : on commence avec une liste vide.
            return
        except pd.errors.EmptyDataError:
            raise ValueError("Le CSV est vide : la ligne des colonnes est manquante.")

        if list(df.columns) != self.COLS:
            raise ValueError("Colonnes CSV attendues : " + ", ".join(self.COLS))

        liste = []
        ids = set()
        for index, row in df.iterrows():
            try:
                act = Activity(
                    row["id"],
                    row["sport"],
                    row["date"],
                    row["duration_minutes"],
                    row["distance_km"],
                )
                if act.id in ids:
                    raise ValueError("Identifiant deja utilise.")
            except (ValueError, TypeError) as err:
                raise ValueError(f"CSV, ligne {index + 2} : {err}") from err
            ids.add(act.id)
            liste.append(act)
        self.acts = liste

    def _save(self, acts):
        """Sauvegarde une liste avec Pandas et with open."""
        rows = []
        for act in acts:
            rows.append(act.en_dict())
        df = pd.DataFrame(rows, columns=self.COLS)

        temp = self.fichier.with_suffix(".csv.tmp")
        try:
            with open(temp, "w", encoding="utf-8", newline="") as file:
                df.to_csv(file, index=False)
            temp.replace(self.fichier)
        finally:
            if temp.exists():
                temp.unlink()

    def tableau(self):
        rows = []
        for act in self.acts:
            rows.append(act.en_dict())
        return pd.DataFrame(rows, columns=self.COLS)

    def chercher(self, num):
        for act in self.acts:
            if act.id == num:
                return act
        raise ValueError("Aucune activite avec cet identifiant.")

    def ajouter(self, sport, date, duree, distance=None):
        num_suiv = 1
        for act in self.acts:
            num_suiv = max(num_suiv, act.id + 1)
        act = Activity(num_suiv, sport, date, duree, distance)
        liste = self.acts + [act]
        self._save(liste)
        self.acts = liste
        return act

    def modifier(self, num, sport, date, duree, distance=None):
        self.chercher(num)
        nouvelle = Activity(num, sport, date, duree, distance)
        liste = []
        for act in self.acts:
            if act.id == num:
                liste.append(nouvelle)
            else:
                liste.append(act)
        self._save(liste)
        self.acts = liste

    def supprimer(self, num):
        self.chercher(num)
        liste = []
        for act in self.acts:
            if act.id != num:
                liste.append(act)
        self._save(liste)
        self.acts = liste

    def filtrer(self, sport):
        df = self.tableau()
        return df.loc[df["sport"] == sport.strip().capitalize()]

    def statistiques(self):
        """NumPy calcule les statistiques sur le tableau des durees."""
        if not self.acts:

            return None

        df = self.tableau()

        durees = np.array(df["duration_minutes"], dtype=float)

        return {
            "count": len(durees),
            "total_minutes": float(np.sum(durees)),
            "mean_minutes": float(np.mean(durees)),
            "min_minutes": float(np.min(durees)),
            "max_minutes": float(np.max(durees)),
            "std_minutes": float(np.std(durees)),
        }

    def bilan_semaine(self):
        """Somme des durees par semaine, du lundi au dimanche."""

        df = self.tableau()

        if df.empty:

            return pd.Series(dtype=float)

        dates = pd.to_datetime(df["date"], format="%Y-%m-%d")

        df["week"] = dates.dt.to_period("W-SUN").dt.start_time

        bilan = df.groupby("week")["duration_minutes"].sum().sort_index()

        # On affiche aussi les semaines sans activite entre la premiere et la derniere.

        semaines = pd.date_range(bilan.index.min(), bilan.index.max(), freq="W-MON")

        return bilan.reindex(semaines, fill_value=0)

    def graphiques(self, dossier):

        if not self.acts:
            return []

        dossier = Path(dossier)
        dossier.mkdir(parents=True, exist_ok=True)
        df = self.tableau()
        fichiers = []

        # Premier graphique : duree par semaine
        bilan = self.bilan_semaine()
        fig, ax = plt.subplots(figsize=(9, 5))

        ax.plot(bilan.index, bilan.values, marker="o", color="royalblue")
        ax.set_title("Duree des activites par semaine")
        ax.set_xlabel("Debut de semaine (lundi)")
        ax.set_ylabel("Duree totale (minutes)")

        step = max(1, (len(bilan) + 7) // 8)
        ax.set_xticks(bilan.index[::step])
        ax.set_ylim(bottom=0)
        ax.grid(alpha=0.25)

        fig.autofmt_xdate()
        fig.tight_layout()

        path = dossier / "duree_par_semaine.png"
        fig.savefig(path, dpi=150)
        plt.close(fig)
        fichiers.append(path)

        # Deuxieme graphique : duree par sport
        par_sport = df.groupby("sport")["duration_minutes"].sum()
        fig, ax = plt.subplots(figsize=(9, 5))

        ax.bar(par_sport.index, par_sport.values, color="seagreen")
        ax.set_title("Temps consacre a chaque sport")
        ax.set_xlabel("Sport")
        ax.set_ylabel("Duree totale (minutes)")
        ax.tick_params(axis="x", labelrotation=30)

        fig.tight_layout()

        path = dossier / "duree_par_sport.png"
        fig.savefig(path, dpi=150)
        plt.close(fig)
        fichiers.append(path)

        # Troisieme graphique : duree de chaque seance
        noms = []
        for index, row in df.iterrows():
            noms.append(f"{row['sport']}\n#{row['id']}")

        fig, ax = plt.subplots(figsize=(10, 5))
        pos = range(len(df))

        barres = ax.bar(pos, df["duration_minutes"], color="darkorange")
        ax.bar_label(barres, fmt="%g min", padding=4)
        ax.set_xticks(pos, noms, rotation=30, ha="right")
        ax.margins(y=0.2)

        ax.set_title("Duree de chaque seance")
        ax.set_xlabel("Sport et identifiant de la seance")
        ax.set_ylabel("Duree (minutes)")

        fig.tight_layout()

        path = dossier / "repartition_durees.png"
        fig.savefig(path, dpi=150)
        plt.close(fig)
        fichiers.append(path)

        return fichiers
