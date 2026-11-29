# Mini projet : suivi des activites sportives

Application Python en ligne de commande pour enregistrer des activites sportives, les modifier, les filtrer et consulter des statistiques et des graphiques.

## Installation et lancement

Installez Python 3, puis ouvrez un terminal dans le dossier du projet :

```sh
python -m venv .venv
```

Activez l'environnement virtuel :

- Windows (invite de commandes) : `.venv\Scripts\activate.bat`
- macOS / Linux : `source .venv/bin/activate`

```sh
python -m pip install -r requirements.txt
python main.py
```

## Fichiers

- `main.py` : menu interactif et saisies.
- `activities.py` : classe `Activity` et validation des valeurs.
- `sports.py` : gestion des activites, sauvegarde CSV, statistiques et graphiques.
- `activities.csv` : donnees des activites ; le fichier fourni contient uniquement les colonnes.

Les modifications sont sauvegardees automatiquement dans `activities.csv`. Les graphiques sont generes dans `graphiques/` avec l'option 6 du menu.

## Travail en equipe

Chaque partenaire doit avoir un compte GitHub et accepter l'invitation du proprietaire pour pouvoir envoyer ses modifications directement au depot.

Apres avoir clone le depot, creez une branche pour chaque modification :

```sh
git pull origin main
git switch -c ma-modification
# Modifiez les fichiers, puis :
git add .
git commit -m "Description de la modification"
git push -u origin ma-modification
```

Ouvrez ensuite une pull request sur GitHub pour que les partenaires puissent relire les modifications avant de les integrer dans `main`.
