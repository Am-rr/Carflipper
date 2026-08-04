"""
Compteur de visites - prive
============================

Enregistre le nombre de visites de l'application dans un fichier
visites.json, que TOI SEUL consultes. Rien n'est affiche publiquement dans
le site.

CE QUE "UNE VISITE" VEUT DIRE ICI
---------------------------------
Streamlit re-execute tout le script a chaque interaction (un clic, un
curseur deplace). Compter a chaque execution compterait donc chaque clic
comme une nouvelle visite. Ce module ne doit etre appele qu'UNE FOIS par
session : c'est carflipper.py qui garde la trace via st.session_state et
n'appelle enregistrer_visite() que la toute premiere fois qu'un visiteur
charge la page. Un simple rafraichissement de la page (F5) demarre une
nouvelle session et compte donc comme une nouvelle visite - c'est le
comportement standard d'un compteur simple.

LIMITE HONNETE : L'HEBERGEMENT GRATUIT
---------------------------------------
Ce fichier fonctionne parfaitement en local et sur un hebergeur a disque
persistant (Render, Railway, un serveur a toi). Sur Streamlit Community
Cloud (le plan gratuit), le disque de l'application est efface a chaque
redemarrage - ce qui arrive automatiquement apres une periode d'inactivite,
ou a chaque mise a jour du code. Le compteur repartira alors de zero sans
avertissement. Si tu veux un compte fiable sur l'hebergement gratuit, il
faudra un stockage externe (une base de donnees gratuite, un Google Sheet) -
dis-le si tu veux qu'on y passe plus tard.

CE QUI EST ENREGISTRE EN PLUS : PROVENANCE ET APPAREIL
--------------------------------------------------------
Deux informations supplementaires, choisies pour rester utiles sans devenir
une donnee personnelle identifiable :

    provenance   le DOMAINE d'origine (google.com, reddit.com, "direct" si
                 tape a la main) - jamais l'URL complete, qui pourrait
                 contenir une recherche ou un lien prive.
    appareil     une categorie large (Mobile / Tablette / Ordinateur) -
                 jamais la chaine User-Agent complete, qui identifie assez
                 precisement un appareil pour etre consideree sensible.

Ce qui n'est PAS enregistre, et ne le sera pas sans une decision explicite de
ta part : l'adresse IP et donc la localisation geographique. C'est une
donnee personnelle au sens de la Loi 25 quebecoise ; l'ajouter changerait ce
que l'app doit legalement declarer a ses visiteurs.
"""

import json
from datetime import datetime
from pathlib import Path

FICHIER = Path(__file__).parent / "visites.json"


def _charger():
    if not FICHIER.exists():
        return {"total": 0, "par_jour": {}, "par_provenance": {}, "par_appareil": {}}
    try:
        donnees = json.loads(FICHIER.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {"total": 0, "par_jour": {}, "par_provenance": {}, "par_appareil": {}}
    donnees.setdefault("par_provenance", {})
    donnees.setdefault("par_appareil", {})
    return donnees


def _sauvegarder(donnees):
    FICHIER.write_text(json.dumps(donnees, indent=2, ensure_ascii=False),
                       encoding="utf-8")


def _incrementer(compteurs, cle):
    compteurs[cle] = compteurs.get(cle, 0) + 1


def enregistrer_visite(provenance=None, appareil=None):
    """
    Incremente le compteur total, celui du jour, et si fournis, ceux de
    provenance et d'appareil. A appeler UNE SEULE FOIS par session (voir
    avertissement en tete de fichier).
    """
    donnees = _charger()
    donnees["total"] = donnees.get("total", 0) + 1
    jour = datetime.now().strftime("%Y-%m-%d")
    donnees.setdefault("par_jour", {})
    _incrementer(donnees["par_jour"], jour)
    if provenance:
        _incrementer(donnees["par_provenance"], provenance)
    if appareil:
        _incrementer(donnees["par_appareil"], appareil)
    _sauvegarder(donnees)
    return donnees


def lire_stats():
    """Lecture seule, sans incrementer. Utile pour un affichage ou un test."""
    return _charger()
