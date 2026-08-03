"""
Textes de l'application - francais et anglais
==============================================

TOUT le texte affiche a l'ecran vit ici, et nulle part ailleurs.

POURQUOI CENTRALISER
--------------------
Avant, les libelles etaient eparpilles : scoring.py portait les noms de
criteres, signal_marche.py les explications de saison, carflipper.py le reste.
Traduire aurait demande de modifier chaque module, et le prochain texte ajoute
serait forcement reste en francais dans un seul d'entre eux.

Desormais les autres fichiers ne contiennent plus que des nombres et de la
logique. Ajouter une langue = ajouter une cle dans ce fichier.

COMMENT UTILISER
----------------
    from langues import t
    t("bouton_retour")                  -> "Retour" ou "Back"
    t("nb_vehicules", n=31)             -> insere une valeur

La langue courante est stockee dans st.session_state["langue"] et lue par
definir_langue() au demarrage de chaque affichage.
"""

LANGUES = {"fr": "Français", "en": "English"}
_courante = "fr"


def definir_langue(code):
    global _courante
    _courante = code if code in LANGUES else "fr"


def langue():
    return _courante


def t(cle, **valeurs):
    """
    Retourne le texte dans la langue courante.

    Si une cle manque en anglais, on retombe sur le francais plutot que
    d'afficher un identifiant technique a l'utilisateur.
    """
    textes = UI.get(_courante, UI["fr"])
    valeur = textes.get(cle, UI["fr"].get(cle, cle))
    return valeur.format(**valeurs) if valeurs else valeur


def terme(mot):
    """Traduit un terme de la base de donnees (carrosserie, carburant...)."""
    if _courante == "fr":
        return mot
    return TERMES_EN.get(mot, mot)


def vehicule(nom_vehicule, champ, defaut):
    """Texte traduit d'un vehicule, avec repli sur la version francaise."""
    if _courante == "fr":
        return defaut
    return VEHICULES_EN.get(nom_vehicule, {}).get(champ, defaut)


# =============================================================================
# INTERFACE
# =============================================================================

UI = {
    "fr": {
        # --- Navigation ---
        "accueil": "← Accueil",
        "retour_liste": "← Retour à la liste",
        "ouvrir_analyse": "Ouvrir l'analyse",
        "voir_detail": "Voir le détail",
        "onglet_explorer": "Explorer",
        "onglet_classement": "Classement",
        "onglet_comparer": "Comparer",
        "region_couverte": "Région couverte : {region}",

        # --- Accueil : hero ---
        "hero_titre": "Trois usages.<br><em>Trois analyses distinctes.</em>",
        "hero_intro": "La rentabilité d'un véhicule dépend de l'usage auquel il "
                      "est destiné. L'outil évalue {n} modèles sur {annees} "
                      "années-modèles selon trois cadres d'analyse, chacun avec "
                      "ses propres critères et pondérations.",
        "premier_classement": "Premier au classement",

        # --- Accueil : les trois cadres ---
        "mode_individuel": "Acquisition personnelle",
        "mode_turo": "Mise en location",
        "mode_flip": "Revente à court terme",
        "cadre_individuel": "Détention longue, de cinq à dix ans. L'analyse porte "
                            "sur le coût réel de possession : dépréciation, "
                            "entretien, assurance et énergie.",
        "cadre_turo": "Revenu récurrent par location entre particuliers. L'analyse "
                      "porte sur le tarif journalier, l'exposition au vol et la "
                      "marge nette.",
        "cadre_flip": "Détention brève, de un à douze mois. L'analyse porte sur "
                      "l'écart de négociation, la vitesse de revente et la "
                      "fiscalité applicable.",
        "resume_individuel": "Tu gardes le véhicule 5-10 ans et tu le conduis.",
        "resume_turo": "Tu le loues et tu encaisses un revenu récurrent.",
        "resume_flip": "Tu l'achètes sous-évalué et tu le revends vite.",

        # --- Accueil : chiffres ---
        "stat_modeles": "Modèles analysés",
        "stat_combinaisons": "Combinaisons modèle-année",
        "stat_champs": "Champs documentés",
        "stat_saison": "En haute saison ({mois})",
        "stat_simulees": "Données simulées",

        # --- Accueil : sections ---
        "cap_eyebrow": "Capacités",
        "cap_titre": "Ce que l'outil calcule",
        "cap_chapeau": "Au-delà du classement, quatre traitements que les fiches "
                       "techniques et les comparateurs généralistes ne produisent pas.",
        "cap1_titre": "Analyse année par année",
        "cap1_texte": "Le prix d'acquisition décroît plus rapidement que le tarif "
                      "de location. L'outil calcule les onze années de chaque "
                      "modèle et identifie celle où l'écart entre les deux courbes "
                      "est le plus favorable.",
        "cap2_titre": "Saisonnalité de la demande",
        "cap2_texte": "La demande locative suit un calendrier propre à chaque "
                      "profil de véhicule. L'indicateur affiché se recalcule selon "
                      "le mois en cours, sans intervention.",
        "cap3_titre": "Cadre fiscal et réglementaire",
        "cap3_texte": "Taxes de vente, déduction pour amortissement, seuils "
                      "d'assujettissement et plans de protection des plateformes "
                      "sont intégrés aux projections plutôt que renvoyés en note.",
        "cap4_titre": "Traçabilité des données",
        "cap4_texte": "Chaque valeur porte son niveau de confiance : documentée, "
                      "convertie ou estimée. Aucune donnée n'est simulée, y compris "
                      "lorsqu'une source publique fait défaut.",
        "src_eyebrow": "Provenance",
        "src_titre": "Sources et méthode",
        "src_chapeau": "Chaque donnée porte son niveau de confiance, visible dans "
                       "la fiche de chaque véhicule. Les poids attribués à chaque "
                       "critère et leur justification sont documentés et contestables.",
        "couv_eyebrow": "Couverture",
        "couv_titre": "Une région à la fois",
        "couv_chapeau": "Les règles de taxes, d'immatriculation et d'assurance "
                        "changent d'une province à l'autre : chaque région demande "
                        "donc sa propre base de données. {region} est la première "
                        "couverte. Le code sépare les données, les calculs et "
                        "l'affichage, ce qui permet d'en ajouter une sans rien "
                        "réécrire.",
        "faq_eyebrow": "Questions fréquentes",
        "faq_titre": "Ce que les gens demandent en premier",
        "faq_chapeau": "Sans jargon. Si une réponse reste floue, c'est un défaut "
                       "de l'outil, pas du lecteur.",
        "pied": "Les poids donnés à chaque critère viennent d'une analyse de la "
                "documentation source, pas d'un calcul statistique. Avec {n} "
                "modèles et aucun résultat réel mesuré, un calcul statistique "
                "donnerait une fausse impression de précision. L'outil sert à "
                "comparer et à écarter des options, pas à prédire un montant exact.",

        # --- Barre laterale ---
        "filtres": "Filtres",
        "carrosserie": "Carrosserie",
        "carburant": "Carburant",
        "awd_seulement": "Traction intégrale seulement",
        "budget_max": "Budget maximum",
        "hypotheses": "Hypothèses de calcul",
        "plan_turo": "Plan de protection Turo",
        "jours_mois": "Jours loués par mois",
        "km_location": "km par location",
        "mois_detention": "Mois de détention",
        "rabais_achat": "Rabais à l'achat",
        "km_annee": "km par année",
        "releves": "Relevés de marché",
        "releves_charges": "{n} relevé(s)",
        "utiliser_score": "Utiliser dans le score",
        "aucun_releve": "Aucun relevé. L'app n'utilise que la saisonnalité "
                        "documentée, sans rien inventer.",
        "creer_releves": "Créer le fichier de relevés",
        "note_turo_api": "Turo n'a pas d'API publique et interdit l'extraction "
                         "automatisée. Le relevé manuel est la seule voie légitime.",

        # --- Liste ---
        "compte_vehicules": "{visibles} véhicule(s) sur {total}, classés par score. "
                            "Clique n'importe où sur une carte pour l'ouvrir. "
                            "Survole la pastille de saison pour savoir pourquoi "
                            "elle pointe dans ce sens.",
        "prix": "Prix",
        "location": "Location",
        "risque_vol_court": "Risque de vol",
        "meilleure_annee": "Meilleure année",
        "sous_titre_tableau": "{n} modèles · {annees} années chacun · Consumer "
                              "Reports 2026, Canadian Black Book 2026, Équité "
                              "Association, GAA, SAAQ, Turo",
        "en_saison": "{n} modèles en saison<br>haute ou montante",

        # --- Fiche vehicule ---
        "onglet_apercu": "Vue d'ensemble",
        "onglet_annees": "Quelle année acheter",
        "onglet_finances": "Finances",
        "onglet_donnees": "Données et sources",
        "alerte": "Alerte",
        "points_forts": "Points forts",
        "points_faibles": "Points faibles",
        "origine_score": "D'où vient le score",
        "aide_score": "Chaque barre colorée montre les points réellement obtenus. "
                      "La barre pâle derrière indique le maximum atteignable pour "
                      "ce critère compte tenu de sa pondération. L'écart entre les "
                      "deux, c'est ce que le véhicule perd.",
        "sur": "sur",
        "places": "places",

        # --- Donnees et sources ---
        "d_prix": "Prix d'acquisition",
        "d_tarif": "Tarif Turo",
        "d_fiabilite": "Fiabilité",
        "d_retention": "Valeur à la revente",
        "d_vol": "Risque de vol",
        "d_entretien": "Entretien annuel",
        "d_conso": "Consommation",
        "d_saison": "Saison de pointe",
        "electrique": "Électrique",
        "vols_an": "{n} vols/an",
        "neuf": "(neuf)",
        "badge_sourced": "sourcé",
        "badge_converti": "converti",
        "badge_estime": "estimé",
        "saison_ete_long": "Été — juin à septembre",
        "saison_hiver_long": "Hiver — décembre à mars",
        "saison_stable_long": "Stable toute l'année",

        # --- Annees ---
        "intro_annees_individuel": "L'année la moins chère à POSSÉDER n'est pas la "
                                   "moins chère à acheter. Un véhicule récent coûte "
                                   "cher en dépréciation, un vieux coûte cher en "
                                   "entretien. L'optimum est entre les deux.",
        "intro_annees_turo": "Le prix d'achat s'effondre avec l'âge, mais le tarif "
                             "de location baisse beaucoup plus lentement : un "
                             "locataire ne paie pas le double parce que la voiture "
                             "a deux ans de moins. C'est cet écart de vitesse qui "
                             "crée une année optimale.",
        "intro_annees_flip": "Les vieilles années offrent plus d'écart de prix donc "
                             "plus de marge, mais leur remise en état coûte plus "
                             "cher et la TVQ reste calculée sur la valeur estimative.",
        "meilleure_annee_titre": "Meilleure année à acheter : {annee}",
        "detail_annee_turo": " Elle coûte {prix} % moins cher que l'année {ref}, "
                             "mais ne se loue que {tarif} % moins cher — "
                             "{t1} $/jour contre {t2} $/jour.",
        "legende_annees": "Barres grises = prix d'achat (échelle de gauche). Barre "
                          "verte = meilleure année. Ligne bleue = {indicateur} "
                          "(échelle de droite).",
        "col_annee": "Année", "col_age": "Âge", "col_prix": "Prix estimé",
        "col_entretien": "Entretien/an", "col_tarif": "Tarif/jour",
        "col_benefice": "Bénéfice net/an", "col_rendement": "Rendement %",
        "col_profit": "Profit/opération", "col_rendement_an": "Rendement annualisé %",
        "col_depreciation": "Dépréciation/an", "col_cout_total": "Coût total/an",
        "ind_rendement": "Rendement sur capital (%)",
        "ind_rendement_annualise": "Rendement annualisé (%)",
        "ind_cout": "Coût annuel de possession ($)",
        "prix_obtenus": "<b>Comment ces prix sont obtenus</b> — la courbe de "
                        "dépréciation donne seulement la FORME de la chute (−20 % "
                        "la première année, puis de moins en moins). Cette forme "
                        "est ensuite recalée sur la fourchette réelle du rapport : "
                        "l'année la plus ancienne vaut exactement {min} et la plus "
                        "récente {max}. <b>Aucun prix n'est inventé</b> : une "
                        "fourchette documentée est répartie sur onze années.",

        # --- Finances ---
        "prix_achat_retenu": "Prix d'achat retenu",
        "cout_total_annuel": "Coût total annuel",
        "par_mois": "Par mois",
        "par_km": "Par kilomètre",
        "aide_cout_total": "Dépréciation + entretien + assurance + énergie.",
        "aide_par_km": "Coût total divisé par le kilométrage annuel.",
        "note_estimations": "La dépréciation est calculée à partir de la note de "
                            "valeur à la revente, et l'assurance à partir d'une "
                            "formule d'estimation. Ce sont des estimations, pas de "
                            "vraies soumissions.",
        "tarif_journalier": "Tarif journalier",
        "revenu_brut": "Revenu brut annuel",
        "benefice_net": "Bénéfice net",
        "marge_pct": "{n} % de marge",
        "rendement_capital": "Rendement sur capital",
        "retour_invest": "Retour sur investissement",
        "ans": "{n} ans", "jamais": "jamais",
        "aide_revenu_brut": "Tarif journalier × jours loués, avant toute charge.",
        "aide_benefice": "Après commission Turo, entretien, assurance commerciale, "
                         "dépréciation et nettoyage.",
        "aide_rendement": "Bénéfice net divisé par le prix d'achat. À comparer au "
                          "rendement d'un placement.",
        "aide_retour": "Années pour récupérer le capital investi.",
        "seuil_rentabilite": "<b>Seuil de rentabilité : {jours} jours par année</b> "
                             "({mois} par mois). Ton hypothèse : {actuel} jours.",
        "avert_tps": "Revenus bruts de {montant} : au-delà de {seuil}, l'inscription "
                     "aux fichiers TPS/TVQ devient obligatoire.",
        "avert_plafond": "Valeur au-dessus du plafond de couverture Turo de {seuil}.",
        "fiscal_titre": "Traitement fiscal — déduction pour amortissement",
        "plafond_cout": "Plafond de coût", "taux_1re": "Taux 1re année",
        "deduction_1re": "Déduction 1re année",
        "avert_amortissement": "{montant} du prix dépassent le plafond et ne "
                               "pourront JAMAIS être amortis.",
        "note_arc": "Turo déclare les revenus des hôtes à l'ARC depuis 2024. La "
                    "déduction s'applique au prorata du kilométrage locatif.",
        "intro_flip": "On part de la valeur de marché d'UN exemplaire précis, puis "
                      "on achète en dessous grâce à la négociation. Le profit vient "
                      "de l'écart de négociation — pas de l'écart entre une 2016 de "
                      "base et une 2024 haut de gamme, qui ne sont pas la même voiture.",
        "valeur_marche": "Valeur de marché de l'exemplaire visé",
        "profit_operation": "Profit par opération",
        "capital_immobilise": "Argent bloqué",
        "rendement_operation": "Rendement par opération",
        "rendement_annualise": "Rendement annualisé",
        "pct_revente": "{n} % du prix de revente",
        "rotations": "{n} rotations/an",
        "aide_capital": "Achat + TVQ + remise à neuf. C'est l'argent réellement "
                        "bloqué pendant l'opération.",
        "aide_annualise": "Rendement par opération multiplié par le nombre de "
                          "rotations possibles dans l'année.",
        "detail_flip": "Achat à {achat} · revente à {revente} (valeur de marché "
                       "moins {decote} pour vendre vite) · rabais négocié {rabais}, "
                       "ajustable dans la barre latérale",
        "op_viable": "Opération viable", "op_perdante": "Opération perdante",
        "seuil_flip": "<b>{etat}</b> — il faut négocier au moins <b>{seuil}</b> "
                      "sous la valeur de marché, soit {montant}, pour couvrir les "
                      "{frais} de frais fixes. Ton hypothèse : {rabais}.",
        "piege_tvq": "**Piège fiscal SAAQ — le facteur qui tue la plupart des "
                     "flips** : tu paies la TVQ sur {base} (valeur estimative du "
                     "Guide Hebdo) alors que tu n'as déboursé que {paye}. Ton "
                     "rabais de {rabais} te coûte quand même {surtaxe} de taxe sur "
                     "de l'argent jamais dépensé.",
        "note_saaq": "Depuis le 1er janvier 2025, la TVQ entre particuliers se "
                     "calcule sur la valeur estimative du Guide Hebdo, sauf si le "
                     "prix payé est supérieur, pour tout véhicule de 14 ans ou "
                     "moins. Ce modèle suppose un flip entre PARTICULIERS : un "
                     "commerçant licencié ne paie pas la TVQ sur son inventaire.",

        # --- Classement / comparaison ---
        "col_vehicule": "Véhicule", "col_score": "Score", "col_saison": "Saison",
        "col_carrosserie": "Carrosserie", "col_prix_median": "Prix médian",
        "col_tarif_jour": "Tarif/jour", "col_fiabilite": "Fiabilité",
        "col_retention": "Revente", "col_vol": "Vol", "col_entretien_an": "Entretien",
        "vol_pire": "Vol (10 = pire)",
        "prix_contre_score": "#### Prix d'acquisition contre score",
        "legende_bulles": "Taille des bulles = tarif journalier. En haut à gauche : "
                          "les meilleurs rapports qualité-prix.",
        "vehicules_comparer": "Véhicules à comparer",
        "choisir_deux": "Choisis au moins deux véhicules.",
        "comparaison_chiffree": "#### Comparaison chiffrée",
        "c_critere": "Critère", "c_rang": "Rang",
        "c_prix_median": "Prix médian ($)", "c_tarif_median": "Tarif médian ($/jour)",
        "c_fiabilite": "Fiabilité /10", "c_retention": "Revente /10",
        "c_vol": "Risque de vol /10", "c_entretien": "Entretien ($/an)",
        "c_places": "Places", "c_dispersion": "Écart de prix (%)",
        "c_liquidite": "Vitesse de revente /10",
        "c_saison": "Part de l'année exploitable",
        "c_meilleure_annee": "Meilleure année à acheter",
        "c_prix_annee": "Prix de cette année ($)",
        "titre_benefice": "#### Bénéfice net annuel",
        "titre_profit": "#### Profit annualisé",
        "titre_cout": "#### Coût de possession annuel",
        "par_annee": "$ par année", "par_operation": "$ par opération",
        "poste": "Poste", "montant": "Montant", "points_sur_100": "points sur 100",
        "obtenu": "Obtenu", "maximum": "Maximum", "critere": "Critère",

        # --- Indice de fiabilite (rappels NHTSA) ---
        "fiab_methode": "Indice CarFlipper — rappels de sécurité",
        "fiab_intro": "Calculé à partir des rappels de sécurité déposés auprès de "
                      "la NHTSA (agence américaine, donnée publique). Il mesure des "
                      "<b>défauts de conception</b> reconnus par le constructeur — "
                      "pas la satisfaction des propriétaires. Un véhicule peut donc "
                      "obtenir une note différente d'une note Consumer Reports pour "
                      "le même modèle : les deux ne mesurent pas la même chose.",
        "fiab_provisoire": "Historique limité à {n} année(s) : note provisoire.",
        "fiab_total": "{n} rappels sur {annees} années",
        "fiab_urgent": "Rappels urgents (arrêt de conduite ou risque d'incendie)",
        "fiab_critique": "Rappels sur systèmes critiques (moteur, freins, direction…)",
        "fiab_securite": "Rappels de sécurité passive (coussins gonflables, ceintures…)",
        "fiab_autre": "Autres rappels (carrosserie, éclairage, étiquetage…)",
        "fiab_aucun_historique": "Aucun historique de rappels disponible pour ce "
                                 "modèle : note reprise de la conversion Consumer "
                                 "Reports d'origine, en attendant les données.",

        # --- Mentions legales ---
        "legal_titre": "Avertissement",
        "legal_texte": "CarFlipper est un <b>outil de comparaison</b>, pas un "
                       "conseil financier, fiscal ou juridique. Les projections "
                       "reposent en partie sur des formules d'estimation et sur "
                       "des données de marché générales : elles ne tiennent pas "
                       "compte de l'état réel d'un véhicule précis, de son "
                       "historique d'entretien ni de ses accidents. Aucun résultat "
                       "affiché ne constitue une garantie de rendement. Avant tout "
                       "engagement financier, faites inspecter le véhicule, "
                       "obtenez un rapport d'historique et demandez de vraies "
                       "soumissions d'assurance. Les règles fiscales citées "
                       "peuvent changer : validez-les auprès de Revenu Québec, de "
                       "l'ARC et de la SAAQ.",
        "legal_sources": "Données : Consumer Reports · Canadian Black Book · "
                         "Équité Association · GAA · SAAQ · Revenu Québec · ARC · "
                         "Turo. Marques citées à titre de source; aucune "
                         "affiliation.",
        "legal_maj": "Données de référence {annee} · dernière mise à jour du "
                     "moteur : {mois} {annee}",
    },

    "en": {
        # --- Navigation ---
        "accueil": "← Home",
        "retour_liste": "← Back to list",
        "ouvrir_analyse": "Open analysis",
        "voir_detail": "View details",
        "onglet_explorer": "Explore",
        "onglet_classement": "Rankings",
        "onglet_comparer": "Compare",
        "region_couverte": "Region covered: {region}",

        # --- Landing: hero ---
        "hero_titre": "Three uses.<br><em>Three distinct analyses.</em>",
        "hero_intro": "A vehicle's profitability depends entirely on what you "
                      "intend to do with it. This tool evaluates {n} models across "
                      "{annees} model years using three analytical frameworks, each "
                      "with its own criteria and weightings.",
        "premier_classement": "Top ranked",

        # --- Landing: three frameworks ---
        "mode_individuel": "Personal ownership",
        "mode_turo": "Rental income",
        "mode_flip": "Short-term resale",
        "cadre_individuel": "Long ownership, five to ten years. The analysis covers "
                            "the true cost of ownership: depreciation, maintenance, "
                            "insurance and fuel.",
        "cadre_turo": "Recurring income through peer-to-peer rental. The analysis "
                      "covers the daily rate, theft exposure and net margin.",
        "cadre_flip": "Brief ownership, one to twelve months. The analysis covers "
                      "the negotiation spread, resale speed and applicable taxes.",
        "resume_individuel": "You keep the vehicle 5-10 years and drive it.",
        "resume_turo": "You rent it out and collect recurring income.",
        "resume_flip": "You buy it below market and resell it quickly.",

        # --- Landing: figures ---
        "stat_modeles": "Models analyzed",
        "stat_combinaisons": "Model-year combinations",
        "stat_champs": "Documented fields",
        "stat_saison": "In peak season ({mois})",
        "stat_simulees": "Simulated data points",

        # --- Landing: sections ---
        "cap_eyebrow": "Capabilities",
        "cap_titre": "What the tool calculates",
        "cap_chapeau": "Beyond the ranking, four calculations that spec sheets and "
                       "general comparison sites do not produce.",
        "cap1_titre": "Year-by-year analysis",
        "cap1_texte": "Purchase price falls faster than the rental rate. The tool "
                      "computes all eleven model years and identifies the one where "
                      "the gap between the two curves is most favourable.",
        "cap2_titre": "Seasonal demand",
        "cap2_texte": "Rental demand follows a calendar specific to each vehicle "
                      "profile. The indicator recalculates itself based on the "
                      "current month, with no input required.",
        "cap3_titre": "Tax and regulatory framework",
        "cap3_texte": "Sales taxes, capital cost allowance, registration thresholds "
                      "and platform protection plans are built into the projections "
                      "rather than relegated to a footnote.",
        "cap4_titre": "Data traceability",
        "cap4_texte": "Every value carries its confidence level: documented, "
                      "converted or estimated. Nothing is simulated, including where "
                      "no public source exists.",
        "src_eyebrow": "Provenance",
        "src_titre": "Sources and method",
        "src_chapeau": "Every data point carries its confidence level, visible on "
                       "each vehicle's page. The weight assigned to each criterion "
                       "and its justification are documented and open to challenge.",
        "couv_eyebrow": "Coverage",
        "couv_titre": "One region at a time",
        "couv_chapeau": "Tax, registration and insurance rules differ from one "
                        "province to the next, so each region requires its own "
                        "database. {region} is the first covered. The code separates "
                        "data, calculations and display, which makes adding a region "
                        "possible without rewriting anything.",
        "faq_eyebrow": "Frequently asked",
        "faq_titre": "What people ask first",
        "faq_chapeau": "No jargon. If an answer stays unclear, that is a flaw in "
                       "the tool, not in the reader.",
        "pied": "The weight given to each criterion comes from an analysis of the "
                "source documentation, not from a statistical fit. With {n} models "
                "and no measured real-world outcomes, a statistical fit would create "
                "a false impression of precision. The tool is built to compare and "
                "rule out options, not to predict an exact figure.",

        # --- Sidebar ---
        "filtres": "Filters",
        "carrosserie": "Body type",
        "carburant": "Fuel",
        "awd_seulement": "All-wheel drive only",
        "budget_max": "Maximum budget",
        "hypotheses": "Assumptions",
        "plan_turo": "Turo protection plan",
        "jours_mois": "Days rented per month",
        "km_location": "km per rental",
        "mois_detention": "Months held",
        "rabais_achat": "Discount negotiated",
        "km_annee": "km per year",
        "releves": "Market observations",
        "releves_charges": "{n} observation(s)",
        "utiliser_score": "Use in score",
        "aucun_releve": "No observations. The app uses only documented seasonality, "
                        "inventing nothing.",
        "creer_releves": "Create observations file",
        "note_turo_api": "Turo has no public API and prohibits automated scraping. "
                         "Manual observation is the only legitimate route.",

        # --- List ---
        "compte_vehicules": "{visibles} of {total} vehicles, ranked by score. Click "
                            "anywhere on a card to open it. Hover the season badge "
                            "to see why it points that way.",
        "prix": "Price",
        "location": "Rental",
        "risque_vol_court": "Theft risk",
        "meilleure_annee": "Best year",
        "sous_titre_tableau": "{n} models · {annees} years each · Consumer Reports "
                              "2026, Canadian Black Book 2026, Équité Association, "
                              "GAA, SAAQ, Turo",
        "en_saison": "{n} models in peak<br>or rising season",

        # --- Vehicle page ---
        "onglet_apercu": "Overview",
        "onglet_annees": "Which year to buy",
        "onglet_finances": "Financials",
        "onglet_donnees": "Data and sources",
        "alerte": "Warning",
        "points_forts": "Strengths",
        "points_faibles": "Weaknesses",
        "origine_score": "Where the score comes from",
        "aide_score": "Each coloured bar shows the points actually earned. The pale "
                      "bar behind it shows the maximum reachable for that criterion "
                      "given its weighting. The gap between the two is what the "
                      "vehicle loses.",
        "sur": "of",
        "places": "seats",

        # --- Data and sources ---
        "d_prix": "Purchase price",
        "d_tarif": "Turo rate",
        "d_fiabilite": "Reliability",
        "d_retention": "Resale value",
        "d_vol": "Theft risk",
        "d_entretien": "Annual maintenance",
        "d_conso": "Fuel consumption",
        "d_saison": "Peak season",
        "electrique": "Electric",
        "vols_an": "{n} thefts/year",
        "neuf": "(when new)",
        "badge_sourced": "sourced",
        "badge_converti": "converted",
        "badge_estime": "estimated",
        "saison_ete_long": "Summer — June to September",
        "saison_hiver_long": "Winter — December to March",
        "saison_stable_long": "Steady year-round",

        # --- Years ---
        "intro_annees_individuel": "The cheapest year to OWN is not the cheapest to "
                                   "buy. A recent vehicle is expensive in "
                                   "depreciation; an old one is expensive in "
                                   "maintenance. The optimum sits between the two.",
        "intro_annees_turo": "Purchase price collapses with age, but the rental rate "
                             "falls far more slowly: a renter will not pay double "
                             "because the car is two years newer. That difference in "
                             "slope is what creates an optimal year.",
        "intro_annees_flip": "Older years show wider price spreads and therefore more "
                             "room to negotiate, but reconditioning costs more and "
                             "the sales tax is still computed on the appraised value.",
        "meilleure_annee_titre": "Best year to buy: {annee}",
        "detail_annee_turo": " It costs {prix} % less than the {ref} model year but "
                             "rents for only {tarif} % less — ${t1}/day versus "
                             "${t2}/day.",
        "legende_annees": "Grey bars = purchase price (left axis). Green bar = best "
                          "year. Blue line = {indicateur} (right axis).",
        "col_annee": "Year", "col_age": "Age", "col_prix": "Est. price",
        "col_entretien": "Maintenance/yr", "col_tarif": "Rate/day",
        "col_benefice": "Net profit/yr", "col_rendement": "Return %",
        "col_profit": "Profit/deal", "col_rendement_an": "Annualized return %",
        "col_depreciation": "Depreciation/yr", "col_cout_total": "Total cost/yr",
        "ind_rendement": "Return on capital (%)",
        "ind_rendement_annualise": "Annualized return (%)",
        "ind_cout": "Annual cost of ownership ($)",
        "prix_obtenus": "<b>How these prices are derived</b> — the depreciation "
                        "curve provides only the SHAPE of the decline (−20 % in year "
                        "one, then progressively less). That shape is then anchored "
                        "to the real range from the research: the oldest year is "
                        "worth exactly {min} and the newest {max}. <b>No price is "
                        "invented</b>: a documented range is distributed across "
                        "eleven years.",

        # --- Financials ---
        "prix_achat_retenu": "Purchase price used",
        "cout_total_annuel": "Total annual cost",
        "par_mois": "Per month",
        "par_km": "Per kilometre",
        "aide_cout_total": "Depreciation + maintenance + insurance + fuel.",
        "aide_par_km": "Total cost divided by annual mileage.",
        "note_estimations": "Depreciation is derived from the resale value rating, "
                            "and insurance from an estimation formula. These are "
                            "estimates, not real quotes.",
        "tarif_journalier": "Daily rate",
        "revenu_brut": "Gross annual revenue",
        "benefice_net": "Net profit",
        "marge_pct": "{n} % margin",
        "rendement_capital": "Return on capital",
        "retour_invest": "Payback period",
        "ans": "{n} years", "jamais": "never",
        "aide_revenu_brut": "Daily rate × days rented, before any expense.",
        "aide_benefice": "After Turo commission, maintenance, commercial insurance, "
                         "depreciation and cleaning.",
        "aide_rendement": "Net profit divided by purchase price. Compare it to the "
                          "return on an investment.",
        "aide_retour": "Years needed to recover the capital invested.",
        "seuil_rentabilite": "<b>Break-even: {jours} days per year</b> ({mois} per "
                             "month). Your assumption: {actuel} days.",
        "avert_tps": "Gross revenue of {montant}: above {seuil}, GST/QST "
                     "registration becomes mandatory.",
        "avert_plafond": "Value above Turo's coverage cap of {seuil}.",
        "fiscal_titre": "Tax treatment — capital cost allowance",
        "plafond_cout": "Cost ceiling", "taux_1re": "Year-one rate",
        "deduction_1re": "Year-one deduction",
        "avert_amortissement": "{montant} of the price exceeds the ceiling and can "
                               "NEVER be depreciated.",
        "note_arc": "Turo has reported host income to the CRA since 2024. The "
                    "deduction applies pro rata to rental mileage.",
        "intro_flip": "We start from the market value of ONE specific vehicle, then "
                      "buy below it through negotiation. The profit comes from the "
                      "negotiation spread — not from the gap between a base 2016 and "
                      "a loaded 2024, which are not the same car.",
        "valeur_marche": "Market value of the target vehicle",
        "profit_operation": "Profit per deal",
        "capital_immobilise": "Cash tied up",
        "rendement_operation": "Return per deal",
        "rendement_annualise": "Annualized return",
        "pct_revente": "{n} % of resale price",
        "rotations": "{n} deals/year",
        "aide_capital": "Purchase + sales tax + reconditioning. This is the cash "
                        "actually locked up during the deal.",
        "aide_annualise": "Return per deal multiplied by the number of deals "
                          "possible in a year.",
        "detail_flip": "Buy at {achat} · resell at {revente} (market value less "
                       "{decote} for a fast sale) · negotiated discount {rabais}, "
                       "adjustable in the sidebar",
        "op_viable": "Deal works", "op_perdante": "Deal loses money",
        "seuil_flip": "<b>{etat}</b> — you must negotiate at least <b>{seuil}</b> "
                      "below market value, that is {montant}, to cover {frais} in "
                      "fixed costs. Your assumption: {rabais}.",
        "piege_tvq": "**QST trap — the factor that kills most flips**: you pay sales "
                     "tax on {base} (the appraised value from the Guide Hebdo) even "
                     "though you only paid {paye}. Your {rabais} discount still "
                     "costs you {surtaxe} in tax on money you never spent.",
        "note_saaq": "Since January 1, 2025, QST on a private sale is computed on "
                     "the appraised value from the Guide Hebdo unless the price paid "
                     "is higher, for any vehicle 14 years old or less. This model "
                     "assumes a PRIVATE flip: a licensed dealer pays no QST on "
                     "inventory.",

        # --- Rankings / comparison ---
        "col_vehicule": "Vehicle", "col_score": "Score", "col_saison": "Season",
        "col_carrosserie": "Body type", "col_prix_median": "Median price",
        "col_tarif_jour": "Rate/day", "col_fiabilite": "Reliability",
        "col_retention": "Resale", "col_vol": "Theft", "col_entretien_an": "Maintenance",
        "vol_pire": "Theft (10 = worst)",
        "prix_contre_score": "#### Purchase price versus score",
        "legende_bulles": "Bubble size = daily rate. Top left: the best value for "
                          "money.",
        "vehicules_comparer": "Vehicles to compare",
        "choisir_deux": "Pick at least two vehicles.",
        "comparaison_chiffree": "#### Side-by-side figures",
        "c_critere": "Criterion", "c_rang": "Rank",
        "c_prix_median": "Median price ($)", "c_tarif_median": "Median rate ($/day)",
        "c_fiabilite": "Reliability /10", "c_retention": "Resale /10",
        "c_vol": "Theft risk /10", "c_entretien": "Maintenance ($/yr)",
        "c_places": "Seats", "c_dispersion": "Price spread (%)",
        "c_liquidite": "Resale speed /10",
        "c_saison": "Usable share of the year",
        "c_meilleure_annee": "Best year to buy",
        "c_prix_annee": "Price that year ($)",
        "titre_benefice": "#### Net annual profit",
        "titre_profit": "#### Annualized profit",
        "titre_cout": "#### Annual cost of ownership",
        "par_annee": "$ per year", "par_operation": "$ per deal",
        "poste": "Item", "montant": "Amount", "points_sur_100": "points out of 100",
        "obtenu": "Earned", "maximum": "Maximum", "critere": "Criterion",

        # --- Reliability index (NHTSA recalls) ---
        "fiab_methode": "CarFlipper index — safety recalls",
        "fiab_intro": "Calculated from safety recalls filed with the NHTSA (a U.S. "
                      "government agency, public data). It measures manufacturer-"
                      "acknowledged <b>design defects</b> — not owner satisfaction. "
                      "A vehicle can therefore score differently here than on a "
                      "Consumer Reports rating for the same model: the two measure "
                      "different things.",
        "fiab_provisoire": "History limited to {n} year(s): provisional rating.",
        "fiab_total": "{n} recalls over {annees} years",
        "fiab_urgent": "Urgent recalls (stop driving or fire risk)",
        "fiab_critique": "Recalls on critical systems (engine, brakes, steering…)",
        "fiab_securite": "Passive safety recalls (airbags, seat belts…)",
        "fiab_autre": "Other recalls (body, lighting, labeling…)",
        "fiab_aucun_historique": "No recall history available for this model: rating "
                                 "falls back to the original Consumer Reports "
                                 "conversion pending real data.",

        # --- Legal ---
        "legal_titre": "Disclaimer",
        "legal_texte": "CarFlipper is a <b>comparison tool</b>, not financial, tax "
                       "or legal advice. Projections rest partly on estimation "
                       "formulas and on general market data: they do not account "
                       "for the actual condition of a specific vehicle, its "
                       "service history or its accident record. No figure shown "
                       "constitutes a guarantee of return. Before committing money, "
                       "have the vehicle inspected, obtain a history report and "
                       "request real insurance quotes. The tax rules cited may "
                       "change: verify them with Revenu Québec, the CRA and the "
                       "SAAQ.",
        "legal_sources": "Data: Consumer Reports · Canadian Black Book · Équité "
                         "Association · GAA · SAAQ · Revenu Québec · CRA · Turo. "
                         "Trademarks cited as sources only; no affiliation.",
        "legal_maj": "Reference data {annee} · engine last updated {mois} {annee}",
    },
}


# =============================================================================
# CRITERES DE SCORE
# =============================================================================

CRITERES = {
    "fr": {
        "fiabilite": "Fiabilité", "retention_valeur": "Valeur à la revente",
        "cout_entretien": "Coût d'entretien", "risque_vol": "Risque de vol",
        "revenu": "Revenu de location", "marge": "Écart de prix sur le marché",
        "liquidite": "Vitesse de revente", "cout_remise_en_etat": "Coût de remise à neuf",
        "capital_requis": "Argent à sortir au départ",
        "risque_detention": "Risque pendant la garde",
    },
    "en": {
        "fiabilite": "Reliability", "retention_valeur": "Resale value",
        "cout_entretien": "Maintenance cost", "risque_vol": "Theft risk",
        "revenu": "Rental income", "marge": "Market price spread",
        "liquidite": "Resale speed", "cout_remise_en_etat": "Reconditioning cost",
        "capital_requis": "Upfront cash required",
        "risque_detention": "Risk while held",
    },
}


def critere(cle):
    return CRITERES.get(_courante, CRITERES["fr"]).get(cle, cle)


JUSTIFICATIONS = {
    "fr": {
        "individuel": {
            "fiabilite": "Facteur le plus déterminant de la satisfaction à long terme. Sur 5 à 10 ans, une panne majeure efface tous les autres avantages.",
            "retention_valeur": "Écart énorme entre Toyota (1er CBB) et BMW (jusqu'à 60 % de perte). C'est le plus gros coût invisible.",
            "cout_entretien": "Traité séparément de la fiabilité : des véhicules fiables peuvent coûter cher à entretenir (Subaru, Lexus, Porsche).",
            "risque_vol": "Au Québec, impact direct sur la prime d'assurance et risque de perte totale. Le RAV4 se fait voler 2 080 fois par an.",
        },
        "turo": {
            "revenu": "Objectif direct de l'activité. Écart de 1 à 10 entre une Sentra (40 $/j) et une Corvette (400 $/j).",
            "risque_vol": "Un vol = perte de l'actif ET du flux de revenus. Quasi éliminatoire pour Tundra, Ram, F-150, Acura.",
            "cout_entretien": "Attaque directement la marge nette, amplifié par le kilométrage locatif supérieur.",
            "fiabilite": "Une panne immobilise le véhicule : chaque jour d'atelier est un jour sans revenu.",
            "retention_valeur": "Compte pour la revente finale, mais secondaire face au flux de revenu immédiat.",
        },
        "flip": {
            "marge": "Écart entre le prix le plus bas et le plus haut du modèle sur le marché. ATTENTION : ce n'est PAS ton profit — cet écart compare une 2016 de base à une 2024 haut de gamme, pas deux prix pour la même voiture. C'est un indicateur d'occasions : quand les prix partent dans tous les sens, c'est qu'il y a des vendeurs qui bradent sans le savoir.",
            "liquidite": "Ton argent est bloqué tant que la voiture n'est pas vendue. Un modèle populaire part en quelques jours, un modèle rare peut traîner des mois.",
            "cout_remise_en_etat": "Chaque dollar de réparation avant la revente sort directement de ton profit.",
            "capital_requis": "Avec la même somme de départ, une voiture moins chère permet de faire plus d'allers-retours dans l'année.",
            "risque_detention": "Vol, dégât ou panne pendant que tu gardes la voiture : la perte est totale, et aucun revenu ne vient l'amortir.",
        },
    },
    "en": {
        "individuel": {
            "fiabilite": "The single strongest driver of long-term satisfaction. Over 5 to 10 years, one major failure wipes out every other advantage.",
            "retention_valeur": "Enormous gap between Toyota (CBB first place) and BMW (up to 60 % lost). This is the largest invisible cost.",
            "cout_entretien": "Treated separately from reliability: reliable vehicles can still be expensive to service (Subaru, Lexus, Porsche).",
            "risque_vol": "In Quebec this directly drives the insurance premium and the risk of total loss. The RAV4 is stolen 2,080 times a year.",
        },
        "turo": {
            "revenu": "The direct purpose of the activity. A tenfold gap separates a Sentra ($40/day) from a Corvette ($400/day).",
            "risque_vol": "A theft costs you the asset AND the income stream. Close to disqualifying for the Tundra, Ram, F-150 and Acura.",
            "cout_entretien": "Hits net margin directly, amplified by the higher mileage rentals generate.",
            "fiabilite": "A breakdown takes the vehicle off the road: every day in the shop is a day without income.",
            "retention_valeur": "Matters for the eventual sale, but secondary to immediate cash flow.",
        },
        "flip": {
            "marge": "The gap between the lowest and highest market price for the model. WARNING: this is NOT your profit — that gap compares a base 2016 to a loaded 2024, not two prices for the same car. It signals opportunity: when prices scatter, some sellers are underpricing without realising it.",
            "liquidite": "Your money is locked up until the car sells. A popular model moves in days; a rare one can sit for months.",
            "cout_remise_en_etat": "Every dollar spent on repairs before resale comes straight out of your profit.",
            "capital_requis": "With the same starting cash, a cheaper car lets you complete more deals per year.",
            "risque_detention": "Theft, damage or breakdown while you hold the car: the loss is total, with no income to offset it.",
        },
    },
}


def justification(mode, cle):
    table = JUSTIFICATIONS.get(_courante, JUSTIFICATIONS["fr"])
    return table.get(mode, {}).get(cle, "")


# =============================================================================
# SAISONS
# =============================================================================

MOIS = {
    "fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
           "août", "septembre", "octobre", "novembre", "décembre"],
    "en": ["January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"],
}


def mois_nom(numero):
    return MOIS.get(_courante, MOIS["fr"])[numero - 1]


NIVEAUX_SAISON = {
    "fr": {"pic": "Haute saison", "hausse": "En montée", "stable": "Stable",
           "baisse": "Basse saison", "creux": "Creux"},
    "en": {"pic": "Peak season", "hausse": "Rising", "stable": "Steady",
           "baisse": "Low season", "creux": "Trough"},
}


def niveau_saison(cle):
    return NIVEAUX_SAISON.get(_courante, NIVEAUX_SAISON["fr"]).get(cle, cle)


RAISONS_SAISON = {
    "fr": {
        "ete": {
            "pic": "Pleine saison touristique : le rapport documente des taux d'occupation exceptionnels pour les décapotables et sportives, avec des tarifs atteignant 400 $/jour sur les modèles exotiques.",
            "hausse": "Début ou fin de la saison de plaisance : la demande monte mais n'a pas encore atteint son sommet.",
            "stable": "Période de transition : la demande touristique retombe sans être encore au plus bas.",
            "baisse": "La saison de conduite plaisir est terminée. Les locataires se tournent vers des véhicules utilisables au quotidien.",
            "creux": "Un véhicule à propulsion arrière ou décapotable est quasi inlouable pendant l'hiver québécois. Rentabilité concentrée sur environ cinq mois par année.",
        },
        "hiver": {
            "pic": "Cœur de l'hiver : le rapport indique que la demande se concentre de manière disproportionnée sur les VUS et la traction intégrale. Pneus d'hiver de qualité indispensables.",
            "hausse": "Début ou fin de saison froide : les locataires anticipent les conditions hivernales.",
            "stable": "Demande normale : un VUS reste polyvalent hors saison.",
            "baisse": "Hors saison pour l'argument traction intégrale, mais le véhicule reste louable pour son espace et sa polyvalence.",
            "creux": "Demande au plus bas.",
        },
        "toute_annee": {
            "stable": "Demande stable toute l'année. Ni pic ni creux marqué : c'est un avantage pour la prévisibilité des revenus.",
        },
    },
    "en": {
        "ete": {
            "pic": "Peak tourist season: the research documents exceptional occupancy for convertibles and sports cars, with rates reaching $400/day on exotic models.",
            "hausse": "Start or end of the pleasure-driving season: demand is climbing but has not peaked.",
            "stable": "Transition period: tourist demand is easing without having bottomed out.",
            "baisse": "The pleasure-driving season is over. Renters shift toward vehicles usable every day.",
            "creux": "A rear-wheel-drive or convertible vehicle is close to unrentable through a Quebec winter. Profitability is concentrated in roughly five months a year.",
        },
        "hiver": {
            "pic": "Deep winter: the research shows demand concentrating disproportionately on SUVs and all-wheel drive. Quality winter tires are essential.",
            "hausse": "Start or end of the cold season: renters are anticipating winter conditions.",
            "stable": "Normal demand: an SUV stays versatile out of season.",
            "baisse": "Out of season for the all-wheel-drive argument, but the vehicle still rents on space and versatility.",
            "creux": "Demand at its lowest.",
        },
        "toute_annee": {
            "stable": "Steady demand all year. No pronounced peak or trough, which is an advantage for predictable income.",
        },
    },
}


def raison_saison(saison, niveau):
    table = RAISONS_SAISON.get(_courante, RAISONS_SAISON["fr"])
    defaut = table["toute_annee"]["stable"]
    return table.get(saison, {}).get(niveau) or defaut


SIGNAL_TEXTES = {
    "fr": {
        "en_mois": "{niveau} en {mois}",
        "ton_releve": "Ton relevé : {tarif} $/jour",
        "reference": "Référence du rapport : {min}-{max} $/jour",
        "ecart": "Écart : {ecart}",
        "annonces": "Annonces vues : {n}",
        "releve_du": "Relevé du {date}",
        "aucun_releve": "Aucun relevé pour ce modèle. Ajoute-le dans "
                        "observations_turo.json pour comparer au marché réel.",
    },
    "en": {
        "en_mois": "{niveau} in {mois}",
        "ton_releve": "Your observation: ${tarif}/day",
        "reference": "Research reference: ${min}-{max}/day",
        "ecart": "Gap: {ecart}",
        "annonces": "Listings seen: {n}",
        "releve_du": "Observed {date}",
        "aucun_releve": "No observation for this model. Add it to "
                        "observations_turo.json to compare against the real market.",
    },
}


def signal_texte(cle, **valeurs):
    table = SIGNAL_TEXTES.get(_courante, SIGNAL_TEXTES["fr"])
    return table.get(cle, cle).format(**valeurs)


# =============================================================================
# TERMES DE LA BASE DE DONNEES
# =============================================================================

TERMES_EN = {
    # Carrosseries
    "VUS compact": "Compact SUV", "VUS sous-compact": "Subcompact SUV",
    "VUS intermédiaire": "Midsize SUV", "VUS intermediaire": "Midsize SUV",
    "VUS de luxe": "Luxury SUV", "VUS électrique": "Electric SUV",
    "VUS electrique": "Electric SUV", "VUS décapotable": "Convertible SUV",
    "VUS decapotable": "Convertible SUV",
    "VUS hybride rechargeable": "Plug-in hybrid SUV",
    "Berline compacte": "Compact sedan", "Berline intermédiaire": "Midsize sedan",
    "Berline intermediaire": "Midsize sedan", "Berline de luxe": "Luxury sedan",
    "Berline électrique": "Electric sedan", "Berline electrique": "Electric sedan",
    "Berline hybride": "Hybrid sedan", "Berline/Hayon": "Sedan/Hatchback",
    "Camionnette pleine grandeur": "Full-size pickup",
    "Fourgonnette": "Minivan", "Familiale de luxe": "Luxury wagon",
    "Sportive de luxe": "Luxury sports car",
    "Sportive/decapotable": "Sports car/Convertible",
    "Sportive/décapotable": "Sports car/Convertible",
    # Carburants
    "Essence": "Gasoline", "Hybride": "Hybrid", "Électrique": "Electric",
    "Electrique": "Electric", "Essence/Hybride": "Gasoline/Hybrid",
    "Essence/PHEV": "Gasoline/PHEV", "Essence/Hybride/PHEV": "Gasoline/Hybrid/PHEV",
    "Hybride/PHEV": "Hybrid/PHEV", "Essence/Électrique": "Gasoline/Electric",
    "Essence/Electrique": "Gasoline/Electric", "PHEV": "PHEV",
    # Transmissions
    "Automatique": "Automatic", "Automatique (CVT)": "Automatic (CVT)",
    "Automatique (e-CVT)": "Automatic (e-CVT)", "Automatique (PDK)": "Automatic (PDK)",
    "Automatique (DCT)": "Automatic (DCT)",
    "Automatique 8 rapports": "8-speed automatic",
    "Automatique 10 rapports": "10-speed automatic",
    "Automatique/Manuelle": "Automatic/Manual",
    # Tractions
    "4RM": "4WD", "FWD": "FWD", "AWD": "AWD", "RWD": "RWD",
    "FWD/AWD": "FWD/AWD", "RWD/AWD": "RWD/AWD",
    # Niveaux de score
    "Excellent": "Excellent", "Bon": "Good", "Moyen": "Average",
    "Mauvais": "Poor", "Terrible": "Very poor",
}


# =============================================================================
# CONTENU DES VEHICULES EN ANGLAIS
# =============================================================================
# Seuls les champs redactionnels sont traduits : les nombres, eux, sont
# universels et restent dans donnees_voitures.py.

VEHICULES_EN = {
    "Toyota RAV4": {
        "points_forts": [
            "Ranked first in the CBB 2026 residual value awards",
            "Hybrid AWD: sedan-level fuel use with winter capability",
            "Excellent Consumer Reports reliability",
        ],
        "points_faibles": [
            "2,080 thefts per year: the MOST STOLEN vehicle in Canada",
            "Higher insurance premium, redundant anti-theft required",
            "Affected by the high-voltage cable defect (Cablegate)",
        ],
        "alerte": "Theft: number one target in Canada (2,080/year). Cablegate: warranty extended to 10 years following a class action.",
        "notes": "Cablegate covered by extended warranty (8 years/160,000 km, up to 10 years unlimited on some models). Out-of-warranty repair: $5,500-$7,500.",
        "fiabilite_source": "Excellent (CR 2026)",
        "retention_source": "Exceptional — 1st, CBB 2026",
        "vol_source": "Extreme — 1st in Canada (Équité)",
    },
    "Honda CR-V": {
        "points_forts": ["Roomiest cabin in the compact segment",
                         "High mechanical reliability",
                         "Reasonable maintenance ($600/year)"],
        "points_faibles": ["1,911 thefts per year: 3rd in Canada",
                           "Higher fuel use than the hybrid RAV4"],
        "alerte": "Theft: 3rd in Canada (1,911/year).",
        "notes": "Oil dilution issue resolved by a software update.",
        "fiabilite_source": "Very good (CR 2026)",
        "retention_source": "Very good (CBB 2026)",
        "vol_source": "Extreme — 3rd in Canada (Équité)",
    },
    "Honda Civic": {
        "points_forts": ["Among the lowest maintenance costs in the database ($450/year)",
                         "Selected for the Leo car-share fleet (market validation)",
                         "Strong rental demand: students and young professionals"],
        "points_faibles": ["5th most stolen vehicle in Canada",
                           "Rate capped at $45-60/day"],
        "alerte": "Theft: 5th in Canada.",
        "notes": "Chosen by Leo, Montreal's new car-share service, for its initial 600-vehicle fleet.",
        "fiabilite_source": "Excellent (CR 2026)",
        "retention_source": "Good — 3rd, CBB 2026",
        "vol_source": "High — 5th in Canada (Équité)",
    },
    "Toyota Corolla": {
        "points_forts": ["Lowest maintenance cost in the entire database ($400/year)",
                         "5.0 L/100 km: the lowest of any gasoline model here",
                         "1st in CBB 2026 residual value",
                         "Far less stolen than Toyota's SUVs"],
        "points_faibles": ["Rate capped: crowded economy rental market",
                           "No differentiation against dozens of other Corollas on Turo"],
        "alerte": None,
        "notes": "Toyota named CBB best overall brand for a 5th consecutive year (cars) and 4th (trucks/SUVs).",
        "fiabilite_source": "76/100 (CR 2026)",
        "retention_source": "Excellent — 1st, CBB 2026",
        "vol_source": "Moderate (GAA)",
    },
    "Tesla Model 3": {
        "points_forts": ["$80-110/day for near-zero energy cost (Hydro-Québec rates)",
                         "One of the least stolen vehicles in the database",
                         "Brake pads can last 160,000 km"],
        "points_faibles": ["Depreciation: the two sources contradict each other (see note)",
                           "Brake rotors rust from underuse of friction braking",
                           "Limited repair network: longer downtime"],
        "alerte": "Brakes: annual caliper cleaning and lubrication is mandatory in Quebec (road salt), otherwise $400-800 per axle.",
        "notes": "SOURCES DISAGREE on resale: CBB 2026 calls it 'moderate' while the initial research described extreme depreciation driven by new-car price cuts. Rated 4 (between the two) pending resolution.",
        "fiabilite_source": "Good (CR 2026)",
        "retention_source": "CONFLICT: 'moderate' (CBB 2026) vs 'extreme depreciation' (initial research)",
        "vol_source": "Low (Équité)",
    },
    "Toyota Highlander": {
        "points_forts": ["81/100 CR: one of the best reliability scores in the research",
                         "8 seats plus AWD: a rare and highly sought winter combination",
                         "High rate ($100-130/day) for 6.9 L/100 km"],
        "points_faibles": ["8th most stolen vehicle in Canada",
                           "Affected by Cablegate (AWD hybrid 2020-2024)"],
        "alerte": "Cablegate: 2020-2024 hybrid models affected. Annual inspection of the HV connector is essential.",
        "notes": "Price and maintenance estimated: the research did not quantify them for this model.",
        "fiabilite_source": "81/100 hybrid (CR 2026)",
        "retention_source": "Very good — 2nd, CBB 2026",
        "vol_source": "High — 8th in Canada (Équité)",
    },
    "Subaru Crosstrek": {
        "points_forts": ["Almost never stolen: a major advantage in Quebec",
                         "2nd in CBB 2026 residual value, just behind the RAV4",
                         "Symmetrical AWD: the benchmark for ski trips and the Laurentians"],
        "points_faibles": ["Synthetic oil changes every 6,000-8,000 km instead of 10,000-12,000",
                           "Maintenance 15-20 % above the segment average"],
        "alerte": None,
        "notes": "FB-series boxer engine: the historic head gasket problem (EJ engines) is largely resolved, but oil consumption requires shorter service intervals.",
        "fiabilite_source": "78/100 (CR 2026)",
        "retention_source": "Excellent — 2nd, CBB 2026",
        "vol_source": "Low (Équité)",
    },
    "Hyundai Elantra": {
        "points_forts": ["Lowest entry price in the sedan segment",
                         "Long manufacturer warranty from Hyundai"],
        "points_faibles": ["Reliability and resale both rated average",
                           "Lowest rate in the database alongside the Sentra: very thin margin"],
        "alerte": None,
        "notes": "Price and maintenance estimated.",
        "fiabilite_source": "Average (CR 2026)",
        "retention_source": "Average (CBB 2026)",
        "vol_source": "Moderate (GAA)",
    },
    "Dodge Ram 1500": {
        "points_forts": ["High rate ($100-140/day), steady demand (job sites, moving)",
                         "Accessible entry price used"],
        "points_faibles": ["2,018 thefts per year: 2nd in Canada",
                           "Reliability rated poor by Consumer Reports",
                           "13.5 L/100 km: highly exposed to fuel prices"],
        "alerte": "Theft: 2nd in Canada (2,018/year) AND poor reliability. The worst combination in the database.",
        "notes": "Price and maintenance estimated.",
        "fiabilite_source": "Poor (CR 2026)",
        "retention_source": "Good (CBB 2026)",
        "vol_source": "Extreme — 2nd in Canada (Équité)",
    },
    "Ford F-150": {
        "points_forts": ["$110-150/day: one of the best rates outside luxury",
                         "Parts and service available everywhere in Quebec"],
        "points_faibles": ["10R80 transmission: valve body leaks, premature clutch hub wear",
                           "$5,000-8,000 repair out of warranty",
                           "1,833 thefts per year: 4th in Canada",
                           "14.5 L/100 km: the worst fuel economy in the database"],
        "alerte": "10R80 transmission: documented chronic defect. Risk of a $5,000-8,000 bill out of warranty.",
        "notes": "Excellent residual value despite the mechanical problems.",
        "fiabilite_source": "Average (CR 2026)",
        "retention_source": "Good (CBB 2026)",
        "vol_source": "Extreme — 4th in Canada (Équité)",
    },
    "Toyota Tundra": {
        "points_forts": ["$120-160/day, 2nd best rate outside luxury",
                         "1st in CBB 2026 residual value"],
        "points_faibles": ["Highest theft FREQUENCY in Quebec (2022-2024 model years)",
                           "$55,000-85,000 purchase price: enormous capital tied up",
                           "Commercial insurance may be refused or prohibitive"],
        "alerte": "MAXIMUM THEFT ALERT. The GAA's 'frequency' measures the share of insured units that disappear: it is the worst possible indicator, worse than a high raw count.",
        "notes": "2022-2023 twin-turbo V6 engine problem resolved under warranty.",
        "fiabilite_source": "74/100 (Tacoma comparison, CR 2026)",
        "retention_source": "Excellent — 1st, CBB 2026",
        "vol_source": "Extreme — highest FREQUENCY in Quebec, 2022-2024 (GAA)",
    },
    "Nissan Sentra": {
        "points_forts": ["Very low purchase and maintenance costs", "Almost never stolen"],
        "points_faibles": ["$40-50/day: the lowest rate in the entire database",
                           "Average resale value"],
        "alerte": None,
        "notes": "Price and maintenance estimated.",
        "fiabilite_source": "Good (CR 2026)",
        "retention_source": "Average (CBB 2026)",
        "vol_source": "Low (Équité)",
    },
    "Jeep Wrangler (4xe)": {
        "points_forts": ["Exceptional summer occupancy (convertible segment)",
                         "4xe version: eligible for CCA class 54 ($61,000 ceiling)"],
        "points_faibles": ["6th most stolen vehicle in Canada",
                           "Highly seasonal demand: pronounced winter trough",
                           "Average reliability, high maintenance"],
        "alerte": "Strongly seasonal demand: profitability concentrated between June and September.",
        "notes": "Price and maintenance estimated.",
        "fiabilite_source": "Average (CR 2026)",
        "retention_source": "Good (CBB 2026)",
        "vol_source": "High — 6th in Canada (Équité)",
    },
    "Toyota Sienna": {
        "points_forts": ["Turo demand far exceeds supply (7-8 seat families)",
                         "6.8 L/100 km with 8 seats: unmatched in its category",
                         "1st in CBB 2026 residual value plus excellent reliability",
                         "Only moderate theft risk, unlike other Toyotas"],
        "points_faibles": ["$45,000-70,000 purchase price: significant capital tied up",
                           "Affected by Cablegate (2021-2024 hybrid)"],
        "alerte": "Cablegate: 2021-2024 model years affected.",
        "notes": "The best rate-to-risk ratio in the database for rental use.",
        "fiabilite_source": "Excellent (CR 2026)",
        "retention_source": "Exceptional — 1st, CBB 2026",
        "vol_source": "Moderate (GAA)",
    },
    "Subaru Impreza": {
        "points_forts": ["BEST reliability in the research: 80/100, 1st in the CR 2026 ranking",
                         "Standard AWD at a compact sedan price",
                         "Almost never stolen"],
        "points_faibles": ["Rate limited to $45-60/day despite AWD",
                           "Short service intervals like all boxer engines"],
        "alerte": None,
        "notes": "Price and maintenance estimated. The best reliability-to-theft-risk balance in the database.",
        "fiabilite_source": "80/100 — 1st in the CR 2026 ranking",
        "retention_source": "Very good (CBB 2026)",
        "vol_source": "Low (Équité)",
    },
    "Chevrolet Trax": {
        "points_forts": ["1st in its segment for CBB 2026 residual value",
                         "Rarely stolen, low maintenance, contained entry price"],
        "points_faibles": ["No AWD version: a real handicap in the Quebec winter market"],
        "alerte": None,
        "notes": "The only front-wheel-drive model near the top of the ranking: penalised on winter demand.",
        "fiabilite_source": "Good (CR 2026)",
        "retention_source": "Excellent — 1st in segment, CBB 2026",
        "vol_source": "Low (Équité)",
    },
    "Lexus NX": {
        "points_forts": ["$110-150/day with only moderate theft risk",
                         "450h+ version: CCA class 54 ($61,000 ceiling)",
                         "Reliable luxury without German maintenance costs"],
        "points_faibles": ["Minimum renter age 25 (Turo luxury class)",
                           "Affected by Cablegate (350h and 450h+)"],
        "alerte": "Cablegate: NX 350h and NX 450h+ affected. Minimum renter age 25 on Turo.",
        "notes": "Price and maintenance estimated. Best rate-to-risk ratio in the luxury segment.",
        "fiabilite_source": "71/100 (CR 2026)",
        "retention_source": "Excellent — 2nd PHEV, CBB 2026",
        "vol_source": "Moderate (GAA)",
    },
    "Toyota Grand Highlander": {
        "points_forts": ["$130-160/day: 3rd best rate in the database excluding sports cars",
                         "8 seats plus AWD plus hybrid, with only moderate theft risk"],
        "points_faibles": ["$45,000-70,000 purchase price",
                           "Recent model: limited reliability history"],
        "alerte": None,
        "notes": "Price and maintenance estimated.",
        "fiabilite_source": "73/100 (CR 2026)",
        "retention_source": "Very good — 3rd, CBB 2026",
        "vol_source": "Moderate (GAA)",
    },
    "Porsche Macan": {
        "points_forts": ["$150-220/day: 2nd highest rate in the database",
                         "The only European luxury brand escaping heavy depreciation",
                         "Four CBB 2026 residual value awards"],
        "points_faibles": ["Estimated $2,200/year maintenance: the highest in the database",
                           "Minimum renter age 30 (super luxury): a very small pool",
                           "$45,000-100,000 of capital tied up"],
        "alerte": "Turo super luxury class: renters aged 30 and over only.",
        "notes": "Price and maintenance estimated. The research identifies Porsche as the only viable exception in European luxury.",
        "fiabilite_source": "Good (CR 2026)",
        "retention_source": "Excellent — 1st, Porsche took four CBB 2026 awards",
        "vol_source": "Moderate (GAA)",
    },
    "Hyundai Kona (EV)": {
        "points_forts": ["CBB 2026 award for best mainstream electric SUV",
                         "Negligible energy cost, no oil changes",
                         "Almost never stolen",
                         "CCA class 54: $61,000 ceiling instead of $39,000"],
        "points_faibles": ["Range reduced by Quebec cold",
                           "History of 2019-2020 battery recalls (resolved)"],
        "alerte": None,
        "notes": "Resale rating revised upward (6 to 9) following the CBB 2026 best-EV award.",
        "fiabilite_source": "Good (CR 2026)",
        "retention_source": "Excellent — 1st electric SUV/truck, CBB 2026",
        "vol_source": "Low (Équité)",
    },
    "Chevrolet Equinox EV": {
        "points_forts": ["$70-90/day with EV operating costs",
                         "2nd EV in CBB 2026 residual value", "CCA class 54"],
        "points_faibles": ["RELIABILITY UNKNOWN: model too recent for any track record",
                           "J.D. Power 2026: 204 problems per 100 vehicles, mostly software and screens"],
        "alerte": "Reliability not established: no track record for this model. The rating of 6 is a cautious placeholder, not a measurement.",
        "notes": "Price and maintenance estimated.",
        "fiabilite_source": "UNCERTAIN — model too recent (CR 2026)",
        "retention_source": "Very good — 2nd EV, CBB 2026",
        "vol_source": "Low (Équité)",
    },
    "Volvo V60": {
        "points_forts": ["$120-160/day WITH low theft risk: a rare combination",
                         "1st in CBB 2026 residual value", "AWD, suited to winter"],
        "points_faibles": ["Estimated $1,300/year maintenance (European parts)",
                           "Minimum renter age 25 (luxury class)"],
        "alerte": None,
        "notes": "Price and maintenance estimated. An interesting profile: luxury rates without luxury theft risk.",
        "fiabilite_source": "Good (CR 2026)",
        "retention_source": "Exceptional — 1st, CBB 2026",
        "vol_source": "Low (Équité)",
    },
    "Honda Accord": {
        "points_forts": ["$60-80/day, above the Civic for comparable maintenance",
                         "Good reliability and good resale value"],
        "points_faibles": ["High theft risk", "Front-wheel drive only: less winter demand"],
        "alerte": None,
        "notes": "Price and maintenance estimated.",
        "fiabilite_source": "74/100 (CR 2026)",
        "retention_source": "Very good (CBB 2026)",
        "vol_source": "High (Équité)",
    },
    "Lexus RX": {
        "points_forts": ["$130-180/day: 3rd highest rate in the database",
                         "Excellent reliability for a luxury vehicle"],
        "points_faibles": ["10th most stolen vehicle in Canada",
                           "Minimum renter age 25-30: reduced pool",
                           "Affected by Cablegate (350h and 450h+)"],
        "alerte": "Theft: 10th in Canada, historically heavily targeted in Montreal. Cablegate: RX 350h and 450h+ affected.",
        "notes": "High rate but exposed to theft risk.",
        "fiabilite_source": "Excellent (CR 2026)",
        "retention_source": "Very good — 2nd PHEV, CBB 2026",
        "vol_source": "High — 10th in Canada (Équité)",
    },
    "Toyota Prius": {
        "points_forts": ["4.5 L/100 km: the lowest consumption in the entire database",
                         "$60-80/day, clearly above the Corolla for comparable costs",
                         "ESCAPES Cablegate: different hybrid architecture",
                         "1st in CBB 2026 plus excellent reliability"],
        "points_faibles": ["Utilitarian image, less desirable than an SUV to some renters"],
        "alerte": None,
        "notes": "The research explicitly names it as a safe economic foundation. The only Toyota hybrid unaffected by Cablegate.",
        "fiabilite_source": "Excellent (CR 2026)",
        "retention_source": "Excellent — 1st, CBB 2026",
        "vol_source": "Moderate (GAA)",
    },
    "Chevrolet Corvette": {
        "points_forts": ["$250-400/day: BY FAR the highest rate in the database",
                         "1st in CBB 2026 residual value despite the sports segment",
                         "Rarely stolen"],
        "points_faibles": ["Demand concentrated June to September: highly seasonal profitability",
                           "Turo super luxury class: renters aged 30 and over",
                           "$60,000-120,000 of capital tied up, only 2 seats"],
        "alerte": "Profitability concentrated in four months. Super luxury class: renters aged 30 and over.",
        "notes": "Price and maintenance estimated.",
        "fiabilite_source": "Good (CR 2026)",
        "retention_source": "Excellent — 1st, CBB 2026",
        "vol_source": "Low (Équité)",
    },
    "Kia Sorento PHEV": {
        "points_forts": ["1st in CBB 2026 residual value",
                         "7 seats plus AWD plus PHEV: CCA class 54 ($61,000 ceiling)",
                         "The research names PHEVs the most strategic long-term investment"],
        "points_faibles": ["Moderate theft risk",
                           "PHEV mechanical complexity: more points of failure"],
        "alerte": None,
        "notes": "Price and maintenance estimated. PHEVs ease renters' range anxiety while offering zero-emission tax advantages.",
        "fiabilite_source": "Good (CR 2026)",
        "retention_source": "Excellent — 1st, CBB 2026",
        "vol_source": "Moderate (GAA)",
    },
    "Ford Mustang": {
        "points_forts": ["$120-180/day in summer for an accessible used entry price",
                         "Rarely stolen"],
        "points_faibles": ["Demand close to zero from November to April (RWD plus convertible)",
                           "Manual version sharply reduces the renter pool",
                           "Average reliability"],
        "alerte": "RWD plus convertible: close to unrentable in a Quebec winter. Profitability over four to five months.",
        "notes": "Price and maintenance estimated. The manual transmission reduces the pool of eligible renters.",
        "fiabilite_source": "Average (CR 2026)",
        "retention_source": "Good (CBB 2026)",
        "vol_source": "Low (Équité)",
    },
    "BMW Serie 3": {
        "points_forts": ["$100-140/day: a surprisingly high rate",
                         "Accessible used entry price (precisely because of the depreciation)"],
        "points_faibles": ["Explicitly identified as an ASSET TO AVOID for rental",
                           "Expensive failures: ABS pumps, driveshafts, coolant leaks",
                           "Lowest reliability AND resale value in the entire database",
                           "Loses up to 60 % of its value"],
        "alerte": "The research ranks it among the vehicles to AVOID for rental. $2,000/year maintenance, the worst in the database.",
        "notes": "A textbook case: a high daily rate does not compensate for a broken cost structure.",
        "fiabilite_source": "Poor (CR 2026)",
        "retention_source": "Poor (CBB 2026)",
        "vol_source": "Moderate (GAA)",
    },
    "Acura TLX": {
        "points_forts": ["Honda engineering with premium finish and standard AWD",
                         "$80-110/day"],
        "points_faibles": ["Extreme theft FREQUENCY in Quebec (along with the RDX)",
                           "Disappointing resale value for a semi-luxury vehicle"],
        "alerte": "The GAA places the TLX and RDX among the highest theft FREQUENCIES in Quebec. Practically unusable commercially.",
        "notes": "A good vehicle on paper, destroyed by a single variable: theft.",
        "fiabilite_source": "Good (CR 2026)",
        "retention_source": "Average (CBB 2026)",
        "vol_source": "Extreme — highest FREQUENCY in Quebec with the RDX (GAA)",
    },
    "Mazda Mazda 3": {
        "points_forts": ["Almost never stolen",
                         "Premium cabin justifying a higher rate than a Civic or Corolla",
                         "Lowest purchase price in the database"],
        "points_faibles": ["Absent from the top 30 rental vehicles: demand unverified",
                           "Narrow rear seats"],
        "alerte": None,
        "notes": "Does NOT appear in the top 30 rental list. Retained because the first research round remains valid, but its actual rental demand is undocumented.",
        "fiabilite_source": "Very good (initial research)",
        "retention_source": "Good (initial research)",
        "vol_source": "Low (initial research)",
    },
}
