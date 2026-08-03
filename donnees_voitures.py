"""
Base de donnees vehicules - Marche quebecois de la location (2026)
===================================================================

Source principale : rapport "Analyse Complete du Top 30 des Vehicules de
Location au Quebec" (Consumer Reports 2026, Canadian Black Book 2026,
Equite Association, Groupement des assureurs automobiles, tarifs Turo).

Ce fichier est SEPARE du reste du programme : tu peux ajouter des vehicules
ou corriger des chiffres sans jamais toucher a la logique de calcul ni a
l'interface.


TABLE DE CONVERSION QUALITATIF -> NUMERIQUE
-------------------------------------------
Le rapport donne beaucoup de mentions qualitatives. Pour qu'un algorithme
puisse comparer, il faut des nombres. Voici la conversion appliquee, la meme
partout, pour qu'elle soit verifiable et critiquable :

    FIABILITE (Consumer Reports)        RETENTION DE VALEUR (CBB)
    Excellente ........ 9               Exceptionnelle (1er) .... 10
    Tres Bonne ........ 8               Excellente (1er) ........ 10
    Bonne ............. 7               Excellente (2e) ......... 9
    Incertaine ........ 6  (+ drapeau)  Tres Bonne .............. 8
    Moyenne ........... 5               Bonne ................... 7
    Faible ............ 3               Moderee / Moyenne ....... 5
                                        Faible .................. 2
    Quand le rapport donne un score CR
    chiffre (ex. 76/100), on le convertit    RISQUE DE VOL (Equite / GAA)
    lineairement sur la plage reelle du      Extreme ...... 10
    marche (40-85) vers 4-10.                Eleve ........  8
    Le score d'origine est conserve dans     Modere .......  5
    le champ `fiabilite_source`.             Faible .......  2

ATTENTION : risque_vol est le SEUL critere INVERSE. 10 = tres vole = mauvais.


NIVEAUX DE CONFIANCE (champ `sources`)
--------------------------------------
    "recherche" -> chiffre documente dans le rapport
    "converti"  -> mention qualitative du rapport passee dans la table ci-dessus
    "estime"    -> valeur de marche plausible que J'AI posee, NON documentee

Les champs `prix_min`, `prix_max`, `conso_L_100km` et `cout_entretien` des
modeles ajoutes au top 30 sont majoritairement "estime" : le rapport ne les
chiffrait pas modele par modele. L'interface les affiche avec un badge
distinct pour que tu ne les confondes jamais avec de la donnee sourcee.


CHAMP A REMPLIR PLUS TARD
-------------------------
    occupation_turo : jours reellement loues par mois, observes sur Turo.
                      None partout pour l'instant -> l'app utilise le curseur
                      global. Des que tu as les vrais chiffres, remplace None
                      par le nombre et le calcul devient specifique au modele.
"""

# Saison de pointe de la demande locative, tiree de l'analyse de saisonnalite
# du rapport : decapotables et sportives explosent l'ete, AWD et VUS l'hiver.
SAISON_ETE = "ete"
SAISON_HIVER = "hiver"
SAISON_STABLE = "toute_annee"

VOITURES = [
    # =========================================================================
    # TOP 5 - LES PILIERS DU MARCHE
    # =========================================================================
    {
        "rang_location": 1,
        "marque": "Toyota", "modele": "RAV4", "carrosserie": "VUS compact",
        "carburant": "Hybride", "transmission": "Automatique", "traction": "AWD",
        "places": 5, "prix_min": 18000, "prix_max": 55000, "conso_L_100km": 6.0,
        "fiabilite": 9, "fiabilite_source": "Excellente (CR 2026)",
        "retention_valeur": 10, "retention_source": "Exceptionnelle - 1er CBB 2026",
        "cout_entretien": 650,
        "risque_vol": 10, "vols_annuels": 2080, "vol_source": "Extreme - 1er au Canada (Equite)",
        "tarif_min": 70, "tarif_max": 90, "saison": SAISON_HIVER,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "recherche", "tarif": "recherche",
                    "prix": "recherche", "cout_entretien": "estime"},
        "points_forts": [
            "1er au classement CBB 2026 de retention de valeur",
            "Hybride AWD : consommation de berline avec capacite hivernale",
            "Fiabilite Consumer Reports excellente",
        ],
        "points_faibles": [
            "2 080 vols par annee : vehicule LE PLUS VOLE au Canada",
            "Prime d'assurance majoree, antivol redondant obligatoire",
            "Concerne par le Cablegate (cable haute tension)",
        ],
        "alerte": "Vol : cible n°1 au Canada (2 080/an). Cablegate : garantie etendue a 10 ans apres action collective.",
        "notes": "Cablegate corrige par garantie etendue (8 ans/160 000 km, jusqu'a 10 ans sans limite sur certains modeles). Reparation hors garantie : 5 500-7 500 $.",
    },
    {
        "rang_location": 2,
        "marque": "Honda", "modele": "CR-V", "carrosserie": "VUS compact",
        "carburant": "Essence", "transmission": "Automatique (CVT)", "traction": "AWD",
        "places": 5, "prix_min": 22000, "prix_max": 40000, "conso_L_100km": 7.8,
        "fiabilite": 8, "fiabilite_source": "Tres Bonne (CR 2026)",
        "retention_valeur": 8, "retention_source": "Tres Bonne (CBB 2026)",
        "cout_entretien": 600,
        "risque_vol": 10, "vols_annuels": 1911, "vol_source": "Extreme - 3e au Canada (Equite)",
        "tarif_min": 65, "tarif_max": 85, "saison": SAISON_HIVER,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "recherche", "tarif": "recherche",
                    "prix": "recherche", "cout_entretien": "estime"},
        "points_forts": [
            "Habitacle le plus spacieux du segment compact",
            "Fiabilite mecanique de haut niveau",
            "Entretien raisonnable (600 $/an)",
        ],
        "points_faibles": [
            "1 911 vols par annee : 3e au Canada",
            "Consommation superieure au RAV4 hybride",
        ],
        "alerte": "Vol : 3e au Canada (1 911/an).",
        "notes": "Dilution d'huile corrigee par mise a jour logicielle.",
    },
    {
        "rang_location": 3,
        "marque": "Honda", "modele": "Civic", "carrosserie": "Berline compacte",
        "carburant": "Essence", "transmission": "Automatique (CVT)", "traction": "FWD",
        "places": 5, "prix_min": 15000, "prix_max": 28000, "conso_L_100km": 6.8,
        "fiabilite": 9, "fiabilite_source": "Excellente (CR 2026)",
        "retention_valeur": 8, "retention_source": "Bonne - 3e CBB 2026",
        "cout_entretien": 450,
        "risque_vol": 8, "vols_annuels": None, "vol_source": "Eleve - 5e au Canada (Equite)",
        "tarif_min": 45, "tarif_max": 60, "saison": SAISON_STABLE,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "recherche", "tarif": "recherche",
                    "prix": "recherche", "cout_entretien": "estime"},
        "points_forts": [
            "Entretien parmi les plus bas de la base (450 $/an)",
            "Retenue par la flotte d'autopartage Leo (validation du marche)",
            "Forte demande locative : etudiants et jeunes professionnels",
        ],
        "points_faibles": [
            "5e vehicule le plus vole au Canada",
            "Tarif plafonne a 45-60 $/jour",
        ],
        "alerte": "Vol : 5e au Canada.",
        "notes": "Choisie par Leo (nouveau service d'autopartage montrealais) pour sa flotte initiale de 600 vehicules.",
    },
    {
        "rang_location": 4,
        "marque": "Toyota", "modele": "Corolla", "carrosserie": "Berline compacte",
        "carburant": "Hybride", "transmission": "Automatique (CVT)", "traction": "FWD",
        "places": 5, "prix_min": 14000, "prix_max": 28000, "conso_L_100km": 5.0,
        "fiabilite": 9, "fiabilite_source": "76/100 (CR 2026)",
        "retention_valeur": 10, "retention_source": "Excellente - 1er CBB 2026",
        "cout_entretien": 400,
        "risque_vol": 4, "vols_annuels": None, "vol_source": "Modere (GAA)",
        "tarif_min": 45, "tarif_max": 60, "saison": SAISON_STABLE,
        "occupation_turo": None,
        "sources": {"fiabilite": "recherche", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "recherche", "cout_entretien": "estime"},
        "points_forts": [
            "Cout d'entretien le plus bas de toute la base (400 $/an)",
            "Consommation 5,0 L/100 km : la plus basse des thermiques",
            "1er CBB 2026 en retention de valeur",
            "Beaucoup moins volee que les VUS Toyota",
        ],
        "points_faibles": [
            "Tarif plafonne : marche locatif economique et sature",
            "Aucune differenciation face aux dizaines d'autres Corolla sur Turo",
        ],
        "alerte": None,
        "notes": "Toyota couronnee meilleure marque globale CBB pour une 5e annee consecutive (voitures) et 4e (camions/VUS).",
    },
    {
        "rang_location": 5,
        "marque": "Tesla", "modele": "Model 3", "carrosserie": "Berline electrique",
        "carburant": "Electrique", "transmission": "Automatique", "traction": "RWD/AWD",
        "places": 5, "prix_min": 28000, "prix_max": 55000, "conso_L_100km": None,
        "fiabilite": 7, "fiabilite_source": "Bonne (CR 2026)",
        "retention_valeur": 4, "retention_source": "CONFLIT : 'Moderee' (CBB 2026) vs 'depreciation extreme' (rapport initial)",
        "cout_entretien": 700,
        "risque_vol": 2, "vols_annuels": None, "vol_source": "Faible (Equite)",
        "tarif_min": 80, "tarif_max": 110, "saison": SAISON_STABLE,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "recherche", "cout_entretien": "estime"},
        "points_forts": [
            "80-110 $/jour pour un cout d'energie quasi nul (Hydro-Quebec)",
            "Un des vehicules les moins voles de la base",
            "Plaquettes de frein pouvant durer 160 000 km",
        ],
        "points_faibles": [
            "Depreciation : les deux sources se contredisent (voir note)",
            "Rouille des disques de frein par sous-utilisation du freinage physique",
            "Reseau de reparation restreint : immobilisations plus longues",
        ],
        "alerte": "Freins : nettoyage/lubrification annuelle des etriers obligatoire au Quebec (sel de deglacage), sinon 400-800 $/essieu.",
        "notes": "SOURCES DIVERGENTES sur la retention : le CBB 2026 la juge 'Moderee' alors que le rapport initial parlait de depreciation extreme liee aux baisses de prix du neuf. Note fixee a 4 (entre les deux) en attendant arbitrage.",
    },

    # =========================================================================
    # RANGS 6-15
    # =========================================================================
    {
        "rang_location": 6,
        "marque": "Toyota", "modele": "Highlander", "carrosserie": "VUS intermediaire",
        "carburant": "Hybride", "transmission": "Automatique (e-CVT)", "traction": "AWD",
        "places": 8, "prix_min": 32000, "prix_max": 62000, "conso_L_100km": 6.9,
        "fiabilite": 9, "fiabilite_source": "81/100 hybride (CR 2026)",
        "retention_valeur": 9, "retention_source": "Tres Bonne - 2e CBB 2026",
        "cout_entretien": 750,
        "risque_vol": 8, "vols_annuels": None, "vol_source": "Eleve - 8e au Canada (Equite)",
        "tarif_min": 100, "tarif_max": 130, "saison": SAISON_HIVER,
        "occupation_turo": None,
        "sources": {"fiabilite": "recherche", "retention_valeur": "converti",
                    "risque_vol": "recherche", "tarif": "recherche",
                    "prix": "estime", "cout_entretien": "estime"},
        "points_forts": [
            "81/100 CR : une des meilleures notes de fiabilite du rapport",
            "8 places + AWD : combinaison rare et tres demandee en hiver",
            "Tarif eleve (100-130 $/jour) pour une consommation de 6,9 L/100 km",
        ],
        "points_faibles": [
            "8e vehicule le plus vole au Canada",
            "Concerne par le Cablegate (hybride AWD 2020-2024)",
        ],
        "alerte": "Cablegate : modeles hybrides 2020-2024 concernes. Inspection annuelle du connecteur HT imperative.",
        "notes": "Prix et entretien estimes : le rapport ne les chiffrait pas pour ce modele.",
    },
    {
        "rang_location": 7,
        "marque": "Subaru", "modele": "Crosstrek", "carrosserie": "VUS sous-compact",
        "carburant": "Essence", "transmission": "Automatique (CVT)", "traction": "AWD",
        "places": 5, "prix_min": 19000, "prix_max": 35000, "conso_L_100km": 7.5,
        "fiabilite": 9, "fiabilite_source": "78/100 (CR 2026)",
        "retention_valeur": 9, "retention_source": "Excellente - 2e CBB 2026",
        "cout_entretien": 700,
        "risque_vol": 2, "vols_annuels": None, "vol_source": "Faible (Equite)",
        "tarif_min": 60, "tarif_max": 80, "saison": SAISON_HIVER,
        "occupation_turo": None,
        "sources": {"fiabilite": "recherche", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "recherche", "cout_entretien": "recherche"},
        "points_forts": [
            "Quasi jamais vole : avantage majeur au Quebec",
            "2e CBB 2026 en retention, juste derriere le RAV4",
            "AWD symetrique : reference pour ski et Laurentides",
        ],
        "points_faibles": [
            "Vidange synthetique tous les 6 000-8 000 km au lieu de 10 000-12 000",
            "Entretien 15-20 % plus cher que la moyenne du segment",
        ],
        "alerte": None,
        "notes": "Moteur boxer serie FB : le probleme historique de joints de culasse (moteurs EJ) est largement corrige, mais la surconsommation d'huile impose des vidanges rapprochees.",
    },
    {
        "rang_location": 8,
        "marque": "Hyundai", "modele": "Elantra", "carrosserie": "Berline compacte",
        "carburant": "Essence", "transmission": "Automatique", "traction": "FWD",
        "places": 5, "prix_min": 12000, "prix_max": 25000, "conso_L_100km": 6.5,
        "fiabilite": 5, "fiabilite_source": "Moyenne (CR 2026)",
        "retention_valeur": 5, "retention_source": "Moyenne (CBB 2026)",
        "cout_entretien": 500,
        "risque_vol": 5, "vols_annuels": None, "vol_source": "Modere (GAA)",
        "tarif_min": 42, "tarif_max": 55, "saison": SAISON_STABLE,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "estime", "cout_entretien": "estime"},
        "points_forts": [
            "Prix d'acquisition le plus bas du segment berline",
            "Garantie constructeur longue chez Hyundai",
        ],
        "points_faibles": [
            "Fiabilite et retention toutes deux jugees moyennes",
            "Tarif le plus bas de la base avec la Sentra : marge tres mince",
        ],
        "alerte": None,
        "notes": "Prix et entretien estimes.",
    },
    {
        "rang_location": 9,
        "marque": "Dodge", "modele": "Ram 1500", "carrosserie": "Camionnette pleine grandeur",
        "carburant": "Essence", "transmission": "Automatique 8 rapports", "traction": "4RM",
        "places": 6, "prix_min": 25000, "prix_max": 70000, "conso_L_100km": 13.5,
        "fiabilite": 3, "fiabilite_source": "Faible (CR 2026)",
        "retention_valeur": 7, "retention_source": "Bonne (CBB 2026)",
        "cout_entretien": 1300,
        "risque_vol": 10, "vols_annuels": 2018, "vol_source": "Extreme - 2e au Canada (Equite)",
        "tarif_min": 100, "tarif_max": 140, "saison": SAISON_STABLE,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "recherche", "tarif": "recherche",
                    "prix": "estime", "cout_entretien": "estime"},
        "points_forts": [
            "Tarif eleve (100-140 $/jour), demande constante (chantiers, demenagements)",
            "Prix d'entree accessible en occasion",
        ],
        "points_faibles": [
            "2 018 vols par annee : 2e au Canada",
            "Fiabilite jugee Faible par Consumer Reports",
            "13,5 L/100 km : tres sensible au prix de l'essence",
        ],
        "alerte": "Vol : 2e au Canada (2 018/an) ET fiabilite Faible. Combinaison la plus defavorable de la base.",
        "notes": "Prix et entretien estimes.",
    },
    {
        "rang_location": 10,
        "marque": "Ford", "modele": "F-150", "carrosserie": "Camionnette pleine grandeur",
        "carburant": "Essence/Hybride", "transmission": "Automatique 10 rapports", "traction": "4RM",
        "places": 5, "prix_min": 25000, "prix_max": 70000, "conso_L_100km": 14.5,
        "fiabilite": 5, "fiabilite_source": "Moyenne (CR 2026)",
        "retention_valeur": 7, "retention_source": "Bonne (CBB 2026)",
        "cout_entretien": 1400,
        "risque_vol": 10, "vols_annuels": 1833, "vol_source": "Extreme - 4e au Canada (Equite)",
        "tarif_min": 110, "tarif_max": 150, "saison": SAISON_STABLE,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "recherche", "tarif": "recherche",
                    "prix": "recherche", "cout_entretien": "recherche"},
        "points_forts": [
            "110-150 $/jour : un des meilleurs tarifs hors luxe",
            "Pieces et ateliers disponibles partout au Quebec",
        ],
        "points_faibles": [
            "Transmission 10R80 : fuites du corps de valve, usure des moyeux d'embrayage",
            "5 000-8 000 $ de reparation hors garantie",
            "1 833 vols par annee : 4e au Canada",
            "14,5 L/100 km : la pire consommation de la base",
        ],
        "alerte": "Transmission 10R80 : defaut chronique documente. Risque de facture de 5 000-8 000 $ hors garantie.",
        "notes": "Excellente retention de valeur malgre les problemes mecaniques.",
    },
    {
        "rang_location": 11,
        "marque": "Toyota", "modele": "Tundra", "carrosserie": "Camionnette pleine grandeur",
        "carburant": "Essence/Hybride", "transmission": "Automatique 10 rapports", "traction": "4RM",
        "places": 5, "prix_min": 55000, "prix_max": 85000, "conso_L_100km": 13.0,
        "fiabilite": 7, "fiabilite_source": "74/100 (comparaison Tacoma, CR 2026)",
        "retention_valeur": 10, "retention_source": "Excellente - 1er CBB 2026",
        "cout_entretien": 1000,
        "risque_vol": 10, "vols_annuels": None, "vol_source": "Extreme - 1re FREQUENCE au Quebec, annees 2022-2024 (GAA)",
        "tarif_min": 120, "tarif_max": 160, "saison": SAISON_STABLE,
        "occupation_turo": None,
        "sources": {"fiabilite": "recherche", "retention_valeur": "converti",
                    "risque_vol": "recherche", "tarif": "recherche",
                    "prix": "recherche", "cout_entretien": "estime"},
        "points_forts": [
            "120-160 $/jour, 2e meilleur tarif hors luxe",
            "1er CBB 2026 en retention de valeur",
        ],
        "points_faibles": [
            "1re FREQUENCE de vol au Quebec (millesimes 2022-2024)",
            "Prix d'acquisition 55-85 k$ : capital immobilise enorme",
            "Assurance commerciale possiblement refusee ou prohibitive",
        ],
        "alerte": "ALERTE VOL MAXIMALE. La 'frequence' du GAA mesure la proportion des exemplaires assures qui disparaissent : c'est le pire indicateur possible, pire qu'un volume brut eleve.",
        "notes": "Probleme moteur V6 biturbo 2022-2023 corrige sous garantie.",
    },
    {
        "rang_location": 12,
        "marque": "Nissan", "modele": "Sentra", "carrosserie": "Berline compacte",
        "carburant": "Essence", "transmission": "Automatique (CVT)", "traction": "FWD",
        "places": 5, "prix_min": 12000, "prix_max": 24000, "conso_L_100km": 6.7,
        "fiabilite": 7, "fiabilite_source": "Bonne (CR 2026)",
        "retention_valeur": 5, "retention_source": "Moyenne (CBB 2026)",
        "cout_entretien": 450,
        "risque_vol": 2, "vols_annuels": None, "vol_source": "Faible (Equite)",
        "tarif_min": 40, "tarif_max": 50, "saison": SAISON_STABLE,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "estime", "cout_entretien": "estime"},
        "points_forts": [
            "Cout d'acquisition et d'entretien tres bas",
            "Quasi jamais volee",
        ],
        "points_faibles": [
            "40-50 $/jour : le tarif le plus bas de toute la base",
            "Retention de valeur moyenne",
        ],
        "alerte": None,
        "notes": "Prix et entretien estimes.",
    },
    {
        "rang_location": 13,
        "marque": "Jeep", "modele": "Wrangler (4xe)", "carrosserie": "VUS decapotable",
        "carburant": "Essence/PHEV", "transmission": "Automatique", "traction": "4RM",
        "places": 5, "prix_min": 30000, "prix_max": 65000, "conso_L_100km": 11.0,
        "fiabilite": 5, "fiabilite_source": "Moyenne (CR 2026)",
        "retention_valeur": 7, "retention_source": "Bonne (CBB 2026)",
        "cout_entretien": 1200,
        "risque_vol": 8, "vols_annuels": None, "vol_source": "Eleve - 6e au Canada (Equite)",
        "tarif_min": 100, "tarif_max": 140, "saison": SAISON_ETE,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "recherche", "tarif": "recherche",
                    "prix": "estime", "cout_entretien": "estime"},
        "points_forts": [
            "Taux d'occupation exceptionnel l'ete (segment decapotable)",
            "Version 4xe : admissible a la DPA categorie 54 (plafond 61 000 $)",
        ],
        "points_faibles": [
            "6e vehicule le plus vole au Canada",
            "Demande tres saisonniere : creux marque en hiver",
            "Fiabilite moyenne, entretien eleve",
        ],
        "alerte": "Demande fortement saisonniere : rentabilite concentree sur juin-septembre.",
        "notes": "Prix et entretien estimes.",
    },
    {
        "rang_location": 14,
        "marque": "Toyota", "modele": "Sienna", "carrosserie": "Fourgonnette",
        "carburant": "Hybride", "transmission": "Automatique (e-CVT)", "traction": "FWD/AWD",
        "places": 8, "prix_min": 45000, "prix_max": 70000, "conso_L_100km": 6.8,
        "fiabilite": 9, "fiabilite_source": "Excellente (CR 2026)",
        "retention_valeur": 10, "retention_source": "Exceptionnelle - 1er CBB 2026",
        "cout_entretien": 600,
        "risque_vol": 5, "vols_annuels": None, "vol_source": "Modere (GAA)",
        "tarif_min": 100, "tarif_max": 150, "saison": SAISON_STABLE,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "recherche", "cout_entretien": "estime"},
        "points_forts": [
            "Demande Turo largement superieure a l'offre (familles 7-8 places)",
            "6,8 L/100 km pour 8 places : imbattable dans sa categorie",
            "1er CBB 2026 en retention + fiabilite excellente",
            "Risque de vol seulement modere, contrairement aux autres Toyota",
        ],
        "points_faibles": [
            "45-70 k$ d'acquisition : capital immobilise important",
            "Concerne par le Cablegate (hybride 2021-2024)",
        ],
        "alerte": "Cablegate : millesimes 2021-2024 concernes.",
        "notes": "Le meilleur rapport tarif/risque de la base pour la location.",
    },
    {
        "rang_location": 15,
        "marque": "Subaru", "modele": "Impreza", "carrosserie": "Berline/Hayon",
        "carburant": "Essence", "transmission": "Automatique (CVT)", "traction": "AWD",
        "places": 5, "prix_min": 15000, "prix_max": 30000, "conso_L_100km": 7.2,
        "fiabilite": 10, "fiabilite_source": "80/100 - 1re au classement CR 2026",
        "retention_valeur": 8, "retention_source": "Tres Bonne (CBB 2026)",
        "cout_entretien": 600,
        "risque_vol": 2, "vols_annuels": None, "vol_source": "Faible (Equite)",
        "tarif_min": 45, "tarif_max": 60, "saison": SAISON_HIVER,
        "occupation_turo": None,
        "sources": {"fiabilite": "recherche", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "estime", "cout_entretien": "estime"},
        "points_forts": [
            "MEILLEURE fiabilite du rapport : 80/100, 1re du classement CR 2026",
            "AWD de serie a un prix de berline compacte",
            "Quasi jamais volee",
        ],
        "points_faibles": [
            "Tarif limite a 45-60 $/jour malgre l'AWD",
            "Vidanges rapprochees comme tous les moteurs boxer",
        ],
        "alerte": None,
        "notes": "Prix et entretien estimes. Le meilleur compromis fiabilite/risque de vol de la base.",
    },

    # =========================================================================
    # RANGS 16-30
    # =========================================================================
    {
        "rang_location": 16,
        "marque": "Chevrolet", "modele": "Trax", "carrosserie": "VUS sous-compact",
        "carburant": "Essence", "transmission": "Automatique", "traction": "FWD",
        "places": 5, "prix_min": 23000, "prix_max": 29000, "conso_L_100km": 7.2,
        "fiabilite": 7, "fiabilite_source": "Bonne (CR 2026)",
        "retention_valeur": 10, "retention_source": "Excellente - 1er de son segment CBB 2026",
        "cout_entretien": 500,
        "risque_vol": 2, "vols_annuels": None, "vol_source": "Faible (Equite)",
        "tarif_min": 50, "tarif_max": 70, "saison": SAISON_STABLE,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "recherche", "cout_entretien": "estime"},
        "points_forts": [
            "1er de son segment au CBB 2026 pour la retention de valeur",
            "Peu vole, entretien bas, prix d'entree contenu",
        ],
        "points_faibles": [
            "Aucune version AWD : handicap reel sur le marche hivernal quebecois",
        ],
        "alerte": None,
        "notes": "Le seul FWD du haut du classement : penalise sur la demande hivernale.",
    },
    {
        "rang_location": 17,
        "marque": "Lexus", "modele": "NX", "carrosserie": "VUS de luxe",
        "carburant": "Hybride/PHEV", "transmission": "Automatique (e-CVT)", "traction": "AWD",
        "places": 5, "prix_min": 35000, "prix_max": 70000, "conso_L_100km": 7.5,
        "fiabilite": 8, "fiabilite_source": "71/100 (CR 2026)",
        "retention_valeur": 9, "retention_source": "Excellente - 2e PHEV CBB 2026",
        "cout_entretien": 850,
        "risque_vol": 5, "vols_annuels": None, "vol_source": "Modere (GAA)",
        "tarif_min": 110, "tarif_max": 150, "saison": SAISON_HIVER,
        "occupation_turo": None,
        "sources": {"fiabilite": "recherche", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "estime", "cout_entretien": "estime"},
        "points_forts": [
            "110-150 $/jour avec un risque de vol seulement modere",
            "Version 450h+ : DPA categorie 54 (plafond 61 000 $)",
            "Luxe fiable sans les couts d'entretien allemands",
        ],
        "points_faibles": [
            "Age minimum locataire 25 ans (categorie luxe Turo)",
            "Concerne par le Cablegate (NX 350h et 450h+)",
        ],
        "alerte": "Cablegate : NX 350h et NX 450h+ concernes. Age minimum locataire 25 ans sur Turo.",
        "notes": "Prix et entretien estimes. Meilleur ratio tarif/risque du segment luxe.",
    },
    {
        "rang_location": 18,
        "marque": "Toyota", "modele": "Grand Highlander", "carrosserie": "VUS intermediaire",
        "carburant": "Hybride", "transmission": "Automatique (e-CVT)", "traction": "AWD",
        "places": 8, "prix_min": 45000, "prix_max": 70000, "conso_L_100km": 7.4,
        "fiabilite": 8, "fiabilite_source": "73/100 (CR 2026)",
        "retention_valeur": 8, "retention_source": "Tres Bonne - 3e CBB 2026",
        "cout_entretien": 750,
        "risque_vol": 5, "vols_annuels": None, "vol_source": "Modere (GAA)",
        "tarif_min": 130, "tarif_max": 160, "saison": SAISON_HIVER,
        "occupation_turo": None,
        "sources": {"fiabilite": "recherche", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "estime", "cout_entretien": "estime"},
        "points_forts": [
            "130-160 $/jour : 3e meilleur tarif de la base hors sportives",
            "8 places + AWD + hybride, risque de vol seulement modere",
        ],
        "points_faibles": [
            "45-70 k$ d'acquisition",
            "Modele recent : historique de fiabilite encore court",
        ],
        "alerte": None,
        "notes": "Prix et entretien estimes.",
    },
    {
        "rang_location": 19,
        "marque": "Porsche", "modele": "Macan", "carrosserie": "VUS de luxe",
        "carburant": "Essence/Electrique", "transmission": "Automatique (PDK)", "traction": "AWD",
        "places": 5, "prix_min": 45000, "prix_max": 100000, "conso_L_100km": 11.0,
        "fiabilite": 7, "fiabilite_source": "Bonne (CR 2026)",
        "retention_valeur": 10, "retention_source": "Excellente - 1er, Porsche rafle 4 prix CBB 2026",
        "cout_entretien": 2200,
        "risque_vol": 5, "vols_annuels": None, "vol_source": "Modere (GAA)",
        # CORRECTION : classe "ete" par erreur au depart. Le Macan est un VUS
        # a traction integrale, pas une decapotable. Le rapport ne le cite
        # jamais parmi les vehicules a demande estivale (il nomme le Wrangler,
        # la Mustang et la Corvette). Demande stable toute l'annee.
        "tarif_min": 150, "tarif_max": 220, "saison": SAISON_STABLE,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "estime", "cout_entretien": "estime"},
        "points_forts": [
            "150-220 $/jour : 2e tarif le plus eleve de la base",
            "Seule marque de luxe europeenne a echapper a la fatalite de la depreciation",
            "4 prix de valeur residuelle CBB 2026",
        ],
        "points_faibles": [
            "Entretien 2 200 $/an estime : le plus eleve de la base",
            "Age minimum locataire 30 ans (super luxe) : bassin tres reduit",
            "Capital immobilise de 45 a 100 k$",
        ],
        "alerte": "Categorie super luxe Turo : locataires de 30 ans et plus uniquement.",
        "notes": "Prix et entretien estimes. Le rapport identifie Porsche comme la seule exception viable du luxe europeen.",
    },
    {
        "rang_location": 20,
        "marque": "Hyundai", "modele": "Kona (EV)", "carrosserie": "VUS sous-compact",
        "carburant": "Electrique", "transmission": "Automatique", "traction": "FWD",
        "places": 5, "prix_min": 22000, "prix_max": 40000, "conso_L_100km": None,
        "fiabilite": 7, "fiabilite_source": "Bonne (CR 2026)",
        "retention_valeur": 9, "retention_source": "Excellente - 1er VUS/camion electrique CBB 2026",
        "cout_entretien": 550,
        "risque_vol": 2, "vols_annuels": None, "vol_source": "Faible (Equite)",
        "tarif_min": 55, "tarif_max": 80, "saison": SAISON_STABLE,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "recherche", "cout_entretien": "estime"},
        "points_forts": [
            "Prix CBB 2026 du meilleur VUS electrique grand public",
            "Cout d'energie derisoire, aucune vidange",
            "Quasi jamais vole",
            "DPA categorie 54 : plafond 61 000 $ au lieu de 39 000 $",
        ],
        "points_faibles": [
            "Autonomie reduite par le froid quebecois",
            "Historique de rappels batterie 2019-2020 (corriges)",
        ],
        "alerte": None,
        "notes": "Retention revue a la hausse (6 -> 9) suite au prix CBB 2026 du meilleur VE.",
    },
    {
        "rang_location": 21,
        "marque": "Chevrolet", "modele": "Equinox EV", "carrosserie": "VUS electrique",
        "carburant": "Electrique", "transmission": "Automatique", "traction": "FWD/AWD",
        "places": 5, "prix_min": 35000, "prix_max": 55000, "conso_L_100km": None,
        "fiabilite": 6, "fiabilite_source": "INCERTAINE - modele trop recent (CR 2026)",
        "retention_valeur": 8, "retention_source": "Tres Bonne - 2e VE CBB 2026",
        "cout_entretien": 500,
        "risque_vol": 2, "vols_annuels": None, "vol_source": "Faible (Equite)",
        "tarif_min": 70, "tarif_max": 90, "saison": SAISON_STABLE,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "estime", "cout_entretien": "estime"},
        "points_forts": [
            "70-90 $/jour avec des couts operationnels de VE",
            "2e VE au CBB 2026 pour la retention",
            "DPA categorie 54",
        ],
        "points_faibles": [
            "FIABILITE INCERTAINE : modele trop recent pour un historique",
            "J.D. Power 2026 : 204 problemes/100 vehicules, surtout logiciels et ecrans",
        ],
        "alerte": "Fiabilite non etablie : aucun recul sur ce modele. La note de 6 est un placeholder prudent, pas une mesure.",
        "notes": "Prix et entretien estimes.",
    },
    {
        "rang_location": 22,
        "marque": "Volvo", "modele": "V60", "carrosserie": "Familiale de luxe",
        "carburant": "Essence/PHEV", "transmission": "Automatique", "traction": "AWD",
        "places": 5, "prix_min": 30000, "prix_max": 60000, "conso_L_100km": 8.8,
        "fiabilite": 7, "fiabilite_source": "Bonne (CR 2026)",
        "retention_valeur": 10, "retention_source": "Exceptionnelle - 1er CBB 2026",
        "cout_entretien": 1300,
        "risque_vol": 2, "vols_annuels": None, "vol_source": "Faible (Equite)",
        "tarif_min": 120, "tarif_max": 160, "saison": SAISON_HIVER,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "estime", "cout_entretien": "estime"},
        "points_forts": [
            "120-160 $/jour AVEC un risque de vol faible : combinaison rare",
            "1er CBB 2026 en retention de valeur",
            "AWD, adaptee a l'hiver",
        ],
        "points_faibles": [
            "Entretien 1 300 $/an estime (piece europeennes)",
            "Age minimum locataire 25 ans (categorie luxe)",
        ],
        "alerte": None,
        "notes": "Prix et entretien estimes. Profil interessant : tarif de luxe sans le risque de vol du luxe.",
    },
    {
        "rang_location": 23,
        "marque": "Honda", "modele": "Accord", "carrosserie": "Berline intermediaire",
        "carburant": "Essence/Hybride", "transmission": "Automatique (CVT)", "traction": "FWD",
        "places": 5, "prix_min": 20000, "prix_max": 42000, "conso_L_100km": 6.5,
        "fiabilite": 8, "fiabilite_source": "74/100 (CR 2026)",
        "retention_valeur": 8, "retention_source": "Tres Bonne (CBB 2026)",
        "cout_entretien": 550,
        "risque_vol": 8, "vols_annuels": None, "vol_source": "Eleve (Equite)",
        "tarif_min": 60, "tarif_max": 80, "saison": SAISON_STABLE,
        "occupation_turo": None,
        "sources": {"fiabilite": "recherche", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "estime", "cout_entretien": "estime"},
        "points_forts": [
            "60-80 $/jour, superieur a la Civic pour un cout d'entretien voisin",
            "Bonne fiabilite et bonne retention",
        ],
        "points_faibles": [
            "Risque de vol eleve",
            "FWD uniquement : moins demandee l'hiver",
        ],
        "alerte": None,
        "notes": "Prix et entretien estimes.",
    },
    {
        "rang_location": 24,
        "marque": "Lexus", "modele": "RX", "carrosserie": "VUS de luxe",
        "carburant": "Essence/Hybride/PHEV", "transmission": "Automatique", "traction": "AWD",
        "places": 5, "prix_min": 35000, "prix_max": 80000, "conso_L_100km": 8.5,
        "fiabilite": 9, "fiabilite_source": "Excellente (CR 2026)",
        "retention_valeur": 9, "retention_source": "Tres Bonne - 2e PHEV CBB 2026",
        "cout_entretien": 900,
        "risque_vol": 9, "vols_annuels": None, "vol_source": "Eleve - 10e au Canada (Equite)",
        "tarif_min": 130, "tarif_max": 180, "saison": SAISON_HIVER,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "recherche", "tarif": "recherche",
                    "prix": "recherche", "cout_entretien": "estime"},
        "points_forts": [
            "130-180 $/jour : 3e tarif le plus eleve de la base",
            "Fiabilite excellente pour du luxe",
        ],
        "points_faibles": [
            "10e vehicule le plus vole au Canada",
            "Age minimum locataire 25-30 ans : bassin reduit",
            "Concerne par le Cablegate (RX 350h et 450h+)",
        ],
        "alerte": "Vol : 10e au Canada, historiquement tres cible a Montreal. Cablegate : RX 350h et 450h+ concernes.",
        "notes": "Tarif eleve mais expose au risque de vol.",
    },
    {
        "rang_location": 25,
        "marque": "Toyota", "modele": "Prius", "carrosserie": "Berline hybride",
        "carburant": "Hybride", "transmission": "Automatique (e-CVT)", "traction": "FWD/AWD",
        "places": 5, "prix_min": 20000, "prix_max": 40000, "conso_L_100km": 4.5,
        "fiabilite": 9, "fiabilite_source": "Excellente (CR 2026)",
        "retention_valeur": 10, "retention_source": "Excellente - 1er CBB 2026",
        "cout_entretien": 450,
        "risque_vol": 5, "vols_annuels": None, "vol_source": "Modere (GAA)",
        "tarif_min": 60, "tarif_max": 80, "saison": SAISON_STABLE,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "estime", "cout_entretien": "estime"},
        "points_forts": [
            "4,5 L/100 km : la consommation la plus basse de toute la base",
            "60-80 $/jour, nettement au-dessus de la Corolla pour un cout voisin",
            "ECHAPPE au Cablegate : architecture hybride differente",
            "1er CBB 2026 + fiabilite excellente",
        ],
        "points_faibles": [
            "Image utilitaire, moins desirable qu'un VUS pour certains locataires",
        ],
        "alerte": None,
        "notes": "Le rapport la designe explicitement comme socle economique sur. Seule hybride Toyota non concernee par le Cablegate.",
    },
    {
        "rang_location": 26,
        "marque": "Chevrolet", "modele": "Corvette", "carrosserie": "Sportive de luxe",
        "carburant": "Essence", "transmission": "Automatique (DCT)", "traction": "RWD",
        "places": 2, "prix_min": 60000, "prix_max": 120000, "conso_L_100km": 12.5,
        "fiabilite": 7, "fiabilite_source": "Bonne (CR 2026)",
        "retention_valeur": 10, "retention_source": "Excellente - 1er CBB 2026",
        "cout_entretien": 1800,
        "risque_vol": 2, "vols_annuels": None, "vol_source": "Faible (Equite)",
        "tarif_min": 250, "tarif_max": 400, "saison": SAISON_ETE,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "estime", "cout_entretien": "estime"},
        "points_forts": [
            "250-400 $/jour : DE LOIN le tarif le plus eleve de la base",
            "1er CBB 2026 en retention malgre le segment sportif",
            "Peu volee",
        ],
        "points_faibles": [
            "Demande concentree sur juin-septembre : rentabilite tres saisonniere",
            "Categorie super luxe Turo : locataires de 30 ans et plus",
            "60-120 k$ de capital immobilise, 2 places seulement",
        ],
        "alerte": "Rentabilite concentree sur 4 mois. Categorie super luxe : locataires 30 ans et plus.",
        "notes": "Prix et entretien estimes.",
    },
    {
        "rang_location": 27,
        "marque": "Kia", "modele": "Sorento PHEV", "carrosserie": "VUS hybride rechargeable",
        "carburant": "PHEV", "transmission": "Automatique", "traction": "AWD",
        "places": 7, "prix_min": 35000, "prix_max": 60000, "conso_L_100km": 7.5,
        "fiabilite": 7, "fiabilite_source": "Bonne (CR 2026)",
        "retention_valeur": 10, "retention_source": "Excellente - 1er CBB 2026",
        "cout_entretien": 700,
        "risque_vol": 5, "vols_annuels": None, "vol_source": "Modere (GAA)",
        "tarif_min": 90, "tarif_max": 120, "saison": SAISON_HIVER,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "estime", "cout_entretien": "estime"},
        "points_forts": [
            "1er CBB 2026 en retention de valeur",
            "7 places + AWD + PHEV : DPA categorie 54 (plafond 61 000 $)",
            "Le rapport designe les PHEV comme l'investissement le plus strategique",
        ],
        "points_faibles": [
            "Risque de vol modere",
            "Complexite mecanique du PHEV : plus de points de defaillance",
        ],
        "alerte": None,
        "notes": "Prix et entretien estimes. Le PHEV apaise l'anxiete d'autonomie des locataires tout en offrant les avantages fiscaux du VZE.",
    },
    {
        "rang_location": 28,
        "marque": "Ford", "modele": "Mustang", "carrosserie": "Sportive/decapotable",
        "carburant": "Essence", "transmission": "Automatique/Manuelle", "traction": "RWD",
        "places": 4, "prix_min": 25000, "prix_max": 70000, "conso_L_100km": 12.0,
        "fiabilite": 5, "fiabilite_source": "Moyenne (CR 2026)",
        "retention_valeur": 7, "retention_source": "Bonne (CBB 2026)",
        "cout_entretien": 1100,
        "risque_vol": 2, "vols_annuels": None, "vol_source": "Faible (Equite)",
        "tarif_min": 120, "tarif_max": 180, "saison": SAISON_ETE,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "estime", "cout_entretien": "estime"},
        "points_forts": [
            "120-180 $/jour l'ete pour un prix d'entree accessible en occasion",
            "Peu volee",
        ],
        "points_faibles": [
            "Demande quasi nulle de novembre a avril (RWD + decapotable)",
            "Version manuelle : reduit fortement le bassin de locataires",
            "Fiabilite moyenne",
        ],
        "alerte": "RWD + decapotable : quasi inlouable en hiver quebecois. Rentabilite sur 4-5 mois.",
        "notes": "Prix et entretien estimes. La transmission manuelle reduit le bassin de locataires potentiels.",
    },
    {
        "rang_location": 29,
        "marque": "BMW", "modele": "Serie 3", "carrosserie": "Berline de luxe",
        "carburant": "Essence/PHEV", "transmission": "Automatique", "traction": "AWD",
        "places": 5, "prix_min": 20000, "prix_max": 60000, "conso_L_100km": 9.0,
        "fiabilite": 3, "fiabilite_source": "Faible (CR 2026)",
        "retention_valeur": 2, "retention_source": "Faible (CBB 2026)",
        "cout_entretien": 2000,
        "risque_vol": 5, "vols_annuels": None, "vol_source": "Modere (GAA)",
        "tarif_min": 100, "tarif_max": 140, "saison": SAISON_STABLE,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "recherche",
                    "prix": "recherche", "cout_entretien": "recherche"},
        "points_forts": [
            "100-140 $/jour : tarif etonnamment eleve",
            "Prix d'entree accessible en occasion (justement a cause de la depreciation)",
        ],
        "points_faibles": [
            "Identifiee explicitement comme ACTIF A EVITER pour la location",
            "Pannes couteuses : pompes ABS, arbres de transmission, fuites de refroidissement",
            "Fiabilite ET retention les plus faibles de toute la base",
            "Perd jusqu'a 60 % de sa valeur",
        ],
        "alerte": "Le rapport la classe parmi les vehicules a EVITER pour la location. Entretien 2 000 $/an, le pire de la base.",
        "notes": "Cas d'ecole : un tarif journalier eleve ne compense pas une structure de couts defaillante.",
    },
    {
        "rang_location": 30,
        "marque": "Acura", "modele": "TLX", "carrosserie": "Berline de luxe",
        "carburant": "Essence", "transmission": "Automatique", "traction": "AWD",
        "places": 5, "prix_min": 25000, "prix_max": 50000, "conso_L_100km": 9.5,
        "fiabilite": 7, "fiabilite_source": "Bonne (CR 2026)",
        "retention_valeur": 5, "retention_source": "Moyenne (CBB 2026)",
        "cout_entretien": 800,
        "risque_vol": 10, "vols_annuels": None, "vol_source": "Extreme - 1re FREQUENCE au Quebec avec le RDX (GAA)",
        "tarif_min": 80, "tarif_max": 110, "saison": SAISON_STABLE,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "recherche", "tarif": "recherche",
                    "prix": "recherche", "cout_entretien": "estime"},
        "points_forts": [
            "Ingenierie Honda avec finition premium et AWD de serie",
            "80-110 $/jour",
        ],
        "points_faibles": [
            "FREQUENCE de vol extreme au Quebec (avec le RDX)",
            "Retention de valeur moyenne pour du semi-luxe",
        ],
        "alerte": "Le GAA place la TLX et le RDX parmi les plus hautes FREQUENCES de vol du Quebec. Pratiquement inexploitable commercialement.",
        "notes": "Bon vehicule sur le papier, detruit par une seule variable : le vol.",
    },

    # =========================================================================
    # HORS TOP 30 - conserve de la premiere vague de recherche
    # =========================================================================
    {
        "rang_location": None,
        "marque": "Mazda", "modele": "Mazda 3", "carrosserie": "Berline/Hayon",
        "carburant": "Essence", "transmission": "Automatique", "traction": "FWD/AWD",
        "places": 5, "prix_min": 13000, "prix_max": 27000, "conso_L_100km": 7.0,
        "fiabilite": 8, "fiabilite_source": "Tres Bonne (rapport initial)",
        "retention_valeur": 7, "retention_source": "Bonne (rapport initial)",
        "cout_entretien": 500,
        "risque_vol": 2, "vols_annuels": None, "vol_source": "Faible (rapport initial)",
        "tarif_min": 55, "tarif_max": 75, "saison": SAISON_STABLE,
        "occupation_turo": None,
        "sources": {"fiabilite": "converti", "retention_valeur": "converti",
                    "risque_vol": "converti", "tarif": "estime",
                    "prix": "recherche", "cout_entretien": "estime"},
        "points_forts": [
            "Quasi jamais volee",
            "Habitacle premium qui justifie un tarif superieur a Civic/Corolla",
            "Prix d'acquisition le plus bas de la base",
        ],
        "points_faibles": [
            "Absente du top 30 des vehicules de location : demande a valider",
            "Places arriere etroites",
        ],
        "alerte": None,
        "notes": "Ne figure PAS dans le top 30 du rapport de location. Conservee car les donnees de la premiere recherche restent valides, mais sa demande locative reelle n'est pas documentee.",
    },
]


# =============================================================================
# FONCTIONS D'ACCES
# =============================================================================

def prix_moyen(v):
    """Prix d'acquisition median (milieu de la fourchette de marche)."""
    return (v["prix_min"] + v["prix_max"]) // 2


def tarif_moyen(v):
    """Tarif Turo median (milieu de la fourchette observee dans le rapport)."""
    return (v["tarif_min"] + v["tarif_max"]) // 2


def nom(v):
    return f"{v['marque']} {v['modele']}"


# Compatibilite : plusieurs fonctions de calcul lisent cette cle directement.
for _v in VOITURES:
    _v["prix_location_jour_estime"] = tarif_moyen(_v)
