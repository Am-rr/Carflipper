"""
Collecte des rappels de securite - source publique NHTSA
========================================================

Telecharge l'historique des rappels de chaque vehicule de la base, annee par
annee, et l'enregistre dans rappels.json.

POURQUOI CETTE SOURCE
---------------------
L'API de la National Highway Traffic Safety Administration est une donnee
GOUVERNEMENTALE PUBLIQUE des Etats-Unis : gratuite, sans cle d'acces, sans
licence commerciale et sans restriction de reutilisation. Les constructeurs
deposent les memes campagnes de rappel des deux cotes de la frontiere, ce qui
en fait un miroir fiable des rappels canadiens.

Contrairement a une notation propriétaire achetee sous licence, ce que tu
construis a partir d'ici t'appartient.

CE QUE L'API FOURNIT D'EXPLOITABLE
----------------------------------
Chaque rappel porte trois marqueurs de gravite poses par la NHTSA elle-meme :

    parkIt            le vehicule ne doit plus etre conduit du tout
    parkOutSide       il ne doit pas etre gare a l'interieur (risque d'incendie)
    overTheAirUpdate  le defaut se corrige par mise a jour a distance

Plus le champ Component, qui nomme le systeme touche. Un rappel moteur et un
rappel d'autocollant ne pesent pas la meme chose : c'est cette distinction qui
permet de construire un indice utile plutot qu'un simple comptage.

LE PIEGE DE LA CONTAMINATION CROISEE
-------------------------------------
La NHTSA eclate un meme nom commercial en plusieurs entrees selon la
motorisation : "RAV4" et "RAV4 HYBRID" sont deux entrees distinctes. Notre
base, elle, ne garde qu'UNE motorisation par vehicule (le RAV4 de la base est
specifiquement l'hybride). Un simple prefixe ("RAV4") aspire donc AUSSI les
rappels du RAV4 essence, qui ne concernent pas le vehicule qu'on note.

C'est plus grave qu'une imprecision : ca peut inverser un verdict. Un premier
essai avait ainsi mélangé les rappels du Ford Mustang (essence) avec ceux de
la Mustang Mach-E (un VUS 100 % electrique, vehicule totalement different),
et ceux du Kia Sorento PHEV avec le Sorento essence de base.

Chaque entree de CORRESPONDANCE porte donc, en plus du prefixe, une liste de
mots-cles REQUIS (au moins un doit apparaitre dans le nom du modele NHTSA,
si la liste n'est pas vide) et une liste de mots-cles EXCLUS (aucun ne doit
apparaitre). C'est ce qui separe le RAV4 hybride du RAV4 essence, ou le
Mustang du Mustang Mach-E.

LE PIEGE DU CODE HTTP 400
--------------------------
Verifie experimentalement : l'endpoint /recalls/recallsByVehicle renvoie un
statut 200 des que Count >= 1, et un statut 400 (avec un corps JSON qui dit
pourtant "Results returned successfully", Count:0) des que Count == 0 — que
la chaine de modele interrogee soit valide sans rappel, ou qu'elle soit
simplement inconnue du systeme. Un 400 signifie donc bien "zero resultat",
et _appel() a raison de le traiter comme tel : ce n'est PAS un signe de
sous-comptage.

MAIS deux constructeurs deposent leurs rappels sous une designation de
VERSION precise plutot que sous le nom de gamme commercial que renvoie
l'endpoint /products/vehicle/models :

    BMW Serie 3   la NHTSA ne connait pas "3 SERIES" comme modele filable ;
                  les rappels sont deposes sous 320I, 328I, 330I, 330E, 335I,
                  340I, M340I. Interroger "3 SERIES" renvoie donc *toujours*
                  Count:0, pas parce qu'il n'existe aucun rappel, mais parce
                  que cette chaine n'est jamais celle utilisee dans un
                  depot reel.

    Lexus NX      meme chose, en plus subtil : la version SANS espace
                  (NX300H) est filable, la version AVEC espace (NX 300H,
                  telle que renvoyee par /products/vehicle/models) ne l'est
                  jamais.

Pour ces deux vehicules, CORRESPONDANCE_EXPLICITE liste les designations
exactes verifiees manuellement, plutot que de deriver les candidats depuis
/products/vehicle/models.

UTILISATION
-----------
    python collecte_rappels.py            collecte les vehicules manquants
    python collecte_rappels.py --tout      recollecte tout depuis zero

Le fichier produit est relu par fiabilite.py. Relancer la commande met les
donnees a jour.
"""

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

from donnees_voitures import VOITURES, nom

FICHIER = Path(__file__).parent / "rappels.json"
ANNEE_MAX = 2026
ANNEE_MIN = 2016
PAUSE = 0.12          # seconde entre deux requetes, par politesse
API = "https://api.nhtsa.gov"

# Correspondance entre nos vehicules et les modeles NHTSA.
#
# Format : etiquette -> (marque, prefixe, requis, exclus)
#   prefixe  le modele NHTSA doit COMMENCER par cette chaine
#   requis   si non vide, le modele doit contenir AU MOINS UN de ces mots
#            (sert a isoler une motorisation precise, ex. l'hybride du RAV4)
#   exclus   le modele ne doit contenir AUCUN de ces mots
#            (sert a ecarter un vehicule different vendu sous un nom proche,
#            ex. la Mustang Mach-E, ou une motorisation non couverte par la
#            base, ex. le CR-V hybride quand seule la version essence y figure)
#
# Chaque exclusion ou restriction ci-dessous est motivee par le champ
# `carburant` reellement declare dans donnees_voitures.py pour ce vehicule.
CORRESPONDANCE = {
    "Toyota RAV4":
        ("toyota", "RAV4", ["HYBRID", "PRIME", "PHEV"], []),
    "Honda CR-V":
        ("honda", "CR-V", [], ["HYBRID"]),
    "Honda Civic":
        ("honda", "CIVIC", [], ["HYBRID"]),
    "Toyota Corolla":
        ("toyota", "COROLLA", ["HYBRID"], ["CROSS"]),
    "Tesla Model 3":
        ("tesla", "MODEL 3", [], []),
    "Toyota Highlander":
        ("toyota", "HIGHLANDER", ["HYBRID"], []),
    "Subaru Crosstrek":
        ("subaru", "CROSSTREK", [], ["HYBRID"]),
    "Hyundai Elantra":
        ("hyundai", "ELANTRA", [], ["HEV", "HYBRID"]),
    "Dodge Ram 1500":
        ("ram", "1500", [], []),
    "Ford F-150":
        ("ford", "F-150", [], ["LIGHTNING"]),
    "Toyota Tundra":
        ("toyota", "TUNDRA", [], []),
    "Nissan Sentra":
        ("nissan", "SENTRA", [], []),
    "Jeep Wrangler (4xe)":
        ("jeep", "WRANGLER", [], ["DIESEL"]),
    "Toyota Sienna":
        ("toyota", "SIENNA", ["HYBRID"], []),
    "Subaru Impreza":
        ("subaru", "IMPREZA", [], []),
    "Chevrolet Trax":
        ("chevrolet", "TRAX", [], []),
    "Lexus NX":
        # Hybride/PHEV uniquement : les trims Lexus hybrides/PHEV portent un
        # suffixe H (300H, 350H, 450H+). Isole via ces suffixes plutot qu'un
        # mot entier, faute de convention NHTSA homogene pour "PHEV" ici.
        ("lexus", "NX", ["300H", "350H", "400H", "450H"], []),
    "Toyota Grand Highlander":
        ("toyota", "GRAND HIGHLANDER", [], []),
    "Porsche Macan":
        ("porsche", "MACAN", [], []),
    "Hyundai Kona (EV)":
        ("hyundai", "KONA", ["ELECTRIC", "EV"], []),
    "Chevrolet Equinox EV":
        ("chevrolet", "EQUINOX", ["EV"], []),
    "Volvo V60":
        # Exclut la variante surelevee "Cross Country", vendue comme un
        # modele a part chez Volvo, distinct du V60 de la base.
        ("volvo", "V60", [], ["CC", "CROSS COUNTRY"]),
    "Honda Accord":
        ("honda", "ACCORD", [], []),
    "Lexus RX":
        ("lexus", "RX", [], []),
    "Toyota Prius":
        # Exclut Prius C et Prius V : des nameplates distincts (citadine et
        # familiale), pas des variantes du Prius berline de la base.
        ("toyota", "PRIUS", [], ["PRIUS C", "PRIUS V"]),
    "Chevrolet Corvette":
        ("chevrolet", "CORVETTE", [], []),
    "Kia Sorento PHEV":
        ("kia", "SORENTO", ["PHEV", "PLUG-IN"], []),
    "Ford Mustang":
        # Exclut la Mustang Mach-E : un VUS 100 % electrique vendu sous le
        # nom Mustang par pur marketing, mecaniquement sans rapport.
        ("ford", "MUSTANG", [], ["MACH-E"]),
    "Acura TLX":
        ("acura", "TLX", [], []),
    "Mazda Mazda 3":
        ("mazda", "MAZDA3", [], []),
}

# Vehicules ou la NHTSA ne depose PAS sous le nom de gamme commercial (voir
# "LE PIEGE DU CODE HTTP 400" plus haut). Liste de designations exactes,
# verifiees une par une par appel direct a l'API avant d'etre retenues ici.
# Exclusions documentees :
#   BMW    328D (diesel, non declare dans notre base) et M3 (halo hautes
#          performances, hors de la fourchette de prix 20-60 k$ declaree)
#   Lexus  NX200T/NX300/NX350 (versions essence seule, notre base ne couvre
#          que "Hybride/PHEV" pour ce vehicule)
CORRESPONDANCE_EXPLICITE = {
    "BMW Serie 3": ("bmw", ["320I", "328I", "330I", "330E", "335I", "340I", "M340I"]),
    "Lexus NX": ("lexus", ["NX300H", "NX350H", "NX450H+"]),
}


def _appel(chemin, tentatives=3, **parametres):
    """
    Appelle l'API, tolerante aux pannes transitoires.

    LEÇON DE LA PREMIERE COLLECTE : un seul 500 (erreur cote serveur NHTSA,
    pas cote nous) a fait planter tout le script apres seulement 4 vehicules
    sur 31 traites, sans qu'aucun resultat n'ait ete sauvegarde entre-temps.
    Deux corrections : on reessaie les erreurs serveur (500-599) avec un
    delai croissant, et l'appelant sauvegarde desormais apres CHAQUE
    vehicule plutot qu'a la toute fin.
    """
    url = f"{API}{chemin}?" + urllib.parse.urlencode(parametres)
    for essai in range(tentatives):
        try:
            with urllib.request.urlopen(url, timeout=25) as reponse:
                return json.load(reponse)
        except urllib.error.HTTPError as erreur:
            # 400 signifie ici "aucun resultat", pas "requete invalide" : la
            # NHTSA repond ainsi des qu'un modele/annee n'existe pas.
            if erreur.code == 400:
                return {"results": []}
            if erreur.code >= 500 and essai < tentatives - 1:
                time.sleep(1.5 * (essai + 1))
                continue
            print(f"    (erreur {erreur.code} sur {chemin}, ignoree)")
            return {"results": []}
        except (urllib.error.URLError, TimeoutError):
            if essai < tentatives - 1:
                time.sleep(1.5 * (essai + 1))
                continue
            return {"results": []}
    return {"results": []}


def modeles_disponibles(marque, annee):
    """Noms de modeles reellement reconnus par la NHTSA pour cette annee."""
    donnees = _appel("/products/vehicle/models", modelYear=annee,
                     make=marque, issueType="r")
    return sorted({r["model"].upper() for r in donnees.get("results", [])})


def correspond(modele, prefixe, requis, exclus):
    """
    Un modele NHTSA appartient-il a ce vehicule ?

    Trois conditions cumulatives : le prefixe general du nom, au moins un mot
    requis s'il y en a (isole une motorisation), aucun mot exclu (ecarte un
    vehicule different ou une motorisation non couverte par la base).
    """
    if not modele.startswith(prefixe):
        return False
    if requis and not any(mot in modele for mot in requis):
        return False
    if any(mot in modele for mot in exclus):
        return False
    return True


def rappels(marque, modele, annee):
    donnees = _appel("/recalls/recallsByVehicle", make=marque,
                     model=modele, modelYear=annee)
    return [] if donnees is None else donnees.get("results", [])


def _neuf():
    return {
        "_source": "National Highway Traffic Safety Administration (api.nhtsa.gov) — "
                   "donnee publique du gouvernement des Etats-Unis, libre de "
                   "reutilisation.",
        "_collecte_le": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "_annees": [ANNEE_MIN, ANNEE_MAX],
        "vehicules": {},
    }


def _etat_initial(reprendre):
    """
    Reprend un fichier existant si demande, plutot que de repartir de zero.
    Permet de relancer la commande apres une interruption sans perdre les
    vehicules deja collectes.
    """
    if reprendre and FICHIER.exists():
        try:
            return json.loads(FICHIER.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return _neuf()


def _sauvegarder(resultat):
    resultat["_collecte_le"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    FICHIER.write_text(json.dumps(resultat, indent=1, ensure_ascii=False),
                       encoding="utf-8")


def _cibles_pour_annee(etiquette, marque, annee):
    """
    Liste des designations de modele a interroger pour ce vehicule et cette
    annee : soit la liste explicite verifiee manuellement (BMW, Lexus NX),
    soit une decouverte automatique via /products/vehicle/models filtree par
    prefixe/requis/exclus (tous les autres vehicules).
    """
    if etiquette in CORRESPONDANCE_EXPLICITE:
        _, designations = CORRESPONDANCE_EXPLICITE[etiquette]
        return designations
    _, prefixe, requis, exclus = CORRESPONDANCE[etiquette]
    return [m for m in modeles_disponibles(marque, annee)
            if correspond(m, prefixe, requis, exclus)]


def collecter(reprendre=True):
    resultat = _etat_initial(reprendre)
    deja_faits = set(resultat["vehicules"])

    for v in VOITURES:
        etiquette = nom(v)
        if etiquette in deja_faits:
            print(f"  {etiquette:<26} deja collecte, ignore (relance --tout pour refaire)")
            continue
        if etiquette in CORRESPONDANCE_EXPLICITE:
            marque, _ = CORRESPONDANCE_EXPLICITE[etiquette]
            reference = "liste explicite verifiee"
        elif etiquette in CORRESPONDANCE:
            marque = CORRESPONDANCE[etiquette][0]
            reference = "/".join(CORRESPONDANCE[etiquette][:2])
        else:
            print(f"  {etiquette:<26} PAS DE CORRESPONDANCE, ignore")
            continue

        par_annee, vus = {}, set()
        for annee in range(ANNEE_MIN, ANNEE_MAX + 1):
            cibles = _cibles_pour_annee(etiquette, marque, annee)
            time.sleep(PAUSE)

            campagnes = []
            for cible in cibles:
                for r in rappels(marque, cible, annee):
                    numero = r.get("NHTSACampaignNumber")
                    # Une meme campagne couvre souvent plusieurs versions :
                    # sans deduplication, un modele decline en plusieurs
                    # trims compterait deux fois le meme defaut.
                    if numero and (annee, numero) not in vus:
                        vus.add((annee, numero))
                        campagnes.append({
                            "campagne": numero,
                            "composant": r.get("Component", ""),
                            "ne_pas_conduire": bool(r.get("parkIt")),
                            "ne_pas_garer_dedans": bool(r.get("parkOutSide")),
                            "correction_a_distance": bool(r.get("overTheAirUpdate")),
                        })
                time.sleep(PAUSE)
            if cibles:
                par_annee[str(annee)] = campagnes

        total = sum(len(c) for c in par_annee.values())
        resultat["vehicules"][etiquette] = {
            "nhtsa": reference,
            "annees_couvertes": sorted(par_annee),
            "total_rappels": total,
            "par_annee": par_annee,
        }
        couverture = len(par_annee)
        print(f"  {etiquette:<26} {total:>3} rappels sur {couverture:>2} annees")

        # Sauvegarde apres CHAQUE vehicule : une panne au vehicule 30 ne doit
        # jamais faire perdre le travail des 29 precedents.
        _sauvegarder(resultat)

    print(f"\nEcrit : {FICHIER}")
    return resultat


if __name__ == "__main__":
    import sys
    reprendre = "--tout" not in sys.argv
    print(f"Collecte NHTSA {ANNEE_MIN}-{ANNEE_MAX} pour {len(VOITURES)} vehicules"
          + ("" if reprendre else " (recollecte complete demandee)") + "\n")
    collecter(reprendre=reprendre)
