"""
Indice de fiabilite CarFlipper
===============================

Note de fiabilite de 1 a 10 construite a partir de sources publiques, pour
remplacer les notations achetees sous licence.

POURQUOI CET INDICE EXISTE
--------------------------
La base utilisait les scores de Consumer Reports (76/100, 81/100...). Ces
notes sont une propriete commerciale vendue par abonnement : les reproduire
dans un produit distribue expose a un litige, et surtout rend le produit
dependant de quelqu'un d'autre.

Ici, chaque note est CALCULEE a partir des rappels de securite deposes aupres
de la NHTSA — une donnee gouvernementale publique et libre de reutilisation.
Le resultat t'appartient : personne ne peut te le retirer, et la methode est
verifiable ligne par ligne.

CE QUE L'INDICE MESURE VRAIMENT
-------------------------------
Il ne mesure PAS la meme chose qu'une note Consumer Reports.

    Consumer Reports interroge des proprietaires sur les ennuis vecus :
    bruits, electronique capricieuse, finition. C'est de la satisfaction.

    Cet indice mesure les DEFAUTS DE CONCEPTION reconnus par le
    constructeur, assez graves pour declencher un rappel officiel.

Un vehicule peut donc etre agacant au quotidien sans avoir un seul rappel, ou
l'inverse. Pour ce que fait CarFlipper — estimer un risque d'immobilisation et
de facture imprevue — les rappels sont l'indicateur le plus pertinent : un
rappel moteur immobilise le vehicule, un tableau de bord mal ajuste non.

COMPOSITION
-----------
    1. Charge de rappel      combien de campagnes par annee-modele
    2. Gravite               ponderee par le systeme touche et par les
                             marqueurs d'urgence de la NHTSA elle-meme
    3. Couverture            un modele recent a moins d'historique : la note
                             est marquee comme provisoire plutot que flatteuse
"""

import json
from pathlib import Path

FICHIER_RAPPELS = Path(__file__).parent / "rappels.json"

# ---------------------------------------------------------------------------
# GRAVITE
# ---------------------------------------------------------------------------
# Un rappel n'est pas un rappel. Une pompe a carburant qui lache en roulant
# n'a rien a voir avec une etiquette de pression des pneus mal imprimee.
# Les trois premiers poids viennent des marqueurs poses par la NHTSA ; les
# suivants du systeme mecanique touche.

GRAVITE_NE_PAS_CONDUIRE = 5.0      # parkIt : cessez d'utiliser le vehicule
GRAVITE_RISQUE_INCENDIE = 4.0      # parkOutSide : ne pas garer a l'interieur
GRAVITE_CORRECTION_DISTANCE = 0.5  # overTheAirUpdate : corrige sans atelier

# Systemes dont la defaillance immobilise le vehicule ou cause un accident.
SYSTEMES_CRITIQUES = (
    "ENGINE", "POWER TRAIN", "TRANSMISSION", "STEERING", "SERVICE BRAKES",
    "FUEL SYSTEM", "SUSPENSION", "ELECTRICAL SYSTEM", "TRACTION",
)
GRAVITE_CRITIQUE = 3.0

# Systemes de securite passive : graves en cas d'accident, mais n'empechent
# pas de rouler et n'entrainent pas de panne.
SYSTEMES_SECURITE = ("AIR BAGS", "SEAT BELTS", "CHILD SEAT", "SEATS")
GRAVITE_SECURITE = 2.0

GRAVITE_AUTRE = 1.0                # carrosserie, eclairage, etiquetage

# Bareme de conversion vers la note 1-10. VOLONTAIREMENT ABSOLU, et non
# relatif a la base : si le bareme dependait des autres vehicules presents,
# ajouter une voiture changerait la note de toutes les autres, et une note
# publiee aujourd'hui ne voudrait plus rien dire demain.
CHARGE_EXCELLENTE = 1.0    # <= 1 point de gravite par annee -> note 10
CHARGE_MAUVAISE = 12.0     # >= 12 points par annee          -> note 1

# En dessous de ce nombre d'annees observees, la note est jugee provisoire.
COUVERTURE_MINIMALE = 4


def gravite(rappel):
    """Poids d'un rappel unique."""
    if rappel.get("ne_pas_conduire"):
        return GRAVITE_NE_PAS_CONDUIRE
    if rappel.get("ne_pas_garer_dedans"):
        return GRAVITE_RISQUE_INCENDIE
    if rappel.get("correction_a_distance"):
        return GRAVITE_CORRECTION_DISTANCE

    composant = (rappel.get("composant") or "").upper()
    if any(s in composant for s in SYSTEMES_CRITIQUES):
        return GRAVITE_CRITIQUE
    if any(s in composant for s in SYSTEMES_SECURITE):
        return GRAVITE_SECURITE
    return GRAVITE_AUTRE


def charger():
    """Lit rappels.json. Retourne un dictionnaire vide si absent."""
    if not FICHIER_RAPPELS.exists():
        return {}
    try:
        return json.loads(FICHIER_RAPPELS.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def analyser(donnees_vehicule):
    """
    Transforme l'historique brut d'un vehicule en note et en detail.

    Retourne un dictionnaire pret a afficher, ou None si l'historique est
    absent. Ne devine jamais : sans donnee, pas de note.
    """
    if not donnees_vehicule:
        return None
    par_annee = donnees_vehicule.get("par_annee", {})
    if not par_annee:
        return None

    total_gravite = 0.0
    compte = {"critique": 0, "securite": 0, "urgent": 0, "distance": 0, "autre": 0}
    pires = []

    for campagnes in par_annee.values():
        for r in campagnes:
            poids = gravite(r)
            total_gravite += poids
            if r.get("ne_pas_conduire") or r.get("ne_pas_garer_dedans"):
                compte["urgent"] += 1
                pires.append(r)
            elif r.get("correction_a_distance"):
                compte["distance"] += 1
            elif poids == GRAVITE_CRITIQUE:
                compte["critique"] += 1
                pires.append(r)
            elif poids == GRAVITE_SECURITE:
                compte["securite"] += 1
            else:
                compte["autre"] += 1

    annees = len(par_annee)
    charge = total_gravite / annees

    # Interpolation lineaire entre les deux bornes du bareme.
    if charge <= CHARGE_EXCELLENTE:
        note = 10.0
    elif charge >= CHARGE_MAUVAISE:
        note = 1.0
    else:
        position = (charge - CHARGE_EXCELLENTE) / (CHARGE_MAUVAISE - CHARGE_EXCELLENTE)
        note = 10.0 - 9.0 * position

    return {
        "note": round(note, 1),
        "note_entiere": max(1, min(10, round(note))),
        "charge_annuelle": round(charge, 2),
        "total_rappels": donnees_vehicule.get("total_rappels", 0),
        "annees_observees": annees,
        "provisoire": annees < COUVERTURE_MINIMALE,
        "repartition": compte,
        "rappels_notables": pires[:4],
        "source": donnees_vehicule.get("nhtsa", ""),
    }


def indice(nom_vehicule, cache=None):
    """Point d'entree : note de fiabilite d'un vehicule, ou None."""
    donnees = cache if cache is not None else charger()
    return analyser(donnees.get("vehicules", {}).get(nom_vehicule))


def tous(cache=None):
    """{nom: analyse} pour tous les vehicules ayant un historique."""
    donnees = cache if cache is not None else charger()
    resultat = {}
    for nom_vehicule, brut in donnees.get("vehicules", {}).items():
        analyse = analyser(brut)
        if analyse:
            resultat[nom_vehicule] = analyse
    return resultat


def horodatage(cache=None):
    donnees = cache if cache is not None else charger()
    return donnees.get("_collecte_le")
