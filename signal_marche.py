"""
Signal de marche - saisonnalite reelle
=======================================

Ce module remplace l'ancien connecteur qui simulait des donnees Turo.

POURQUOI PLUS AUCUNE DONNEE SIMULEE
-----------------------------------
Turo n'a pas d'API publique et interdit l'extraction automatisee. Un module
qui genere des chiffres aleatoires, meme marques "demo", finit toujours par
etre pris pour argent comptant. Il a donc ete supprime.

CE QUI LE REMPLACE : DE LA VRAIE DONNEE
---------------------------------------
Le rapport de recherche documente precisement la saisonnalite du marche
quebecois. Cette information est reelle, sourcee, et surtout DYNAMIQUE : elle
change selon le mois en cours. C'est donc un vrai signal, pas un placeholder.

    Ete (juin-septembre)
        Les decapotables et sportives affichent des taux d'occupation
        exceptionnels, avec des tarifs atteignant 400 $/jour. Le tourisme de
        plaisance (Vieux-Montreal, Laurentides, fleuve) tire la demande.

    Hiver (decembre-mars)
        La demande se concentre de maniere disproportionnee sur les VUS et
        les vehicules a traction integrale. Pneus d'hiver, sieges chauffants
        et demarreur a distance deviennent des criteres de selection.

DEUXIEME COUCHE : TES PROPRES RELEVES
-------------------------------------
Si tu remplis observations_turo.json avec des tarifs que tu as reellement
vus sur Turo, le signal se precise : il compare alors ton releve a la
fourchette de reference du rapport. Sans releve, on affiche uniquement le
signal saisonnier, sans jamais faire semblant d'en savoir plus.
"""

import json
from datetime import datetime
from pathlib import Path

import langues as lg
from donnees_voitures import tarif_moyen

FICHIER_OBSERVATIONS = Path(__file__).parent / "observations_turo.json"

# Les libelles et explications vivent dans langues.py : ce module ne garde que
# les icones, les couleurs et le calendrier, qui sont les memes dans toutes
# les langues.
NIVEAUX = {
    "pic":     {"icone": "▲▲", "couleur": "#16a34a"},
    "hausse":  {"icone": "▲",  "couleur": "#65a30d"},
    "stable":  {"icone": "—",  "couleur": "#94a3b8"},
    "baisse":  {"icone": "▼",  "couleur": "#ea580c"},
    "creux":   {"icone": "▼▼", "couleur": "#dc2626"},
}

# Calendrier de demande par profil de vehicule, mois par mois (1 = janvier).
# Construit directement a partir de la section saisonnalite du rapport.
CALENDRIER = {
    "ete": {
        6: "pic", 7: "pic", 8: "pic", 9: "hausse",
        5: "hausse", 10: "stable", 4: "baisse",
        11: "creux", 12: "creux", 1: "creux", 2: "creux", 3: "creux",
    },
    "hiver": {
        12: "pic", 1: "pic", 2: "pic", 3: "hausse",
        11: "hausse", 4: "stable", 5: "stable",
        6: "baisse", 7: "baisse", 8: "baisse", 9: "stable", 10: "stable",
    },
    "toute_annee": {m: "stable" for m in range(1, 13)},
}

def mois_courant():
    return datetime.now().month


def signal_saisonnier(v, mois=None):
    """Signal base uniquement sur la saison. Toujours disponible, toujours reel."""
    mois = mois or mois_courant()
    saison = v.get("saison", "toute_annee")
    niveau = CALENDRIER.get(saison, CALENDRIER["toute_annee"]).get(mois, "stable")

    info = dict(NIVEAUX[niveau])
    info.update({
        "niveau": niveau,
        "mois": mois,
        "saison": saison,
        "libelle": lg.niveau_saison(niveau),
        "raison": lg.raison_saison(saison, niveau),
        "observation": None,
    })
    return info


# =============================================================================
# COUCHE OPTIONNELLE : TES RELEVES MANUELS
# =============================================================================

def charger_observations():
    """
    Lit observations_turo.json s'il existe. Format attendu :

        {
          "derniere_maj": "2026-08-01",
          "observations": {
            "Toyota Sienna": {"tarif_median": 142, "nb_annonces": 18,
                              "date": "2026-08-01"}
          }
        }

    Retourne (observations, date_de_mise_a_jour). Dictionnaire vide si le
    fichier n'existe pas : aucune invention, aucun remplissage automatique.
    """
    if not FICHIER_OBSERVATIONS.exists():
        return {}, None
    try:
        contenu = json.loads(FICHIER_OBSERVATIONS.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}, None
    valides = {n: o for n, o in contenu.get("observations", {}).items()
               if isinstance(o, dict) and o.get("tarif_median")}
    return valides, contenu.get("derniere_maj")


def signal(v, observations=None, mois=None):
    """
    Signal complet : saisonnier, enrichi de ton releve quand il existe.

    Le niveau affiche reste celui de la saison. Le releve ajoute une
    comparaison chiffree dans l'explication, sans jamais ecraser
    l'information saisonniere qui, elle, est toujours fiable.
    """
    info = signal_saisonnier(v, mois)
    nom = f"{v['marque']} {v['modele']}"
    obs = (observations or {}).get(nom)

    lignes = [lg.signal_texte("en_mois", niveau=info["libelle"],
                              mois=lg.mois_nom(info["mois"])),
              "", info["raison"]]

    if obs:
        reference = tarif_moyen(v)
        tarif = obs["tarif_median"]
        ecart = (tarif - reference) / reference if reference else 0
        lignes += [
            "",
            lg.signal_texte("ton_releve", tarif=tarif),
            lg.signal_texte("reference", min=v["tarif_min"], max=v["tarif_max"]),
            lg.signal_texte("ecart", ecart=f"{ecart:+.0%}"),
        ]
        if obs.get("nb_annonces"):
            lignes.append(lg.signal_texte("annonces", n=obs["nb_annonces"]))
        if obs.get("date"):
            lignes.append(lg.signal_texte("releve_du", date=obs["date"]))
        info["observation"] = {"tarif": tarif, "ecart": ecart}
    else:
        lignes += ["", lg.signal_texte("aucun_releve")]

    info["explication"] = "\n".join(lignes)
    return info


def tarifs_observes(observations):
    """Tarifs releves, utilisables par le moteur de scoring."""
    return {n: o["tarif_median"] for n, o in (observations or {}).items()}


def creer_modele_observations(voitures):
    """
    Cree observations_turo.json avec la structure attendue et des champs VIDES.

    Volontairement vide : un fichier pre-rempli avec les tarifs du rapport
    donnerait l'illusion d'avoir des releves alors qu'il n'y en a aucun.
    N'ecrase jamais un fichier existant.
    """
    if FICHIER_OBSERVATIONS.exists():
        return False
    contenu = {
        "_mode_emploi": [
            "1. Va sur turo.com et cherche le modele dans ton secteur.",
            "2. Note le tarif median des annonces comparables.",
            "3. Inscris-le dans tarif_median ci-dessous, avec la date.",
            "4. Supprime les modeles que tu ne suis pas.",
            "Les entrees sans tarif_median sont ignorees par l'application.",
        ],
        "derniere_maj": datetime.now().strftime("%Y-%m-%d"),
        "observations": {
            f"{v['marque']} {v['modele']}": {
                "tarif_median": None,
                "nb_annonces": None,
                "date": None,
            }
            for v in voitures
        },
    }
    FICHIER_OBSERVATIONS.write_text(
        json.dumps(contenu, indent=2, ensure_ascii=False), encoding="utf-8")
    return True
