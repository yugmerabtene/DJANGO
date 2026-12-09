#!/usr/bin/env python
"""Point d'entrée en ligne de commande du projet Django."""

import os
import sys


def main():
    """Lance les commandes d'administration de Django."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as erreur:
        raise ImportError(
            "Django est introuvable. Activez l'environnement virtuel et "
            "installez les dépendances avec : pip install -r requirements.txt"
        ) from erreur
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
