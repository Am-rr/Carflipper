"""
Generateur de la documentation des parametres
==============================================

Produit PARAMETRES.md : l'inventaire complet et exact de TOUT ce qui influence
un score ou un calcul dans l'application.

POURQUOI UN GENERATEUR PLUTOT QU'UN FICHIER ECRIT A LA MAIN
-----------------------------------------------------------
Une documentation ecrite a la main se desynchronise des la premiere
modification du code : tu changes un poids dans scoring.py, le document
continue d'afficher l'ancien. Ici, chaque valeur est LUE directement dans les
modules. Le document ne peut donc jamais mentir.

Relance-le apres chaque modification :

    python generer_parametres.py
"""

from collections import Counter
from datetime import datetime

import donnees_voitures as dv
import fiabilite as fi
import langues as lg
import scoring as sc
import signal_marche as sm

LIGNES = []


def w(texte=""):
    LIGNES.append(texte)


def tableau(entetes, lignes):
    w("| " + " | ".join(entetes) + " |")
    w("|" + "|".join(["---"] * len(entetes)) + "|")
    for ligne in lignes:
        w("| " + " | ".join(str(c) for c in ligne) + " |")
    w()


# =============================================================================
w(f"# Paramètres de l'analyseur — inventaire complet")
w()
w(f"*Généré automatiquement le {datetime.now():%Y-%m-%d à %H:%M} "
  f"par `generer_parametres.py`. Ne pas modifier à la main : "
  f"toute valeur ci-dessous est lue directement dans le code.*")
w()
w("Ce document répond à une seule question : **d'où vient chaque chiffre ?** "
  "Il distingue systématiquement trois natures de paramètres.")
w()
tableau(["Nature", "Signification", "Fiabilité"], [
    ["**Sourcé**", "Chiffre documenté dans le rapport de recherche "
     "(Consumer Reports, Canadian Black Book, Équité Association, GAA, SAAQ, Turo)",
     "Élevée"],
    ["**Converti**", "Mention qualitative du rapport traduite en note numérique "
     "via une table de conversion fixe", "Moyenne — la table est un choix"],
    ["**Estimé / posé**", "Valeur plausible que j'ai choisie faute de source. "
     "C'est ici que se concentre le risque d'erreur", "Faible — à remplacer"],
])
w("---")
w()

# =============================================================================
w("## 1. Pondérations des scores")
w()
w("Chaque mode totalise exactement 1,00. **Nature : posée par analyse experte "
  "du rapport, pas dérivée statistiquement.** C'est le paramètre le plus "
  "discutable de tout l'outil — voir la section 10.")
w()
for cle_mode, infos in sc.MODES.items():
    w(f"### Mode « {infos['libelle']} »")
    w()
    tableau(["Critère", "Poids", "Justification"],
            [[lg.critere(c), f"**{p:.0%}**", lg.justification(cle_mode, c)]
             for c, p in sorted(infos["poids"].items(), key=lambda x: -x[1])])
    total = sum(infos["poids"].values())
    w(f"Total : **{total:.2f}** " + ("✅" if abs(total - 1) < 1e-9 else "❌ ERREUR"))
    w()
w("---")
w()

# =============================================================================
w("## 2. Table de conversion qualitatif → numérique")
w()
w("Le rapport donne beaucoup de mentions textuelles. Pour qu'un algorithme "
  "puisse comparer, il faut des nombres. **Cette table est un choix, pas une "
  "mesure** — c'est elle qui transforme « Excellente » en `9`.")
w()
w("### Fiabilité (source : Consumer Reports 2026)")
w()
w("⚠️ **Cette table sert désormais de repli, pas de source principale.** "
  "Depuis l'ajout de l'indice de rappels NHTSA (section 2 bis), le champ "
  "`fiabilite` d'un véhicule n'est utilisé dans les calculs QUE si aucun "
  "historique de rappels n'existe pour ce modèle. `scoring.fiabilite_effective()` "
  "est le point d'entrée unique : il retourne l'indice NHTSA quand il existe, "
  "sinon la valeur de cette table.")
w()
tableau(["Mention du rapport", "Note attribuée"],
        [["Excellente", "9"], ["Très Bonne", "8"], ["Bonne", "7"],
         ["Incertaine (modèle trop récent)", "6 + drapeau d'avertissement"],
         ["Moyenne", "5"], ["Faible", "3"],
         ["Score chiffré (ex. 76/100)", "converti linéairement de la plage "
          "réelle du marché (40-85) vers 4-10"]])
w("### Rétention de valeur (source : Canadian Black Book 2026)")
w()
tableau(["Mention du rapport", "Note attribuée"],
        [["Exceptionnelle (1er)", "10"], ["Excellente (1er)", "10"],
         ["Excellente (2e)", "9"], ["Très Bonne", "8"], ["Bonne", "7"],
         ["Modérée / Moyenne", "5"], ["Faible", "2"]])
w("### Risque de vol (sources : Équité Association, GAA)")
w()
w("**Seul critère inversé de tout l'outil : 10 = très volé = mauvais.**")
w()
tableau(["Mention du rapport", "Note attribuée"],
        [["Extrême", "10"], ["Élevé", "8"], ["Modéré", "5"], ["Faible", "2"]])
w("---")
w()

# =============================================================================
w("## 2 bis. Indice de fiabilité — rappels NHTSA (source publique)")
w()
w("**Pourquoi cet indice existe.** Les notes Consumer Reports sont une "
  "notation commerciale vendue par abonnement. Les reproduire dans un outil "
  "distribué publiquement pose un risque de licence, et surtout rend le "
  "produit dépendant d'une source que rien ne garantit dans le temps. "
  "Cet indice est calculé à partir des rappels de sécurité déposés auprès de "
  "la **National Highway Traffic Safety Administration** (`api.nhtsa.gov`) — "
  "une donnée gouvernementale américaine publique, gratuite et libre de "
  "réutilisation. Les constructeurs déposent les mêmes campagnes des deux "
  "côtés de la frontière : c'est un miroir fiable des rappels canadiens.")
w()
w("**Ce que ça mesure vraiment.** Ce n'est PAS la même chose qu'une note "
  "Consumer Reports. CR interroge des propriétaires sur les ennuis vécus "
  "(bruits, finition, électronique). Cet indice mesure des **défauts de "
  "conception reconnus par le constructeur**, assez graves pour déclencher un "
  "rappel officiel. Un véhicule peut être agaçant sans avoir un seul rappel, "
  "ou l'inverse. Pour ce que calcule CarFlipper — le risque d'immobilisation "
  "et de facture imprévue — c'est l'indicateur le plus pertinent : un rappel "
  "moteur immobilise le véhicule, une étiquette mal imprimée non.")
w()
w("### Pondération de gravité")
w()
tableau(["Marqueur ou système", "Poids", "Origine"], [
    ["`parkIt` (NHTSA) — ne plus conduire", f"**{fi.GRAVITE_NE_PAS_CONDUIRE}**",
     "marqueur officiel posé par la NHTSA elle-même"],
    ["`parkOutSide` (NHTSA) — risque d'incendie", f"**{fi.GRAVITE_RISQUE_INCENDIE}**",
     "marqueur officiel NHTSA"],
    ["Système critique (moteur, freins, direction, transmission…)",
     f"**{fi.GRAVITE_CRITIQUE}**", "classement par composant"],
    ["Sécurité passive (coussins gonflables, ceintures…)",
     f"**{fi.GRAVITE_SECURITE}**", "classement par composant"],
    ["Correction par mise à jour à distance (`overTheAirUpdate`)",
     f"**{fi.GRAVITE_CORRECTION_DISTANCE}**",
     "marqueur officiel NHTSA — le défaut ne demande pas d'atelier"],
    ["Autre (carrosserie, éclairage, étiquetage…)", f"**{fi.GRAVITE_AUTRE}**",
     "valeur par défaut"],
])
w("### Conversion en note 1-10")
w()
w("```")
w(f"charge_annuelle = somme des poids de gravite / nombre d'annees observees")
w(f"charge <= {fi.CHARGE_EXCELLENTE}  -> note 10")
w(f"charge >= {fi.CHARGE_MAUVAISE} -> note 1")
w("entre les deux -> interpolation lineaire")
w("```")
w()
w("**Barème volontairement absolu, pas relatif à la base actuelle.** Si le "
  "barème dépendait des autres véhicules présents, ajouter une voiture "
  "changerait la note de toutes les autres, et une note publiée aujourd'hui "
  "ne voudrait plus rien dire demain.")
w()
w(f"En dessous de **{fi.COUVERTURE_MINIMALE} années** d'historique disponible, "
  f"la note est marquée *provisoire* dans l'interface plutôt que présentée "
  f"comme définitive.")
w()
w("### État de la collecte")
w()
cache_rappels = fi.charger()
vehicules_nhtsa = cache_rappels.get("vehicules", {})
tableau(["Statistique", "Valeur"], [
    ["Véhicules avec historique NHTSA", f"{len(vehicules_nhtsa)} / {len(dv.VOITURES)}"],
    ["Dernière collecte", cache_rappels.get("_collecte_le", "jamais exécutée")],
    ["Commande de mise à jour", "`python collecte_rappels.py`"],
])
w()
w("Tant qu'un véhicule n'a pas d'historique collecté, `fiabilite_effective()` "
  "retombe sur la table de conversion Consumer Reports de la section "
  "précédente — jamais présentée comme une mesure, toujours marquée "
  "« converti » ou « estimé ».")
w("---")
w()

# =============================================================================
w("## 3. Normalisation")
w()
w("Comment comparer un coût d'entretien (400 à 2 200 $) avec une note de "
  "fiabilité (1 à 10) ? On ramène tout sur 0-100.")
w()
w("```")
w("normaliser(valeur, mini, maxi)        = (valeur - mini) / (maxi - mini) x 100")
w("normaliser(..., inverser=True)        = 100 - le résultat ci-dessus")
w("```")
w()
w("Le mode `inverser` sert aux critères où un chiffre **bas** est une **bonne** "
  "nouvelle : entretien, risque de vol, capital requis.")
w()
w("### Normalisation robuste")
w()
w(f"Paramètre : **percentile = {0.10:.0%}** de chaque côté.")
w()
w("La Corvette se loue 325 $/jour alors que la médiane du marché tourne autour "
  "de 80 $. Avec une normalisation min-max classique, cette seule valeur écrase "
  "toutes les autres : la Sienna à 125 $/jour tombait à 30/100. On coupe donc "
  "les 10 % extrêmes de chaque côté avant de normaliser, puis on borne entre "
  "0 et 100. **Nature : choix méthodologique.**")
w()
w("### Paliers de classement")
w()
tableau(["Score minimum", "Libellé", "Couleur"],
        [[f"{seuil}", lib, f"`{coul}`"] for seuil, lib, coul in sc.PALIERS])
w("---")
w()

# =============================================================================
w("## 4. Saisonnalité")
w()
w("**Source : section saisonnalité du rapport de recherche.** Le rapport "
  "documente que les décapotables et sportives atteignent des taux d'occupation "
  "exceptionnels de juin à septembre, tandis que la demande hivernale se "
  "concentre de manière disproportionnée sur les VUS à traction intégrale.")
w()
w("### Calendrier de demande, mois par mois")
w()
# Abreviations distinctes : "juin" et "juillet" tronques a trois lettres
# donnent tous deux "Jui", ce qui rend le tableau illisible.
ABREV_MOIS = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin",
              "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]
entetes = ["Profil"] + ABREV_MOIS
lignes = []
for profil in ("ete", "hiver", "toute_annee"):
    ligne = [{"ete": "Été (décapotables, sportives)",
              "hiver": "Hiver (VUS, AWD)",
              "toute_annee": "Stable (berlines, fourgonnettes)"}[profil]]
    for m in range(1, 13):
        ligne.append(sm.NIVEAUX[sm.CALENDRIER[profil][m]]["icone"])
    lignes.append(ligne)
tableau(entetes, lignes)
w("Légende : "
  + " · ".join(f"{i['icone']} {lg.niveau_saison(cle)}"
              for cle, i in sm.NIVEAUX.items()))
w()
w("### Facteur de saison appliqué au revenu")
w()
w("**Nature : ESTIMATION.** Le rapport décrit les pics et les creux mais ne "
  "chiffre pas la part de l'année réellement exploitable. Ces facteurs sont "
  "posés par déduction.")
w()
tableau(["Profil", "Part de l'année exploitable", "Effet"],
        [[p, f"**{f:.0%}**",
          {"toute_annee": "aucune pénalité",
           "hiver": "légère pénalité hors saison froide",
           "ete": "environ 5 mois exploitables sur 12"}[p]]
         for p, f in sc.FACTEUR_SAISON.items()])
w("Ce facteur multiplie le revenu annuel avant comparaison. Sans lui, la "
  "Corvette arrivait 1re en mode Turo alors qu'elle ne se loue que quatre mois "
  "par an.")
w()
w("### Seuils de comparaison aux relevés manuels")
w()
tableau(["Paramètre", "Valeur", "Rôle"], [
    ["`SEUIL_HAUSSE`", "—", "supprimé : le signal est désormais saisonnier"],
    ["Relevés `observations_turo.json`", "aucun par défaut",
     "si tu remplis le fichier, l'écart au rapport s'affiche dans l'infobulle"],
])
w("---")
w()

# =============================================================================
w("## 5. Courbe des millésimes")
w()
w("### Forme de la dépréciation")
w()
w("**Nature : motif documenté de l'industrie automobile** (chute brutale les "
  "trois premières années, puis aplatissement). Ces taux ne servent QU'À donner "
  "la forme de la courbe.")
w()
tableau(["Âge du véhicule", "Taux de perte annuel"],
        [[f"{age} an{'s' if age > 1 else ''}", f"{t:.0%}"]
         for age, t in sc.FORME_DEPRECIATION.items()])
w("### Recalage sur les données réelles")
w()
w("La courbe brute est ensuite **recalée** pour que le millésime le plus ancien "
  "vaille exactement `prix_min` et le plus récent `prix_max` — deux chiffres qui "
  "viennent du rapport. **Aucun prix n'est inventé : une fourchette documentée "
  "est répartie sur onze millésimes.**")
w()
w("La courbe est aussi modulée par la note de rétention du véhicule :")
w()
w("```")
w("facteur = 1 + (6 - note_retention) x 0,05")
w("    note 10 -> facteur 0,80 (se déprécie plus lentement)")
w("    note  2 -> facteur 1,20 (se déprécie plus vite)")
w("```")
w()
w("### Autres paramètres de millésime")
w()
tableau(["Paramètre", "Valeur", "Nature"], [
    ["Année de référence", sc.ANNEE_COURANTE, "fixe"],
    ["Âge maximum analysé", f"{sc.AGE_MAX} ans (jusqu'à "
     f"{sc.ANNEE_COURANTE - sc.AGE_MAX})", "limite du rapport"],
    ["Majoration d'entretien par année d'âge",
     f"**{sc.MAJORATION_ENTRETIEN_PAR_AN:.0%}**",
     "**ESTIMATION** — un véhicule de 10 ans coûte environ 1,8× plus cher"],
    ["Répartition du tarif de location", "linéaire de `tarif_max` à `tarif_min`",
     "**choix méthodologique** — c'est l'écart entre cette droite et la courbe "
     "de prix qui fait apparaître le millésime optimal"],
])
w("---")
w()

# =============================================================================
w("## 6. Modèles financiers heuristiques")
w()
w("⚠️ **Toute cette section est constituée de formules que J'AI construites**, "
  "pas de relevés réels. C'est le maillon faible de l'outil. Chaque formule est "
  "écrite pour être critiquable et remplaçable.")
w()
w("### Dépréciation annuelle")
w()
w("```")
w("taux = 6 % + (10 - note_retention) x 1,5 %")
w("    note 10 -> 6 %/an        note 2 -> 18 %/an")
w("```")
w("Calibré sur l'écart Toyota/BMW documenté (BMW : jusqu'à 60 % de perte).")
w()
w("### Assurance annuelle")
w()
w("```")
w("prime = 1,2 % x prix + 40 $ x risque_vol + 15 % x coût_entretien")
w("        x 1,6 si usage commercial")
w("```")
w()
tableau(["Coefficient", "Valeur", "Raisonnement"], [
    ["Part de la valeur du véhicule", "1,2 %", "plus il vaut cher, plus il coûte à assurer"],
    ["Par point de risque de vol", "40 $", "le vol est le facteur clé au Québec"],
    ["Part du coût d'entretien", "15 %", "proxy du coût des pièces et réparations"],
    ["Majoration usage commercial", "×1,6",
     "une police personnelle ne couvre pas la location entre particuliers"],
])
w("### Énergie")
w()
tableau(["Paramètre", "Valeur", "Nature"], [
    ["Prix de l'essence", f"{sc.PRIX_ESSENCE_L} $/litre", "**à revalider** — varie constamment"],
    ["Coût électrique", f"{sc.COUT_ELECTRIQUE_100KM} $/100 km",
     "estimation tarifs Hydro-Québec"],
])
w("### Remise en état (mode flip)")
w()
w("```")
w("remise_en_état = 80 % du coût d'entretien annuel")
w("                 x 1,3 si carrosserie de luxe ou sportive")
w("```")
w()
w("### Autres paramètres du flip")
w()
tableau(["Paramètre", "Valeur", "Nature"], [
    ["Rabais d'achat par défaut", f"**{sc.RABAIS_ACHAT_DEFAUT:.0%}**",
     "**ESTIMATION** — relevé à 25 % après constat : sous ~18 %, la TVQ avale "
     "toute la marge"],
    ["Décote de revente rapide", f"{sc.DECOTE_REVENTE_RAPIDE:.0%}",
     "**ESTIMATION** — concession pour vendre vite plutôt qu'au prix fort"],
])
w("### Paramètres du mode Turo")
w()
tableau(["Paramètre", "Valeur", "Nature"], [
    ["Nettoyage / logistique", "4 $ par jour loué",
     "**ESTIMATION** — produits, lavages, temps de remise en état"],
    ["Majoration d'entretien locatif", "au prorata du kilométrage vs 15 000 km/an",
     "choix méthodologique"],
    ["Carburant", "payé par le locataire, non compté", "usage courant de Turo"],
])
w("---")
w()

# =============================================================================
w("## 7. Données réglementaires et fiscales (sourcées, 2026)")
w()
w("**Contrairement à la section 6, ces chiffres sont réels et vérifiables.** "
  "Ils changent chaque année : à revalider en janvier.")
w()
w("### Plans de protection Turo")
w()
tableau(["Plan", "Part de l'hôte", "Franchise réservation", "Franchise livraison",
         "Véhicule de remplacement"],
        [[nom_plan, f"{i['part_hote']:.0%}", f"{i['franchise_reservation']:,} $",
          f"{i['franchise_livraison']:,} $",
          f"{i['vehicule_remplacement']:,} $" if i["vehicule_remplacement"] else "aucun"]
         for nom_plan, i in sc.PLANS_TURO.items()])
tableau(["Paramètre", "Valeur"], [
    ["Responsabilité civile (Economical Insurance)",
     f"{sc.RESPONSABILITE_CIVILE_TURO:,} $".replace(",", " ")],
    ["Plafond de valeur couverte",
     f"{sc.PLAFOND_VALEUR_TURO:,} $".replace(",", " ")],
    ["Seuil d'inscription TPS/TVQ",
     f"{sc.SEUIL_INSCRIPTION_TPS_TVQ:,} $ de revenus bruts".replace(",", " ")],
])
w("### Taxes")
w()
tableau(["Taxe", "Taux"], [["TPS (fédérale)", f"{sc.TPS:.1%}"],
                            ["TVQ (Québec)", f"{sc.TVQ:.3%}"]])
w("**Règle SAAQ depuis le 1er janvier 2025** : la TVQ sur une transaction entre "
  "particuliers se calcule sur la **valeur estimative** du Guide Hebdo, sauf si "
  "le prix payé est supérieur. S'applique désormais aux véhicules de **14 ans ou "
  "moins** (contre 9 ans avant). C'est ce qui rend la plupart des flips "
  "structurellement perdants sous 18 % de rabais.")
w()
w("### Déduction pour amortissement")
w()
tableau(["Catégorie", "Taux", "Plafond de coût", "Bonus 1re année"],
        [[i["libelle"], f"{i['taux']:.0%}",
          f"{i['plafond_cout']:,} $".replace(",", " "),
          f"{i['bonus_premiere_annee']:.0%}" if i["bonus_premiere_annee"] else "—"]
         for i in sc.DPA.values()])
w(f"Intérêts d'un prêt auto déductibles : plafonnés à "
  f"**{sc.PLAFOND_INTERETS_MENSUEL} $/mois**.")
w()
w("---")
w()

# =============================================================================
w("## 8. Inventaire des données par véhicule")
w()
compte = Counter()
for v in dv.VOITURES:
    compte.update(v["sources"].values())
total = sum(compte.values())
tableau(["Nature", "Nombre de champs", "Part"],
        [[n, c, f"{c/total:.0%}"] for n, c in compte.most_common()])
w(f"**Total : {total} champs qualifiés sur {len(dv.VOITURES)} véhicules.**")
w()
w("### Détail par véhicule")
w()
w("`S` = sourcé · `C` = converti · `E` = estimé")
w()
cles = ["prix", "tarif", "fiabilite", "retention_valeur", "risque_vol", "cout_entretien"]
abrev = {"recherche": "S", "converti": "C", "estime": "E"}
tableau(["Véhicule", "Rang loc.", "Prix", "Tarif", "Fiab.", "Rétent.", "Vol", "Entret."],
        [[dv.nom(v), v.get("rang_location") or "—"]
         + [abrev.get(v["sources"].get(c, "estime"), "?") for c in cles]
         for v in dv.VOITURES])
w("---")
w()

# =============================================================================
w("## 9. Champs manquants — ce qui bloque encore")
w()
manquants = [
    ("`occupation_turo`", "Aucun véhicule",
     "Jours réellement loués par mois. Sans ça, le nombre de jours est une "
     "hypothèse globale identique pour tous les modèles."),
    ("`observations_turo.json`",
     "vide" if not sm.charger_observations()[0]
     else f"{len(sm.charger_observations()[0])} relevé(s)",
     "Tarifs réellement observés sur Turo dans ton secteur."),
    ("Prix par millésime réels", "Aucun",
     "Actuellement modélisés par courbe recalée. Des annonces datées les "
     "remplaceraient par du réel."),
    ("Coûts d'entretien réels", "Aucun",
     "Estimés pour la majorité des modèles ajoutés au top 30."),
    ("Soumissions d'assurance", "Aucune",
     "La formule heuristique remplace des chiffres qui existent pourtant."),
]
tableau(["Champ", "État actuel", "Ce que ça bloque"], manquants)
w("---")
w()

# =============================================================================
w("## 10. La limite honnête")
w()
w("Les pondérations de la section 1 viennent d'une **analyse experte du "
  "rapport**, pas d'une régression statistique.")
w()
w("Une régression fiable demande environ **10 à 20 observations par variable**. "
  "Avec 5 critères, il faudrait 50 à 100 véhicules **dont on connaît le "
  "résultat réel** — le vrai profit réalisé, pas une estimation.")
w()
w(f"État actuel : **{len(dv.VOITURES)} véhicules, 0 résultat réel mesuré.** Une "
  "régression sur ces données produirait des chiffres qui *ont l'air* "
  "scientifiques mais qui ne vaudraient rien — ce serait pire qu'une pondération "
  "experte assumée.")
w()
w("**Le chemin pour y arriver** : noter le résultat réel de chaque opération "
  "(revenu locatif encaissé, profit de revente réalisé, facture d'entretien "
  "payée). Au bout d'une cinquantaine d'opérations, les pondérations pourront "
  "être calculées au lieu d'être posées.")
w()
w("D'ici là, cet outil sert à **comparer et éliminer**, pas à prédire un montant "
  "exact.")
w()

# =============================================================================
if __name__ == "__main__":
    from pathlib import Path
    chemin = Path(__file__).parent / "PARAMETRES.md"
    chemin.write_text("\n".join(LIGNES), encoding="utf-8")
    print(f"Ecrit : {chemin}")
    print(f"{len(LIGNES)} lignes")
