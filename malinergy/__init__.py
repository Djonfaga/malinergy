"""Malinergy : les chiffres de l'électricité au Mali, avec leur source.

``malinergy.datasets``
    Lit et contrôle les tableaux de ``malinergy/data``. Chaque tableau nomme sa
    source et la page où le chiffre se trouve.

``malinergy.analysis``
    Les calculs : la facture d'un client, le coût d'un kilowattheure solaire,
    les pertes, l'écart entre le prix et le coût, la comparaison des sources.

``malinergy.export``, ``malinergy.report``, ``malinergy.pdf``
    Ce qui sort : les fichiers du site, les téléchargements et le rapport.

Une règle : aucun chiffre sur le Mali n'est écrit dans le code. Tout vient des
fichiers de données, où chacun peut le vérifier.
"""

__version__ = "1.0.0"

from malinergy.datasets import Donnees, charger

__all__ = ["Donnees", "__version__", "charger"]
