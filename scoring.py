"""
Moteur de calcul - scores, projections financieres et fiscalite
================================================================

Ce fichier contient TOUTE la logique de calcul, et rien d'autre : aucun
affichage, aucune donnee brute. Modifier une ponderation ici met a jour
l'interface automatiquement.

TROIS METIERS, TROIS LOGIQUES
-----------------------------
    "individuel" -> je garde le vehicule 5-10 ans et je le conduis
    "turo"       -> je le loue et j'encaisse un revenu recurrent
    "flip"       -> je l'achete sous-evalue et je le revends vite

Un meme vehicule peut etre excellent dans un metier et catastrophique dans
un autre. La BMW Serie 3 en est l'exemple parfait : desastreuse a garder,
mediocre a louer, mais interessante a flipper justement PARCE QUE tout le
monde la brade.

AVERTISSEMENT SUR LES FORMULES FINANCIERES
------------------------------------------
Les fonctions d'assurance, de depreciation et de remise en etat sont des
MODELES HEURISTIQUES : des formules construites a partir des donnees dont on
dispose, pas des chiffres releves sur de vraies factures. Elles sont ecrites
de facon transparente et affichees dans l'onglet Methodologie.
Les regles FISCALES, elles, sont des donnees reelles sourcees (ARC, Revenu
Quebec, SAAQ, Turo) - voir la section 6.
"""

import fiabilite as fia
from donnees_voitures import prix_moyen, tarif_moyen

# Charge une seule fois : le fichier des rappels ne change pas pendant
# l'execution de l'application, pas besoin de le relire a chaque calcul.
_CACHE_RAPPELS = fia.charger()

# =============================================================================
# PARTIE 1 : PONDERATIONS
# =============================================================================
# Chaque dictionnaire totalise 1.00.

POIDS_INDIVIDUEL = {
    "fiabilite": 0.30,
    "retention_valeur": 0.25,
    "cout_entretien": 0.25,
    "risque_vol": 0.20,
}

POIDS_TURO = {
    "revenu": 0.30,
    "risque_vol": 0.25,
    "cout_entretien": 0.20,
    "fiabilite": 0.15,
    "retention_valeur": 0.10,
}

POIDS_FLIP = {
    "marge": 0.30,
    "liquidite": 0.25,
    "cout_remise_en_etat": 0.20,
    "capital_requis": 0.15,
    "risque_detention": 0.10,
}

MODES = {
    "individuel": {"libelle": "Achat individuel", "poids": POIDS_INDIVIDUEL},
    "turo": {"libelle": "Location Turo", "poids": POIDS_TURO},
    "flip": {"libelle": "Flip (achat-revente)", "poids": POIDS_FLIP},
}

# Les libelles affiches et les justifications de ponderation vivent dans
# langues.py. Ce fichier ne contient donc plus que des nombres et de la
# logique, conformement a ce qu'annonce son en-tete.


# =============================================================================
# PARTIE 2 : NORMALISATION
# =============================================================================

def normaliser(valeur, mini, maxi, inverser=False):
    """
    Ramene n'importe quelle valeur sur une echelle 0-100.

    Le parametre `inverser` sert aux criteres ou un chiffre BAS est une BONNE
    nouvelle : un entretien de 400 $ doit donner 100, pas 0.
    """
    if maxi == mini:
        return 50.0
    score = (valeur - mini) / (maxi - mini) * 100
    return 100.0 - score if inverser else score


def _bornes(voitures, fonction):
    valeurs = [fonction(v) for v in voitures]
    return min(valeurs), max(valeurs)


def normaliser_robuste(valeur, valeurs, inverser=False, percentile=0.10):
    """
    Normalisation resistante aux valeurs extremes.

    PROBLEME RESOLU : la Corvette se loue 325 $/jour alors que la mediane du
    marche tourne autour de 80 $. Avec une normalisation min-max classique,
    cette seule valeur ecrase toutes les autres : la Sienna a 125 $/jour, qui
    est pourtant un excellent tarif, tombait a un sous-score de 30 sur 100.

    SOLUTION : on coupe les 10 % extremes de chaque cote avant de normaliser,
    puis on borne le resultat entre 0 et 100. Les valeurs aberrantes obtiennent
    toujours le maximum, mais elles n'ecrasent plus le reste du peloton.
    """
    triees = sorted(valeurs)
    if len(triees) < 3:
        return normaliser(valeur, min(triees), max(triees), inverser)
    index_bas = int(len(triees) * percentile)
    index_haut = int(len(triees) * (1 - percentile)) - 1
    mini, maxi = triees[index_bas], triees[max(index_haut, index_bas + 1)]
    brut = normaliser(valeur, mini, maxi, inverser)
    return max(0.0, min(100.0, brut))


# Part de l'annee ou le vehicule trouve reellement des locataires.
# ESTIMATION posee a partir de l'analyse de saisonnalite du rapport : les
# decapotables et sportives ne se louent quasiment pas de novembre a avril,
# tandis que les AWD restent demandes toute l'annee avec un pic hivernal.
#
# REVISION V2 : la saison estivale rentable au Quebec court de la mi-mai a la
# mi-octobre, soit environ 150 jours = 41 % de l'annee. La valeur precedente
# de 55 % supposait pres de sept mois exploitables, ce qui surestimait
# nettement le potentiel des decapotables et des sportives.
FACTEUR_SAISON = {
    "toute_annee": 1.00,
    "hiver": 0.92,   # pic en hiver, demande correcte le reste de l'annee
    "ete": 0.42,     # ~150 jours exploitables (mi-mai a mi-octobre)
}


def facteur_saison(v):
    return FACTEUR_SAISON.get(v.get("saison", "toute_annee"), 1.0)


def revenu_annuel_pondere(v, tarif=None, jours_par_mois=12):
    """
    Revenu brut annuel corrige de la saisonnalite. C'est ce chiffre, et non le
    tarif journalier brut, qui reflete le potentiel reel d'un vehicule :
    une Corvette a 325 $/jour sur 5 mois rapporte moins qu'une Sienna a
    125 $/jour toute l'annee.
    """
    prix_jour = tarif if tarif is not None else tarif_moyen(v)
    return prix_jour * jours_par_mois * 12 * facteur_saison(v)


# =============================================================================
# PARTIE 3 : INDICATEURS DERIVES (specifiques au flip)
# =============================================================================

def dispersion_marche(v):
    """
    Largeur de la fourchette de prix, en pourcentage du prix median.

    CE QUE CE N'EST PAS : une marge de profit. La fourchette 20-60 k$ d'une
    Serie 3 decrit l'ecart entre une 2016 de base et une 2024 haut de gamme,
    PAS ce qu'on peut gagner en revendant la meme voiture. Confondre les deux
    donnerait des profits fantaisistes de 40 000 $ par operation.

    CE QUE C'EST : un indicateur d'OPPORTUNITE. Un marche disperse est un
    marche ou les acheteurs comparent mal, ou les annonces sont mal evaluees,
    et ou il existe donc des exemplaires sous-cotes a denicher. Un marche
    resserre comme celui du Trax (23-29 k$, 23 % de dispersion) offre peu de
    place pour acheter en dessous du prix courant.
    """
    moyen = prix_moyen(v)
    if not moyen:
        return 0.0
    return (v["prix_max"] - v["prix_min"]) / moyen * 100


# Rabais typique obtenu a l'achat par un acheteur qui negocie bien, cherche
# les vendeurs presses et paie comptant. ESTIMATION, ajustable dans l'app.
#
# Valeur portee a 25 % apres constat du modele : sous environ 18 % de rabais,
# la TVQ quebecoise (calculee sur la valeur estimative, donc sur de l'argent
# jamais depense) avale a elle seule toute la marge de negociation. Un flip
# a 15 % de rabais est perdant sur la quasi-totalite des modeles.
RABAIS_ACHAT_DEFAUT = 0.25
# Decote consentie a la revente pour vendre vite plutot qu'au prix fort.
DECOTE_REVENTE_RAPIDE = 0.03


def liquidite(v):
    """
    Vitesse presumee de revente, sur 1-10.

    Le rang dans le top 30 des vehicules de location est utilise comme proxy
    de popularite : un modele tres demande en location est aussi un modele
    tres demande a l'achat. C'est un proxy imparfait, assume comme tel.
    Les vehicules hors top 30 recoivent une note neutre de 5.
    """
    rang = v.get("rang_location")
    if rang is None:
        return 5.0
    return round(10 - (rang - 1) * (6 / 29), 1)   # rang 1 -> 10, rang 30 -> 4


def cout_remise_en_etat(v):
    """
    Budget de reconditionnement avant revente : pneus, freins, esthetique,
    petites reparations. Estime a 80 % du cout d'entretien annuel, majore
    pour les vehicules de luxe dont chaque piece coute plus cher.
    """
    base = v["cout_entretien"] * 0.8
    if "luxe" in v["carrosserie"].lower() or "sportive" in v["carrosserie"].lower():
        base *= 1.3
    return base


# =============================================================================
# PARTIE 4 : SOUS-SCORES ET SCORES
# =============================================================================
# On calcule chaque critere separement (le "sous-score"), puis on applique la
# ponderation. Garder les sous-scores accessibles permet a l'interface
# d'expliquer POURQUOI un vehicule obtient tel score.

def sous_scores_individuel(v, voitures):
    mini_e, maxi_e = _bornes(voitures, lambda c: c["cout_entretien"])
    return {
        "fiabilite": fiabilite_effective(v) * 10.0,
        "retention_valeur": v["retention_valeur"] * 10.0,
        "cout_entretien": normaliser(v["cout_entretien"], mini_e, maxi_e, inverser=True),
        "risque_vol": normaliser(v["risque_vol"], 1, 10, inverser=True),
    }


def sous_scores_turo(v, voitures, tarifs=None):
    """
    `tarifs` permet d'injecter les tarifs reellement observes sur le marche a
    la place des tarifs du rapport. C'est le point de branchement du signal
    marche : si on connait le vrai prix du jour, on l'utilise.
    """
    tarifs = tarifs or {}

    def tarif_de(voiture):
        return tarifs.get(cle_vehicule(voiture)) or tarif_moyen(voiture)

    # On compare des revenus annuels ponderes par la saison, pas des tarifs
    # journaliers bruts : une Corvette a 325 $/jour ne roule que 5 mois.
    revenus = [revenu_annuel_pondere(c, tarif_de(c)) for c in voitures]
    mini_e, maxi_e = _bornes(voitures, lambda c: c["cout_entretien"])

    return {
        "revenu": normaliser_robuste(revenu_annuel_pondere(v, tarif_de(v)), revenus),
        "risque_vol": normaliser(v["risque_vol"], 1, 10, inverser=True),
        "cout_entretien": normaliser(v["cout_entretien"], mini_e, maxi_e, inverser=True),
        "fiabilite": fiabilite_effective(v) * 10.0,
        "retention_valeur": v["retention_valeur"] * 10.0,
    }


def sous_scores_flip(v, voitures):
    dispersions = [dispersion_marche(c) for c in voitures]
    recons = [cout_remise_en_etat(c) for c in voitures]
    capitaux = [c["prix_min"] for c in voitures]

    # Le risque de detention combine le vol (on garde le vehicule sans
    # revenu pour amortir une perte) et la fiabilite (une panne pendant la
    # detention transforme le profit en perte).
    risque = (normaliser(v["risque_vol"], 1, 10, inverser=True) * 0.6
              + fiabilite_effective(v) * 10.0 * 0.4)

    return {
        "marge": normaliser_robuste(dispersion_marche(v), dispersions),
        "liquidite": liquidite(v) * 10.0,
        "cout_remise_en_etat": normaliser_robuste(cout_remise_en_etat(v), recons, inverser=True),
        "capital_requis": normaliser_robuste(v["prix_min"], capitaux, inverser=True),
        "risque_detention": risque,
    }


def cle_vehicule(v):
    """Identifiant stable d'un vehicule, utilise comme cle de dictionnaire."""
    return f"{v['marque']} {v['modele']}"


def fiabilite_effective(v):
    """
    Note de fiabilite utilisee dans les calculs, sur 1-10.

    REMPLACE la dependance directe au champ statique `v["fiabilite"]`, qui
    provenait pour partie de notations Consumer Reports sous licence
    commerciale. La priorite va desormais a l'indice public construit dans
    fiabilite.py a partir des rappels NHTSA (donnee gouvernementale libre de
    reutilisation) : cet indice est calcule ligne par ligne, verifiable, et
    n'appartient a personne d'autre.

    Si aucun historique de rappels n'est disponible pour ce vehicule (donnee
    absente ou correspondance non etablie), on retombe sur le champ statique
    de donnees_voitures.py — qui reste alors marque "estime" ou "converti"
    dans la fiche, jamais presente comme equivalent a une mesure reelle.
    """
    analyse = fia.indice(cle_vehicule(v), cache=_CACHE_RAPPELS)
    return analyse["note"] if analyse else v["fiabilite"]


def fiabilite_detail(v):
    """Detail complet (note, repartition des rappels, provisoire ou non)."""
    return fia.indice(cle_vehicule(v), cache=_CACHE_RAPPELS)


def contributions(sous_scores, poids):
    """Combien de points chaque critere apporte reellement au score final."""
    return {cle: sous_scores[cle] * poids[cle] for cle in poids}


def detail_score(v, voitures, mode, tarifs=None):
    """Retourne (sous_scores, contributions, poids) pour l'affichage detaille."""
    if mode == "individuel":
        ss, poids = sous_scores_individuel(v, voitures), POIDS_INDIVIDUEL
    elif mode == "turo":
        ss, poids = sous_scores_turo(v, voitures, tarifs), POIDS_TURO
    else:
        ss, poids = sous_scores_flip(v, voitures), POIDS_FLIP
    return ss, contributions(ss, poids), poids


def calculer_score(v, voitures, mode, tarifs=None):
    """Point d'entree unique : evite de repeter des `if mode ==` dans l'app."""
    _, contribs, _ = detail_score(v, voitures, mode, tarifs)
    return round(sum(contribs.values()))


def classement(voitures, mode, tarifs=None):
    """Liste (vehicule, score) triee du meilleur au pire."""
    scores = [(v, calculer_score(v, voitures, mode, tarifs)) for v in voitures]
    return sorted(scores, key=lambda paire: paire[1], reverse=True)


# =============================================================================
# PARTIE 5 : CLASSIFICATION
# =============================================================================

PALIERS = [
    (80, "Excellent", "#16a34a"),
    (65, "Bon", "#65a30d"),
    (50, "Moyen", "#ca8a04"),
    (35, "Mauvais", "#ea580c"),
    (0, "Terrible", "#dc2626"),
]


def tier(score):
    """Retourne (libelle, couleur_hex)."""
    for seuil, libelle, couleur in PALIERS:
        if score >= seuil:
            return libelle, couleur
    return "Terrible", "#dc2626"


# =============================================================================
# PARTIE 6 : DONNEES FISCALES ET REGLEMENTAIRES (2026)
# =============================================================================
# Contrairement aux formules heuristiques, cette section contient de vraies
# donnees sourcees. Elles changent chaque annee : a revalider en janvier.

TPS = 0.05          # Taxe federale
TVQ = 0.09975       # Taxe du Quebec

# Plans de protection Turo au Canada. Le pourcentage est ce que l'HOTE GARDE.
PLANS_TURO = {
    "Plan 75": {
        "part_hote": 0.75,
        "franchise_reservation": 250,
        "franchise_livraison": 2000,
        "vehicule_remplacement": 500,
        "description": "Franchise reduite a 250 $ pendant la reservation, plus 500 $ de vehicule de remplacement. Le choix defensif.",
    },
    "Plan 85": {
        "part_hote": 0.85,
        "franchise_reservation": 2000,
        "franchise_livraison": 2000,
        "vehicule_remplacement": 0,
        "description": "10 points de revenu de plus, mais franchise de 2 000 $ sur tout dommage et aucun vehicule de remplacement.",
    },
}

RESPONSABILITE_CIVILE_TURO = 2_000_000   # $ de couverture tiers (Economical Insurance)
PLAFOND_VALEUR_TURO = 150_000            # $ valeur de remplacement maximale couverte
SEUIL_INSCRIPTION_TPS_TVQ = 30_000       # $ de revenus bruts annuels

# Deduction pour amortissement (DPA), plafonds 2026
DPA = {
    "categorie_10": {
        "libelle": "Categorie 10 - thermiques et hybrides conventionnels",
        "taux": 0.30,
        "plafond_cout": 39_000,
        "bonus_premiere_annee": None,
    },
    "categorie_54": {
        "libelle": "Categorie 54 - vehicules zero emission (VE et PHEV >= 7 kWh)",
        "taux": 0.30,
        "plafond_cout": 61_000,
        "bonus_premiere_annee": 0.55,   # 55 % pour les acquisitions 2026-2027
    },
}
PLAFOND_INTERETS_MENSUEL = 350   # $ deductibles par mois sur un pret auto


def categorie_dpa(v):
    """Un VE ou un PHEV donne droit au plafond de 61 000 $ au lieu de 39 000 $."""
    carburant = v["carburant"].lower()
    if "electrique" in carburant or "phev" in carburant:
        return "categorie_54"
    return "categorie_10"


def deduction_amortissement(v, prix_achat, part_locative=1.0, premiere_annee=False):
    """
    Calcule la DPA deductible. Le cout admissible est plafonne, et la
    deduction est calculee au prorata du kilometrage locatif.
    """
    cat = DPA[categorie_dpa(v)]
    cout_admissible = min(prix_achat, cat["plafond_cout"])
    taux = cat["bonus_premiere_annee"] if (premiere_annee and cat["bonus_premiere_annee"]) else cat["taux"]
    return {
        "categorie": cat["libelle"],
        "plafond": cat["plafond_cout"],
        "cout_admissible": cout_admissible,
        "cout_non_amortissable": max(0, prix_achat - cat["plafond_cout"]),
        "taux_applique": taux,
        "deduction": cout_admissible * taux * part_locative,
    }


def taxes_achat_particulier(v, prix_paye, valeur_estimative=None):
    """
    Depuis le 1er janvier 2025, la SAAQ calcule la TVQ sur la VALEUR
    ESTIMATIVE du Guide Hebdo, pas sur le prix paye, sauf si le prix paye est
    superieur. La regle vise maintenant tous les vehicules de 14 ans ou moins
    (contre 9 ans avant).

    Consequence directe pour le flip : negocier un rabais NE REDUIT PAS la
    taxe. C'est un cout fixe qu'il faut integrer des l'achat.
    """
    valeur = valeur_estimative if valeur_estimative is not None else prix_moyen(v)
    base_taxable = max(prix_paye, valeur)
    return {
        "prix_paye": prix_paye,
        "valeur_estimative": valeur,
        "base_taxable": base_taxable,
        "tvq": base_taxable * TVQ,
        "surtaxe": max(0, (base_taxable - prix_paye)) * TVQ,  # taxe sur de l'argent jamais depense
    }


# =============================================================================
# PARTIE 6 BIS : ANALYSE PAR MILLESIME
# =============================================================================
# Jusqu'ici chaque vehicule n'avait qu'une fourchette de prix ("RAV4 :
# 18-55 k$") qui ecrasait dix millesimes en un seul chiffre. Cette section
# eclate la fourchette annee par annee.
#
# POURQUOI C'EST DETERMINANT
# --------------------------
# Le prix d'achat s'effondre avec l'age, mais le tarif de location, lui,
# baisse beaucoup plus lentement. Un locataire Turo cherche un vehicule
# propre et fiable ; il ne paie pas le double parce que la voiture a deux ans
# de moins. Cet ecart de vitesse cree un MILLESIME OPTIMAL : assez vieux pour
# que le capital soit faible, assez recent pour que l'entretien reste bas.

ANNEE_COURANTE = 2026
AGE_MAX = 10   # limite du rapport de recherche : vehicules depuis 2016

# Forme de la courbe de depreciation : taux de perte annuel selon l'age.
# Motif documente de l'industrie — chute brutale les trois premieres annees,
# puis aplatissement. Ces taux ne servent QUE a donner la FORME de la courbe :
# les valeurs absolues sont ensuite recalees sur prix_min et prix_max, qui
# eux viennent du rapport. C'est ce recalage qui evite d'inventer des prix.
FORME_DEPRECIATION = {0: 0.20, 1: 0.15, 2: 0.13, 3: 0.11, 4: 0.10,
                      5: 0.09, 6: 0.08, 7: 0.07, 8: 0.07, 9: 0.06, 10: 0.06}

# Majoration d'entretien avec l'age : usure des pieces, fin de garantie.
# ESTIMATION : +8 % par annee d'age. Un vehicule de 10 ans coute environ
# 1,8 fois plus cher a entretenir qu'un neuf.
MAJORATION_ENTRETIEN_PAR_AN = 0.08


def courbe_valeur(v):
    """
    Prix estime pour chaque millesime, de 2016 a 2026.

    Methode en deux temps :
      1. On applique la courbe de depreciation pour obtenir la FORME
         (chute rapide puis aplatissement), modulee par la note de retention
         de valeur du vehicule.
      2. On RECALE la courbe pour que le millesime le plus ancien vaille
         exactement prix_min et le plus recent prix_max — deux chiffres qui,
         eux, viennent du rapport de recherche.

    Le resultat n'invente donc aucun prix : il repartit une fourchette
    documentee selon une courbe dont la forme est connue.
    """
    # Un vehicule qui retient bien sa valeur se deprecie plus lentement.
    # Note 10 -> facteur 0,85 ; note 2 -> facteur 1,25.
    facteur = 1 + (6 - v["retention_valeur"]) * 0.05

    brut = {}
    valeur = 1.0
    for age in range(AGE_MAX + 1):
        brut[ANNEE_COURANTE - age] = valeur
        valeur *= (1 - min(FORME_DEPRECIATION[age] * facteur, 0.45))

    haut, bas = brut[ANNEE_COURANTE], brut[ANNEE_COURANTE - AGE_MAX]
    etendue = v["prix_max"] - v["prix_min"]
    return {annee: round(v["prix_min"] + (val - bas) / (haut - bas) * etendue)
            for annee, val in brut.items()}


def tarif_par_millesime(v, annee):
    """
    Tarif de location estime pour un millesime donne.

    On repartit la fourchette tarif_min-tarif_max du rapport lineairement sur
    les millesimes. C'est volontairement LINEAIRE, alors que le prix suit une
    courbe : c'est precisement cet ecart de forme qui fait apparaitre le
    millesime optimal. Un vehicule perd la moitie de sa valeur en cinq ans,
    mais pas la moitie de son tarif.
    """
    age = ANNEE_COURANTE - annee
    part = 1 - age / AGE_MAX
    return round(v["tarif_min"] + part * (v["tarif_max"] - v["tarif_min"]))


def entretien_par_millesime(v, annee):
    age = ANNEE_COURANTE - annee
    return v["cout_entretien"] * (1 + MAJORATION_ENTRETIEN_PAR_AN * age)


def analyse_millesimes(v, mode, params=None):
    """
    Retourne une ligne par millesime avec le resultat financier du mode
    choisi, plus un drapeau sur le millesime le plus rentable.

    C'est la fonction qui repond a la question : "acheter du neuf ou de
    l'usage, et de quelle annee ?"
    """
    params = params or {}
    prix_annee = courbe_valeur(v)
    lignes = []

    for annee in sorted(prix_annee, reverse=True):
        age = ANNEE_COURANTE - annee
        prix = prix_annee[annee]
        entretien = entretien_par_millesime(v, annee)
        vehicule_age = dict(v, cout_entretien=entretien)

        ligne = {"annee": annee, "age": age, "prix": prix,
                 "entretien": round(entretien)}

        if mode == "turo":
            tarif = tarif_par_millesime(v, annee)
            r = simulation_turo(
                vehicule_age, prix_achat=prix, tarif_jour=tarif,
                jours_par_mois=params.get("jours_par_mois", 12),
                plan=params.get("plan", "Plan 75"),
                km_par_location=params.get("km_par_location", 200))
            ligne.update({
                "tarif": tarif,
                "revenu_brut": round(r["revenu_brut"]),
                "benefice": round(r["benefice_net"]),
                "indicateur": r["rendement"],
                "libelle_indicateur": "Rendement sur capital (%)",
                "retour_annees": r["retour_annees"],
            })

        elif mode == "flip":
            r = simulation_flip(
                vehicule_age, valeur_marche=prix,
                rabais_achat=params.get("rabais_achat", RABAIS_ACHAT_DEFAUT),
                mois_detention=params.get("mois_detention", 2))
            ligne.update({
                "profit": round(r["profit"]),
                "rabais_seuil": r["rabais_seuil"],
                "indicateur": r["rendement_annualise"],
                "libelle_indicateur": "Rendement annualise (%)",
            })

        else:
            postes = cout_possession_annuel(
                vehicule_age, prix_achat=prix,
                km_par_an=params.get("km_par_an", 15000))
            ligne.update({
                "cout_annuel": round(postes["TOTAL"]),
                "depreciation": round(postes["Depreciation"]),
                # En achat individuel, le "meilleur" millesime est celui qui
                # coute le moins cher par annee de possession.
                "indicateur": -postes["TOTAL"],
                "libelle_indicateur": "Cout annuel de possession ($)",
            })

        lignes.append(ligne)

    meilleur = max(lignes, key=lambda l: l["indicateur"])
    for ligne in lignes:
        ligne["optimal"] = ligne["annee"] == meilleur["annee"]
    return lignes, meilleur


# =============================================================================
# PARTIE 7 : MODELES FINANCIERS (HEURISTIQUES)
# =============================================================================

PRIX_ESSENCE_L = 1.65          # $/litre
COUT_ELECTRIQUE_100KM = 2.50   # $/100 km (tarifs Hydro-Quebec)


def taux_depreciation(v):
    """
    Convertit la note de retention (1-10) en pourcentage de perte annuelle.
    Note 10 -> 6 %/an, note 2 -> 18 %/an.
    Calibree sur l'ecart Toyota/BMW documente (BMW : jusqu'a 60 % de perte).
    """
    return 0.06 + (10 - v["retention_valeur"]) * 0.015


# Prime plancher : responsabilite civile, frais administratifs et couverture
# minimale obligatoire. Ce cout existe meme pour un vehicule sans valeur.
BASE_ASSURANCE = 500
# Les locataires conduisent plus durement que des proprietaires : freins,
# pneus et transmission s'usent plus vite a kilometrage egal.
FACTEUR_USURE_LOCATIVE = 1.20


def assurance_annuelle_estimee(v, usage_commercial=False):
    """
    Modele heuristique en quatre morceaux :
      1. 500 $ de prime plancher          -> responsabilite civile et frais fixes
      2. 0,8 % de la valeur du vehicule   -> plus il vaut cher, plus il coute
      3. 40 $ par point de risque de vol  -> le facteur cle au Quebec
      4. 15 % du cout d'entretien         -> proxy du cout des pieces

    REVISION V2 : ajout du plancher de 500 $ et abaissement du coefficient de
    valeur de 1,2 % a 0,8 %. La formule lineaire precedente n'avait pas
    d'ordonnee a l'origine : elle faisait tendre la prime vers zero pour un
    vehicule bon marche, ce qui est faux — une police coute un minimum
    incompressible quel que soit le vehicule assure. En contrepartie elle
    surtaxait les vehicules de valeur elevee.

    L'usage commercial majore de 60 % : une police personnelle ne couvre pas
    la location entre particuliers.
    """
    base = (BASE_ASSURANCE
            + 0.008 * prix_moyen(v)
            + 40 * v["risque_vol"]
            + 0.15 * v["cout_entretien"])
    return base * (1.6 if usage_commercial else 1.0)


def cout_energie_annuel(v, km_par_an):
    if v.get("conso_L_100km") is None:      # vehicule electrique
        return km_par_an / 100 * COUT_ELECTRIQUE_100KM
    return km_par_an / 100 * v["conso_L_100km"] * PRIX_ESSENCE_L


def cout_possession_annuel(v, prix_achat=None, km_par_an=15000):
    """
    Cout reel de possession pour un particulier, poste par poste.
    C'est le chiffre que le score seul ne donne pas : un score de 93 ne dit
    pas si le vehicule coute 3 000 $ ou 9 000 $ par annee.
    """
    prix = prix_achat if prix_achat is not None else prix_moyen(v)
    postes = {
        "Depreciation": prix * taux_depreciation(v),
        "Entretien": float(v["cout_entretien"]),
        "Assurance": assurance_annuelle_estimee(v),
        "Energie": cout_energie_annuel(v, km_par_an),
    }
    postes["TOTAL"] = sum(postes.values())
    return postes


def simulation_turo(v, prix_achat=None, jours_par_mois=12, tarif_jour=None,
                    plan="Plan 75", km_par_location=200):
    """
    Compte de resultat annuel d'un vehicule mis en location.

    Le carburant est generalement paye par le locataire : on ne compte que
    l'usure liee au kilometrage supplementaire, via un entretien majore.
    """
    prix = prix_achat if prix_achat is not None else prix_moyen(v)
    tarif = tarif_jour if tarif_jour is not None else tarif_moyen(v)
    infos_plan = PLANS_TURO[plan]
    commission = 1 - infos_plan["part_hote"]

    jours_annuels = jours_par_mois * 12
    revenu_brut = tarif * jours_annuels
    commission_turo = revenu_brut * commission

    km_annuels = jours_annuels * km_par_location
    # L'entretien locatif se majore de deux facons distinctes :
    #   - le kilometrage, compare a un usage personnel de 15 000 km/an ;
    #   - l'intensite d'usage, car un locataire conduit plus durement qu'un
    #     proprietaire. Un kilometre loue vaut plus qu'un kilometre personnel.
    entretien = (v["cout_entretien"]
                 * max(1.0, km_annuels / 15000)
                 * FACTEUR_USURE_LOCATIVE)
    assurance = assurance_annuelle_estimee(v, usage_commercial=True)
    depreciation = prix * taux_depreciation(v)
    # 8 $ par jour loue : produits, lavage, usure du materiel et surtout la
    # valeur du temps de remise en etat entre deux locations. Le temps humain
    # n'est pas gratuit, meme quand c'est le sien.
    nettoyage = jours_annuels * 8

    charges = {
        f"Commission Turo ({commission:.0%})": commission_turo,
        "Entretien majore": entretien,
        "Assurance commerciale": assurance,
        "Depreciation": depreciation,
        "Nettoyage / logistique": nettoyage,
    }
    total_charges = sum(charges.values())
    benefice_net = revenu_brut - total_charges

    # Le flux de tresorerie exclut la depreciation : ce n'est pas une sortie
    # d'argent, on en recupere une partie a la revente.
    flux = benefice_net + depreciation
    revenu_apres_commission = revenu_brut - commission_turo
    charges_fixes = total_charges - commission_turo
    marge_par_jour = tarif * infos_plan["part_hote"]

    return {
        "plan": plan,
        "infos_plan": infos_plan,
        "prix_achat": prix,
        "tarif_jour": tarif,
        "jours_annuels": jours_annuels,
        "km_annuels": km_annuels,
        "revenu_brut": revenu_brut,
        "revenu_apres_commission": revenu_apres_commission,
        "charges": charges,
        "total_charges": total_charges,
        "benefice_net": benefice_net,
        "flux_tresorerie": flux,
        "marge": (benefice_net / revenu_brut * 100) if revenu_brut else 0.0,
        "rendement": (benefice_net / prix * 100) if prix else 0.0,
        "retour_annees": (prix / flux) if flux > 0 else None,
        "seuil_jours": (charges_fixes / marge_par_jour) if marge_par_jour else None,
        "assujetti_tps_tvq": revenu_brut > SEUIL_INSCRIPTION_TPS_TVQ,
        "depasse_plafond_couverture": prix > PLAFOND_VALEUR_TURO,
    }


def simulation_flip(v, valeur_marche=None, rabais_achat=RABAIS_ACHAT_DEFAUT,
                    mois_detention=2, remise_en_etat=None, valeur_estimative=None):
    """
    Compte de resultat d'une operation d'achat-revente.

    PIEGE EVITE ICI : on ne calcule PAS le profit comme prix_max - prix_min.
    Cette fourchette compare des millesimes et des finitions differents, pas
    deux prix pour la MEME voiture. L'utiliser donnerait des profits absurdes
    (33 000 $ sur une Serie 3, soit 763 % de rendement annualise).

    Le vrai modele du flip : on part d'une VALEUR DE MARCHE pour un exemplaire
    donne, on achete en dessous grace a la negociation (rabais_achat), on
    remet en etat, puis on revend a la valeur de marche moins une petite
    decote pour vendre vite. Le profit vient de l'ecart de negociation, pas
    de l'ecart entre deux voitures differentes.

    Le piege fiscal quebecois est integre : la TVQ se calcule sur la valeur
    estimative du Guide Hebdo, donc un achat negocie sous le marche est taxe
    comme s'il avait ete paye au prix fort.
    """
    marche = valeur_marche if valeur_marche is not None else prix_moyen(v)
    achat = marche * (1 - rabais_achat)
    revente = marche * (1 - DECOTE_REVENTE_RAPIDE)
    recon = remise_en_etat if remise_en_etat is not None else cout_remise_en_etat(v)

    # La valeur estimative du Guide Hebdo suit la valeur de marche de
    # l'exemplaire vise, pas la mediane de tous les millesimes confondus.
    estimative = valeur_estimative if valeur_estimative is not None else marche
    taxes = taxes_achat_particulier(v, achat, estimative)
    # Pendant la detention : depreciation au prorata + immobilisation + assurance
    depreciation = achat * taux_depreciation(v) * (mois_detention / 12)
    assurance = assurance_annuelle_estimee(v) * (mois_detention / 12)

    couts = {
        "Prix d'achat": achat,
        "TVQ (base: valeur estimative SAAQ)": taxes["tvq"],
        "Remise en etat": recon,
        "Depreciation pendant detention": depreciation,
        "Assurance pendant detention": assurance,
    }
    cout_total = sum(couts.values())
    profit = revente - cout_total
    capital_immobilise = achat + taxes["tvq"] + recon

    # RABAIS MINIMUM POUR NE PAS PERDRE D'ARGENT.
    # C'est le chiffre le plus utile du mode flip : en dessous de ce rabais,
    # l'operation est structurellement perdante, peu importe le vehicule.
    # Le profit s'annule quand :
    #     rabais x valeur = decote_revente x valeur + taxes + recon + detention
    frais_fixes = taxes["tvq"] + recon + depreciation + assurance
    rabais_seuil = (DECOTE_REVENTE_RAPIDE + frais_fixes / marche) if marche else None

    rotations = 12 / mois_detention if mois_detention else 0
    return {
        "rabais_seuil": rabais_seuil,
        "frais_fixes": frais_fixes,
        "valeur_marche": marche,
        "rabais_achat": rabais_achat,
        "prix_achat": achat,
        "prix_revente": revente,
        "mois_detention": mois_detention,
        "couts": couts,
        "cout_total": cout_total,
        "profit": profit,
        "marge_pct": (profit / revente * 100) if revente else 0.0,
        "capital_immobilise": capital_immobilise,
        "rendement_operation": (profit / capital_immobilise * 100) if capital_immobilise else 0.0,
        "rotations_par_an": rotations,
        "profit_annualise": profit * rotations,
        "rendement_annualise": (profit * rotations / capital_immobilise * 100) if capital_immobilise else 0.0,
        "taxes": taxes,
        "prix_revente_minimum": cout_total,   # seuil sous lequel l'operation est perdante
    }
