# CarFlipper

Analyse de rentabilité automobile — Québec. Compare 31 modèles sur 11
années-modèles selon trois usages : acquisition personnelle, mise en location
et revente à court terme.

Interface bilingue (français / anglais).

---

## Lancer en local

```bash
pip install -r requirements.txt
streamlit run carflipper.py
```

L'application s'ouvre sur `http://localhost:8501`.

---

## Structure

Chaque fichier a une seule responsabilité. Ajouter des véhicules ne demande
jamais de toucher aux calculs ni à l'affichage.

| Fichier | Rôle |
|---|---|
| `donnees_voitures.py` | Les 31 véhicules et leurs chiffres. Rien d'autre. |
| `scoring.py` | Tous les calculs : scores, projections, fiscalité. Aucun texte. |
| `signal_marche.py` | Calendrier de saison et lecture des relevés Turo. |
| `langues.py` | **Tout** le texte affiché, en français et en anglais. |
| `carflipper.py` | L'interface. Aucun calcul, aucune donnée brute. |
| `generer_parametres.py` | Génère `PARAMETRES.md` depuis le code. |

Fichiers produits :

- `PARAMETRES.md` — inventaire de chaque paramètre et de sa provenance
- `FICHE_CODE.md` — explication pédagogique du fonctionnement
- `observations_turo.json` — tes relevés de tarifs (créé depuis l'app)

---

## Modifications courantes

**Ajouter un véhicule** — copier un bloc complet dans `donnees_voitures.py`.
Tous les champs doivent être présents. Ajouter la traduction anglaise dans
`VEHICULES_EN` de `langues.py`.

**Changer une pondération** — `scoring.py`, dictionnaires `POIDS_*`. Le total
doit faire exactement `1.00`.

**Ajouter une langue** — ajouter une clé dans `LANGUES` de `langues.py`, puis
le bloc de traductions correspondant. Aucun autre fichier à modifier.

**Passer en thème sombre** — `THEME_SOMBRE = True` dans `carflipper.py`.
Repeint l'interface entière, y compris les graphiques.

**Changer de région** — la constante `REGION` dans `carflipper.py`. Attention :
les règles fiscales de `scoring.py` (TVQ, DPA, règle SAAQ) sont propres au
Québec et devront être adaptées.

Après toute modification des paramètres :

```bash
python generer_parametres.py
```

---

## Mise en ligne

### Streamlit Community Cloud (gratuit)

1. Pousser le dossier sur un dépôt GitHub
2. Sur [share.streamlit.io](https://share.streamlit.io), connecter le dépôt
3. Fichier principal : `carflipper.py`

`requirements.txt` et `.streamlit/config.toml` sont déjà en place.

### Autres hébergeurs

```bash
streamlit run carflipper.py --server.port $PORT --server.address 0.0.0.0
```

---

## Avant d'ouvrir au public

**État actuel des données : 35 % sourcées, 40 % converties, 24 % estimées.**
Les deux plus gros trous sont les coûts d'entretien (estimés pour 26 modèles
sur 31) et l'assurance (formule heuristique, aucune soumission réelle).

À vérifier avant toute mise en ligne commerciale :

- Droits d'utilisation des données Consumer Reports, Canadian Black Book et
  Guide Hebdo dans un produit distribué
- Conditions d'utilisation de Turo concernant les outils tiers
- Loi 25 si des comptes utilisateurs collectent des renseignements personnels
- Portée de l'avertissement affiché en bas de page

L'outil sert à comparer et à écarter des options. Il ne remplace ni une
inspection mécanique, ni un rapport d'historique, ni une soumission
d'assurance.
