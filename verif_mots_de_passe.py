"""Exercices pédagogiques de comparaison de mots de passe synthétiques."""

import itertools
import json
import sqlite3
import string
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "Test_Mots_De_Passe.db"
MAX_FORCE_BRUTE_CANDIDATES = 100_000


def charger_dictionnaire(fichier):
    """Charge un tableau JSON depuis un chemin ou un nom dans le dépôt."""
    path = Path(fichier)
    if not path.is_absolute():
        path = BASE_DIR / path
    try:
        with path.open("r", encoding="utf-8") as source:
            data = json.load(source)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Fichier de données introuvable : {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON invalide dans {path} : {exc}") from exc
    if not isinstance(data, list) or not all(isinstance(item, str) for item in data):
        raise ValueError(f"Le fichier {path} doit contenir une liste de chaînes.")
    return data


def charger_donnees():
    """Charge les listes utilisées par les exercices."""
    return {
        "mots": charger_dictionnaire("dictionnaire.json"),
        "couleurs": charger_dictionnaire("complement.json"),
        "speciaux": charger_dictionnaire("speciaux.json"),
    }


def charger_utilisateurs(db_path=DB_PATH):
    """Retourne les comptes synthétiques de la base SQLite."""
    path = Path(db_path)
    if not path.is_absolute():
        path = BASE_DIR / path
    try:
        with sqlite3.connect(path) as conn:
            return conn.execute("SELECT login, password FROM utilisateur ORDER BY login").fetchall()
    except sqlite3.Error as exc:
        raise RuntimeError(f"Impossible de lire la base SQLite {path} : {exc}") from exc


def trouver_mot_exact(utilisateurs, mots):
    return [(login, password) for login, password in utilisateurs if password in mots]


def trouver_mot_nombre(utilisateurs, mots, borne=10000):
    """Recherche mot suivi d'un entier de 0 à borne-1."""
    resultat = []
    for login, password in utilisateurs:
        for mot in mots:
            for nombre in range(borne):
                candidat = f"{mot}{nombre}"
                if candidat == password:
                    resultat.append((login, candidat))
                    break
    return resultat


def trouver_mot_couleur(utilisateurs, mots, couleurs):
    resultat = []
    for login, password in utilisateurs:
        for mot in mots:
            for couleur in couleurs:
                if password == mot + couleur:
                    resultat.append((login, password))
                    break
    return resultat


def trouver_mot_special_couleur(utilisateurs, mots, speciaux, couleurs):
    resultat = []
    for login, password in utilisateurs:
        for mot in mots:
            for special in speciaux:
                for couleur in couleurs:
                    candidat = mot + special + couleur
                    if password == candidat:
                        resultat.append((login, candidat))
                        break
    return resultat


def trouver_mot_special_chiffre(utilisateurs, mots, speciaux, borne=100):
    resultat = []
    for login, password in utilisateurs:
        for mot in mots:
            for special in speciaux:
                for nombre in range(borne):
                    candidat = f"{mot}{special}{nombre}"
                    if password == candidat:
                        resultat.append((login, candidat))
                        break
    return resultat


def force_brute(utilisateurs, speciaux, charset=None, max_candidates=MAX_FORCE_BRUTE_CANDIDATES):
    """Recherche des chaînes de 4 caractères, avec un plafond d'essais.

    Retourne (correspondances, nombre_essais, recherche_complete). La recherche est volontairement
    bornée : l'absence de résultat ne signifie pas que la cible est introuvable.
    """
    if max_candidates < 0:
        raise ValueError("max_candidates doit être positif ou nul.")
    if charset is None:
        charset = string.ascii_letters + string.digits + "".join(speciaux)
    charset = "".join(dict.fromkeys(charset))
    cibles = {password: login for login, password in utilisateurs if len(password) == 4}
    trouves = []
    if not cibles or not charset:
        return trouves, 0, not cibles
    essais = 0
    for combinaison in itertools.product(charset, repeat=4):
        if essais >= max_candidates:
            break
        candidat = "".join(combinaison)
        essais += 1
        if candidat in cibles:
            trouves.append((cibles.pop(candidat), candidat))
            if not cibles:
                break
    return trouves, essais, not cibles


def afficher_resultats(titre, resultats):
    print(f"\n{titre}")
    if resultats:
        for login, _candidat in resultats:
            print(f"{login} : correspondance trouvée (valeur masquée)")
    else:
        print("Aucune correspondance trouvée.")


def menu():
    print("\nMenu de vérification — comptes fictifs uniquement")
    print("1 - Mot exact\n2 - Mot + nombre\n3 - Mot + couleur")
    print("4 - Mot + caractère spécial + couleur")
    print("5 - Mot + caractère spécial + nombre")
    print(f"6 - Recherche bornée (4 caractères, {MAX_FORCE_BRUTE_CANDIDATES:,} essais max.)\n7 - Quitter")
    return input("Choisis une option : ").strip()


def main():
    try:
        donnees = charger_donnees()
        utilisateurs = charger_utilisateurs()
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"Erreur de chargement : {exc}")
        return 1

    actions = {
        "1": ("Mot exact", lambda: trouver_mot_exact(utilisateurs, donnees["mots"])),
        "2": ("Mot + nombre", lambda: trouver_mot_nombre(utilisateurs, donnees["mots"])),
        "3": ("Mot + couleur", lambda: trouver_mot_couleur(utilisateurs, donnees["mots"], donnees["couleurs"])),
        "4": ("Mot + caractère spécial + couleur", lambda: trouver_mot_special_couleur(utilisateurs, donnees["mots"], donnees["speciaux"], donnees["couleurs"])),
        "5": ("Mot + caractère spécial + nombre", lambda: trouver_mot_special_chiffre(utilisateurs, donnees["mots"], donnees["speciaux"])),
        "6": ("Recherche bornée sur exactement 4 caractères", lambda: force_brute(utilisateurs, donnees["speciaux"])),
    }
    while True:
        try:
            choix = menu()
        except (EOFError, KeyboardInterrupt):
            print("\nFin du programme.")
            return 0
        if choix == "7":
            print("Fin du programme.")
            return 0
        action = actions.get(choix)
        if action:
            titre, fonction = action
            resultat = fonction()
            if choix == "6":
                correspondances, essais, recherche_complete = resultat
                afficher_resultats(titre, correspondances)
                print(f"Nombre de candidats testés : {essais:,} (plafond : {MAX_FORCE_BRUTE_CANDIDATES:,}).".replace(",", " "))
                if not recherche_complete:
                    print("Plafond atteint : la recherche est incomplète; l’absence de résultat ne prouve pas que la cible est introuvable.")
            else:
                afficher_resultats(titre, resultat)
        else:
            print("Option invalide. Choisis un nombre de 1 à 7.")


if __name__ == "__main__":
    raise SystemExit(main())
