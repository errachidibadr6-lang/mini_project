"""Point d'entree : menu dans le terminal et gestion des saisies."""

from pathlib import Path

import numpy as np
import pandas as pd

from sports import Sports


def nombre(msg, defaut=None, facultatif=False):
    """Redemande un nombre si la conversion echoue."""
    while True:
        texte = input(msg).strip()
        if texte == "" and (facultatif or defaut is not None):
            return defaut
        if facultatif and texte == "-":
            return None
        try:
            valeur = float(texte.replace(",", "."))
            if not np.isfinite(valeur):
                raise ValueError
            return valeur
        except ValueError:
            print("Entrez un nombre fini, par exemple 30 ou 4.5.")


def saisir(actuelle=None):
    if actuelle is None:
        sport = input("Sport : ").strip()
        date = input("Date (AAAA-MM-JJ) : ").strip()
        duree = nombre("Duree (minutes) : ")
        distance = nombre("Distance (km, Entree si inconnue) : ", facultatif=True)
    else:
        print("Entree conserve la valeur actuelle ; '-' efface la distance.")
        sport = input(f"Sport [{actuelle.sport}] : ").strip() or actuelle.sport
        date = input(f"Date [{actuelle.date}] : ").strip() or actuelle.date
        duree = nombre(
            f"Duree [{actuelle.duree:g} min] : ",
            defaut=actuelle.duree,
        )
        distance = nombre(
            f"Distance [{actuelle.distance} km] : ",
            defaut=actuelle.distance, facultatif=True,
        )
    return sport, date, duree, distance


def afficher(df):
    if df.empty:
        print("Aucune activite a afficher.")
    else:
        print(df.sort_values(["date", "id"]).to_string(index=False, na_rep="-"))


def afficher_stats(suivi):
    stats = suivi.statistiques()
    if stats is None:
        print("Ajoutez une activite pour calculer les statistiques.")
        return
    print(f"Nombre de seances : {stats['count']}")
    print(f"Duree totale     : {stats['total_minutes']:.2f} min")
    print(f"Duree moyenne    : {stats['mean_minutes']:.2f} min")
    print(f"Duree minimale   : {stats['min_minutes']:.2f} min")
    print(f"Duree maximale   : {stats['max_minutes']:.2f} min")
    print(f"Ecart-type       : {stats['std_minutes']:.2f} min")
    print("\nBilan par semaine (date du lundi) :")
    print(suivi.bilan_semaine().to_string())


def main():
    dossier = Path(__file__).resolve().parent
    fichier = dossier / "activities.csv"
    try:
        suivi = Sports(fichier)
    except (OSError, ValueError, pd.errors.ParserError) as err:
        print(f"Impossible de charger les donnees : {err}")
        print("Corrigez le CSV avant de relancer le programme.")
        return 1

    print("SUIVI DES ACTIVITES SPORTIVES")
    print(f"Fichier de donnees : {fichier}")
    while True:
        print("\n1. Ajouter une activite")
        print("2. Afficher les activites")
        print("3. Modifier une activite")
        print("4. Supprimer une activite")
        print("5. Afficher les statistiques")
        print("6. Generer les graphiques PNG")
        print("7. Filtrer par sport")
        print("0. Quitter")
        try:
            choix = input("Votre choix : ").strip()
            if choix == "0":
                print("Au revoir ! Les modifications sont deja sauvegardees.")
                return 0
            elif choix == "1":
                act = suivi.ajouter(*saisir())
                print("Activite enregistree :", act)
            elif choix == "2":
                afficher(suivi.tableau())
            elif choix == "3":
                num = int(input("Identifiant a modifier : "))
                actuelle = suivi.chercher(num)
                suivi.modifier(num, *saisir(actuelle))
                print("Activite modifiee et sauvegardee.")
            elif choix == "4":
                num = int(input("Identifiant a supprimer : "))
                print(suivi.chercher(num))
                if input("Confirmer la suppression (o/n) : ").strip().lower() == "o":
                    suivi.supprimer(num)
                    print("Activite supprimee et sauvegardee.")
                else:
                    print("Suppression annulee.")
            elif choix == "5":
                afficher_stats(suivi)
            elif choix == "6":
                graphs = dossier / "graphiques"
                fichiers = suivi.graphiques(graphs)
                if not fichiers:
                    print("Ajoutez une activite pour generer les graphiques.")
                for path in fichiers:
                    print("Graphique enregistre :", path)
            elif choix == "7":
                sport = input("Sport recherche : ")
                afficher(suivi.filtrer(sport))
            else:
                print("Choix invalide. Entrez un numero du menu.")
        except (ValueError, OSError, pd.errors.ParserError) as err:
            print(f"Erreur : {err}")
            print("L'operation n'a pas ete terminee. Vous pouvez reessayer.")
        except (EOFError, KeyboardInterrupt):
            print("\nFin du programme.")
            return 0


if __name__ == "__main__":
    raise SystemExit(main())
