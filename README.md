# Vérificateur de mots de passe — démonstration pédagogique

Ce projet reprend un exercice de TP : comparer des mots de passe fictifs à des listes de mots et tester quelques formes simples de combinaison. Il sert à illustrer des idées de recherche par dictionnaire sur un jeu fermé de données synthétiques.

**Usage sur des données synthétiques uniquement.** N’ajoutez aucun compte, mot de passe ou autre donnée réelle. Les identifiants et valeurs présents dans ce dépôt sont inventés et reconnaissables comme données de démonstration.

## Installation et lancement

Le projet utilise uniquement la bibliothèque standard de Python 3. Aucune dépendance externe n’est nécessaire.

Depuis n’importe quel répertoire, lancez :

```bash
python3 ./verif_mots_de_passe.py
```

Dans une copie locale du dépôt, vous pouvez aussi vous placer à sa racine puis exécuter :

```bash
python3 verif_mots_de_passe.py
```

Le programme trouve les fichiers JSON et la base SQLite à partir de l’emplacement du script, et non du répertoire courant. Le menu propose les recherches exactes, les variantes mot + nombre, mot + couleur et mot + caractère spécial, ainsi qu’une recherche par force brute.

## Structure

- `verif_mots_de_passe.py` : fonctions de recherche et menu, sans exécution au moment de l’import.
- `dictionnaire.json`, `complement.json`, `speciaux.json` : listes de chaînes synthétiques utilisées par les exercices.
- `Test_Mots_De_Passe.db` : base SQLite d’exemple contenant uniquement des comptes `DEMO_`.
- `schema.sql` : schéma et seed SQL pour recréer les données de démonstration.
- `tests/test_verif_mots_de_passe.py` : tests unitaires courts.

Pour recréer la base depuis la racine du dépôt :

```bash
python3 -c "import sqlite3; c=sqlite3.connect('Test_Mots_De_Passe.db'); c.executescript(open('schema.sql', encoding='utf-8').read()); c.close()"
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

Les tests vérifient le chargement des données et des recherches déterministes. Ils ne lancent pas la force brute exhaustive.

## Limites

La force brute teste exactement quatre caractères, comme indiqué au tableau du TP. Son alphabet par défaut comprend les lettres ASCII, les chiffres et les caractères de `speciaux.json`. Le nombre de combinaisons croît très vite avec la taille de cet alphabet ; le choix de cette option peut donc prendre longtemps. Le moteur s’arrête quand toutes les cibles de quatre caractères ont été trouvées. Les recherches par dictionnaire ne couvrent que les listes et bornes codées dans cet exercice.

Ce programme n’est ni un outil d’audit de systèmes ni un mécanisme de stockage sécurisé. La base d’exemple conserve volontairement des chaînes en clair afin de faciliter le TP. Ne l’utilisez qu’avec les comptes fictifs fournis et ne la connectez à aucun système réel.
