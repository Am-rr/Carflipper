"""
CarFlipper — analyse de rentabilite automobile
===============================================
Interface. Ce fichier ne contient AUCUN calcul et AUCUNE donnee brute :
il affiche ce que produisent scoring.py, donnees_voitures.py et
signal_marche.py.

Lancer avec :  streamlit run carflipper.py
"""

import base64
import math
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

import compteur
import langues as lg
import scoring as sc
import signal_marche as sig
from langues import t
from donnees_voitures import VOITURES, nom, prix_moyen, tarif_moyen

# =============================================================================
# VUE PRIVEE DES STATISTIQUES
# =============================================================================
# Une fois le site deploye, il n'y a plus d'acces direct au fichier
# visites.json (il vit sur le serveur de Streamlit Cloud, pas sur ton PC).
# Cette vue permet de le consulter depuis n'importe ou, en ajoutant
# ?stats=<ta-cle> a l'adresse du site.
#
# La cle vit dans les Secrets de Streamlit Cloud (menu de l'app > Settings >
# Secrets), jamais dans ce fichier : le depot GitHub est public, donc tout ce
# qui est ecrit ici serait visible par n'importe qui. Sans cle configuree
# (par exemple en local, ou si tu n'as rien mis dans les Secrets), cette vue
# reste desactivee et le site fonctionne normalement.
#
# Verifiee AVANT set_page_config et AVANT le comptage de visite : consulter
# ses propres statistiques ne doit ni compter comme une visite, ni declencher
# le reste de l'application.
try:
    _cle_admin = st.secrets.get("ADMIN_KEY")
except Exception:
    _cle_admin = None

def _tableau(titre, compteurs):
    if not compteurs:
        return
    st.markdown(f"**{titre}**")
    st.dataframe(pd.DataFrame(sorted(compteurs.items(), key=lambda p: -p[1]),
                              columns=["", "Visites"]),
                hide_index=True, width="stretch")


if _cle_admin and st.query_params.get("stats") == _cle_admin:
    st.set_page_config(page_title="CarFlipper — statistiques", page_icon="📊")
    stats = compteur.lire_stats()
    st.title("Statistiques de visite")
    st.caption("Vue privee, accessible uniquement avec la cle dans l'adresse.")
    st.metric("Total des visites", stats.get("total", 0))
    par_jour = stats.get("par_jour", {})
    if par_jour:
        st.bar_chart(par_jour)
        st.dataframe(pd.DataFrame(sorted(par_jour.items(), reverse=True),
                                  columns=["Date", "Visites"]),
                    hide_index=True, width="stretch")
    else:
        st.caption("Aucune visite enregistree pour l'instant.")
    c1, c2 = st.columns(2)
    with c1:
        _tableau("Provenance", stats.get("par_provenance", {}))
    with c2:
        _tableau("Appareil", stats.get("par_appareil", {}))
    st.stop()


def _provenance_visite():
    """
    Domaine d'origine du visiteur (google.com, reddit.com...), jamais l'URL
    complete : elle pourrait contenir une recherche ou un lien prive.
    "direct" si l'adresse a ete tapee ou collee directement (aucun referent).
    """
    try:
        referent = st.context.headers.get("Referer", "")
    except Exception:
        referent = ""
    if not referent:
        return "direct"
    try:
        from urllib.parse import urlparse
        return urlparse(referent).netloc or "direct"
    except Exception:
        return "autre"


def _type_appareil():
    """
    Categorie large a partir du User-Agent (Mobile / Tablette / Ordinateur).
    Jamais la chaine complete : elle identifie assez precisement un appareil
    pour etre consideree une donnee sensible.
    """
    try:
        ua = (st.context.headers.get("User-Agent", "") or "").lower()
    except Exception:
        ua = ""
    if "ipad" in ua or "tablet" in ua:
        return "Tablette"
    if any(m in ua for m in ("mobi", "android", "iphone")):
        return "Mobile"
    return "Ordinateur"


# Une seule ecriture par visite, pas par clic : Streamlit re-execute tout ce
# fichier a chaque interaction, donc sans ce garde-fou via session_state,
# chaque bouton presse compterait comme une nouvelle visite.
if "visite_comptee" not in st.session_state:
    compteur.enregistrer_visite(provenance=_provenance_visite(),
                                appareil=_type_appareil())
    st.session_state.visite_comptee = True

MARQUE = "CarFlipper"

st.set_page_config(page_title=MARQUE, page_icon="🚗", layout="wide",
                   initial_sidebar_state="collapsed")

# La langue doit etre fixee AVANT tout appel a t() : les modules de calcul
# lisent la langue courante au moment ou ils construisent leurs libelles.
st.session_state.setdefault("langue", "fr")
lg.definir_langue(st.session_state.langue)


def changer_langue(code):
    st.session_state.langue = code
    lg.definir_langue(code)


def selecteur_langue(cle):
    """
    Bascule FR / EN.

    BUG CORRIGE : la version precedente utilisait deux boutons dont l'un etait
    de type "primary". Streamlit rend les boutons primaires plus HAUTS que les
    secondaires (50 px contre 40 px) : les deux zones cliquables etaient donc
    decalees verticalement et un clic vise sur le bouton inactif tombait a
    cote. Un controle segmente garde une hauteur unique pour les deux options.
    """
    choix = st.segmented_control(
        "Langue", list(lg.LANGUES), key=f"lang_{cle}",
        default=st.session_state.langue,
        format_func=lambda c: c.upper(), width="stretch",
        label_visibility="collapsed")
    if choix and choix != st.session_state.langue:
        changer_langue(choix)
        st.rerun()

# Region actuellement couverte. Les donnees reglementaires et fiscales etant
# propres a chaque juridiction, chaque region demande sa propre base : la
# structure du code (donnees / calcul / affichage) permet d'en ajouter sans
# toucher a l'interface.
REGION = "Québec"

# =============================================================================
# STYLE
# =============================================================================
# Les couleurs utilisent currentColor et des transparences pour s'adapter
# automatiquement au theme clair ou sombre, sans deux jeux de regles.

# =============================================================================
# THEME
# =============================================================================
# Le theme est fixe ici, une bonne fois pour toutes. Les deux palettes sont
# conservees plus bas : passer THEME_SOMBRE a True bascule TOUTE l'application
# (fond, barre laterale, onglets, tableaux, graphiques) d'un seul coup.
#
# A NE PAS FAIRE : se fier a st.context.theme. Cet attribut renvoie la
# preference du NAVIGATEUR, pas le theme reellement applique par Streamlit.
# Sur une machine reglee en sombre mais avec un Streamlit rendu en clair, s'y
# fier produit du texte pale sur fond blanc, illisible.

THEME_SOMBRE = False

PALETTES = {
    False: {   # clair
        "fond": "#ffffff", "surface": "#F5F8FA", "surface2": "#EEF2F6",
        "texte": "#0A0B0D", "attenue": "#5B616E",
        "trait": "rgba(10,11,13,.09)", "trait_fort": "rgba(10,11,13,.16)",
        "accent": "#0052FF", "accent_survol": "#0040C5",
        "positif": "#098551", "positif_fond": "#EDF7F2",
        "ombre": "0 8px 30px rgba(0,0,0,.07)",
    },
    True: {    # sombre
        "fond": "#0A0B0D", "surface": "#16181D", "surface2": "#1E2128",
        "texte": "#F5F7FA", "attenue": "#8A919E",
        "trait": "rgba(255,255,255,.10)", "trait_fort": "rgba(255,255,255,.20)",
        "accent": "#4C86FF", "accent_survol": "#6E9CFF",
        "positif": "#2FBE81", "positif_fond": "rgba(47,190,129,.14)",
        "ombre": "0 8px 34px rgba(0,0,0,.55)",
    },
}
P = PALETTES[THEME_SOMBRE]

# Les variables de palette sont injectees dans un bloc separe : le reste de la
# feuille de style reste une chaine normale, ce qui evite d'avoir a doubler
# chaque accolade CSS comme l'exigerait une f-string.
st.html("<style>:root{"
        + ";".join(f"--{cle.replace('_', '-')}:{valeur}" for cle, valeur in P.items())
        + ";--rayon:1.5rem}</style>")

st.html("""
<style>
  /* ---------- Elements Streamlit masques en production ----------
     Le bandeau "Deploy", le menu et le pied de page sont des outils de
     developpement. Un visiteur n'a rien a y faire.

     BUG CORRIGE : la premiere version cachait tout [data-testid="stToolbar"]
     en bloc. Mais le bouton qui rouvre la barre laterale une fois repliee
     (stExpandSidebarButton) vit A L'INTERIEUR de ce meme conteneur — le
     cacher rendait donc impossible de rouvrir la barre laterale apres
     l'avoir fermee, sans aucun moyen de revenir en arriere. On cible
     desormais precisement les DEUX boutons a cacher (Deploy, menu), en
     laissant le reste de la barre d'outils intact et fonctionnel. */
  [data-testid="stAppDeployButton"], [data-testid="stMainMenu"],
  [data-testid="stDecoration"], [data-testid="stStatusWidget"],
  #MainMenu, footer { display: none !important; }

  /* BUG CORRIGE : l'en-tete fixe de Streamlit est transparent mais couvre
     toute la largeur en haut de page. Il interceptait les clics destines au
     selecteur de langue, qui paraissait donc mort alors qu'il fonctionnait.
     On le rend transparent aux clics, en gardant ses propres boutons actifs.
     Deux testids selon la version de Streamlit (stHeader est celui observe
     en 1.60 ; stAppHeader est garde pour resister a un changement futur). */
  [data-testid="stHeader"], [data-testid="stAppHeader"] {
      pointer-events: none; background: transparent !important; }
  [data-testid="stHeader"] button, [data-testid="stHeader"] a,
  [data-testid="stAppHeader"] button,
  [data-testid="stAppHeader"] a { pointer-events: auto; }

  /* ---------- Avertissement de bas de page ---------- */
  .legal { margin-top: 4rem; padding: 1.8rem 0 3rem;
           border-top: 1px solid var(--trait); font-size: .78rem;
           line-height: 1.7; color: var(--attenue); }
  .legal b { color: var(--texte); }
  .legal .rangee { display: flex; flex-wrap: wrap; gap: .4rem 1.4rem;
                   margin-top: 1rem; font-size: .74rem; opacity: .75; }

  /* ---------- Reprise des surfaces de Streamlit ----------
     Streamlit peint ses propres fonds. Sans ces regles, seul le contenu
     personnalise changerait de couleur et le reste resterait clair. */
  [data-testid="stApp"], [data-testid="stAppViewContainer"], body {
      background: var(--fond) !important; color: var(--texte) !important; }
  [data-testid="stSidebar"] > div {
      background: var(--surface) !important;
      border-right: 1px solid var(--trait) !important; }
  [data-testid="stHeader"] { background: transparent !important; }
  [data-testid="stLayoutWrapper"] { border-color: var(--trait) !important; }
  [data-testid="stExpander"] details {
      background: var(--surface) !important; border: 1px solid var(--trait) !important;
      border-radius: .85rem !important; }
  [data-testid="stMetric"] {
      background: var(--surface) !important; border-color: var(--trait) !important;
      border-radius: .85rem !important; }
  [data-testid="stMetricValue"], [data-testid="stMetricLabel"] { color: var(--texte); }
  [role="tab"] { color: var(--attenue) !important; }
  [role="tab"][aria-selected="true"] { color: var(--accent) !important; }
  [data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li,
  [data-testid="stMarkdownContainer"] td, [data-testid="stMarkdownContainer"] th {
      color: var(--texte); }
  [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {
      color: var(--attenue) !important; }
  [data-testid="stDataFrame"] { border-radius: .8rem; overflow: hidden; }

  /* Marge haute suffisante pour que rien ne se retrouve sous l'en-tete fixe. */
  .block-container { padding-top: 3.4rem; }
  h1,h2,h3 { letter-spacing: -.025em; color: var(--texte); }

  @keyframes monte { from { opacity:0; transform: translateY(18px); }
                     to   { opacity:1; transform: none; } }
  @keyframes derive { 0%,100% { transform: translate(-50%,-50%) scale(1) rotate(0deg); }
                      50%     { transform: translate(-50%,-50%) scale(1.14) rotate(8deg); } }
  .anim { animation: monte .85s cubic-bezier(.16,.78,.3,1) backwards; }

  /* ==========================================================================
     ACCUEIL — aligne a gauche sur une colonne de texte lisible, plutot que
     centre. Un titre centre convient a une page de marque ; un outil se lit
     de gauche a droite comme un document.
     ========================================================================== */
  /* ---------- Marque ----------
     Le mot-symbole reprend le logo : capitales, graisse forte, gris ardoise
     d'un seul tenant (et non "Car" + "Flipper" en deux couleurs). */
  .marque { display: flex; align-items: center; gap: .6rem; font-size: 1.16rem;
            font-weight: 800; letter-spacing: .005em; color: var(--texte);
            text-transform: uppercase; }
  .barre-marque { display: flex; align-items: center; justify-content: space-between;
                  padding: 0 0 2.2rem; border-bottom: 1px solid var(--trait);
                  margin-bottom: 2.5rem; }
  .barre-marque .droite { font-size: .8rem; color: var(--attenue); }

  .hero { position: relative; padding: 1rem 0; max-width: 52rem; }
  .kicker { display: inline-flex; align-items: center; gap: .55rem;
            font-size: .8rem; font-weight: 550; color: var(--attenue);
            background: var(--surface); border: 1px solid var(--trait);
            border-radius: 99px; padding: .45rem 1rem .45rem .8rem;
            margin: 0 0 1.8rem; }
  .kicker i { width: 8px; height: 8px; border-radius: 50%;
              background: var(--accent); display: inline-block; }
  .hero h1 { font-size: clamp(2.1rem, 5vw, 3.3rem); font-weight: 800;
             letter-spacing: -.042em; line-height: 1.08; margin: 0 0 1.5rem; }
  .hero h1 em { font-style: normal; color: var(--accent); }
  .hero .intro { max-width: 44rem; margin: 0; font-size: 1.08rem;
                 line-height: 1.65; color: var(--attenue); }

  /* ---------- Tuiles de cadre d'analyse ---------- */
  .tuile { padding: .4rem .15rem 0; display: flex; flex-direction: column; }
  .tuile .num { width: 2.5rem; height: 2.5rem; border-radius: 50%;
                background: var(--surface); border: 1px solid var(--trait);
                color: var(--attenue); font-size: .82rem; font-weight: 650;
                display: flex; align-items: center; justify-content: center;
                margin-bottom: 1.5rem; }
  .tuile h3 { font-size: 1.42rem; font-weight: 700; margin: 0 0 .7rem;
              letter-spacing: -.032em; line-height: 1.2; }
  .tuile .quoi { font-size: .875rem; line-height: 1.62; color: var(--attenue);
                 margin: 0 0 1.8rem; min-height: 5.4rem; }
  /* Bloc de donnee facon fiche d'actif : fond distinct, coins arrondis. */
  .tuile .vedette { background: var(--surface); border-radius: 1rem;
                    padding: 1.15rem 1.25rem; margin-bottom: .35rem;
                    transition: background .25s ease; }
  .tuile .vedette em { font-style: normal; font-size: .68rem; font-weight: 650;
                       letter-spacing: .09em; text-transform: uppercase;
                       color: var(--attenue); opacity: .8; display: block;
                       margin-bottom: .6rem; }
  .tuile .vedette .ligne { display: flex; align-items: center;
                           justify-content: space-between; gap: .7rem; }
  .tuile .vedette b { font-size: 1.06rem; font-weight: 700;
                      letter-spacing: -.018em; }
  .tuile .pts { display: inline-flex; align-items: center; gap: .28rem;
                background: var(--positif-fond); color: var(--positif);
                padding: .28rem .6rem; border-radius: .55rem; font-size: .95rem;
                font-weight: 750; font-variant-numeric: tabular-nums;
                letter-spacing: -.02em; }
  .tuile .pts svg { width: 11px; height: 11px; }

  /* ---------- Bandeau de chiffres, aligne a gauche avec separateurs ---------- */
  .stats { display: flex; flex-wrap: wrap; gap: 2.5rem; align-items: stretch;
           padding: 2.4rem 0 0; border-top: 1px solid var(--trait);
           margin-top: 4.5rem; }
  .stats > div { display: flex; flex-direction: column; }
  .stats .l { font-size: .82rem; font-weight: 500; color: var(--attenue);
              margin-bottom: .45rem; }
  .stats .v { font-size: 1.7rem; font-weight: 750; letter-spacing: -.04em;
              line-height: 1; font-variant-numeric: tabular-nums; }
  .stats .sep { width: 1px; background: var(--trait); align-self: center;
                height: 2.4rem; }

  /* ---------- Sections ---------- */
  .section { padding: 7rem 0 0; }
  .eyebrow { font-size: .67rem; font-weight: 650; letter-spacing: .2em;
             text-transform: uppercase; opacity: .32; margin: 0 0 1rem; }
  .section h2 { font-size: clamp(1.6rem, 3.2vw, 2.4rem); font-weight: 760;
                letter-spacing: -.045em; margin: 0 0 .9rem; line-height: 1.1;
                max-width: 22ch; }
  .section .chapeau { font-size: 1rem; line-height: 1.75; opacity: .52;
                      max-width: 46ch; margin: 0; }

  .capacites { display: grid; gap: 3rem 3.5rem; margin-top: 3.5rem;
               grid-template-columns: repeat(auto-fit, minmax(17rem, 1fr)); }
  .capacites article { padding-top: 1.4rem;
                       border-top: 1px solid color-mix(in srgb, currentColor 22%, transparent); }
  .capacites h3 { font-size: 1.02rem; font-weight: 680; margin: 0 0 .6rem;
                  letter-spacing: -.022em; }
  .capacites p { font-size: .89rem; line-height: 1.68; opacity: .5; margin: 0; }

  .sources { display: flex; flex-wrap: wrap; gap: .5rem; margin-top: 2.2rem; }
  .sources span { font-size: .79rem; font-weight: 550; padding: .42rem .9rem;
                  border-radius: 99px; border: 1px solid var(--trait);
                  opacity: .62; }

  .region { display: inline-flex; align-items: center; gap: .5rem;
            font-size: .75rem; font-weight: 600; padding: .32rem .9rem .32rem .7rem;
            border-radius: 99px; border: 1px solid var(--trait); opacity: .62; }
  .region i { width: 6px; height: 6px; border-radius: 50%; background: #14b8a6;
              display: inline-block;
              box-shadow: 0 0 0 3px color-mix(in srgb, #14b8a6 22%, transparent); }

  .pied { margin-top: 6rem; padding: 2.4rem 0 4rem;
          border-top: 1px solid var(--trait); font-size: .85rem; line-height: 1.75;
          opacity: .42; max-width: 52ch; }

  /* ---------- FAQ ---------- */
  .faq-r { font-size: .91rem; line-height: 1.72; opacity: .68; margin: 0;
           max-width: 62ch; }
  .faq-r + .faq-r { margin-top: .75rem; }
  .faq-r b { opacity: 1; font-weight: 650; }

  /* ---------- Entete de tableau de bord ---------- */
  /* line-height explicite : sans elle, le tracking negatif combine a la
     graisse 800 faisait rogner le haut des majuscules accentuees. */
  .titre-page { font-size: 1.6rem; font-weight: 800; margin: 0;
                letter-spacing: -.034em; line-height: 1.25; padding-top: .1rem; }
  .sous-titre { opacity: .48; font-size: .83rem; margin: .22rem 0 0;
                line-height: 1.5; }

  /* ---------- Carte vehicule ---------- */
  .v-head { display: flex; justify-content: space-between; align-items: flex-start;
            gap: .6rem; }
  .v-nom { font-size: 1.04rem; font-weight: 700; letter-spacing: -.022em;
           line-height: 1.22; margin: 0; }
  .v-score { font-size: 1.15rem; font-weight: 800; line-height: 1; flex-shrink: 0;
             font-variant-numeric: tabular-nums; letter-spacing: -.03em;
             white-space: nowrap; }
  .v-score span { font-size: .68rem; font-weight: 600; opacity: .5; }
  .v-tags { display: flex; flex-wrap: wrap; gap: .28rem; margin: .5rem 0 0;
            min-height: 2.9rem; align-content: flex-start; }
  .v-tags span { font-size: .68rem; font-weight: 600; padding: .1rem .45rem;
                 border-radius: .3rem; background: currentColor; }
  .v-tags span i { font-style: normal; opacity: .62; }
  .v-bar { height: 4px; border-radius: 99px; background: var(--trait);
           margin: .1rem 0 .6rem; position: relative; }
  .v-bar i { position: absolute; inset: 0 auto 0 0; border-radius: 99px;
             display: block; }
  /* Deux colonnes : libelle a gauche, valeur alignee a droite.
     ATTENTION : ne JAMAIS ecrire de chevrons dans un commentaire CSS ici.
     Le nettoyeur de securite de Streamlit inspecte tout le bloc de style et
     supprime ce qui ressemble a une balise interdite — y compris dans un
     commentaire — ce qui tronque silencieusement le reste de la feuille.
     La version precedente reservait une colonne de 14px pour une icone
     vectorielle, supprimee au rendu : le libelle s'y ecrasait et collait la
     valeur juste a cote ("Prix14-28 k$"). */
  .v-mesures { display: grid; gap: .3rem; margin-top: .7rem;
               padding-top: .6rem; border-top: 1px solid var(--trait); }
  .v-mesures div { display: flex; justify-content: space-between;
                   align-items: baseline; gap: .6rem; font-size: .77rem; }
  .v-mesures em { font-style: normal; opacity: .45; white-space: nowrap; }
  .v-mesures b { font-weight: 650; font-variant-numeric: tabular-nums;
                 white-space: nowrap; text-align: right; }

  /* Carte entierement cliquable.
     NOTE : le conteneur bordé de Streamlit 1.60 porte le testid
     "stLayoutWrapper" (et non "stVerticalBlockBorderWrapper", qui n'existe
     plus). Les deux selecteurs sont conserves pour rester compatible si la
     version change. Le bouton est etire sur toute la carte et rendu
     invisible : c'est lui qui capte le clic, ou qu'il tombe. */
  /* Le selecteur vise le conteneur IMMEDIAT de la carte via le chemin DOM
     exact (wrapper > bloc vertical > conteneur d'element > html). Un simple
     :has(.v-head) matcherait aussi les conteneurs parents englobant toute la
     rangee, ce qui declencherait le survol sur quatre cartes a la fois. */
  [data-testid="stLayoutWrapper"]:has(
      > [data-testid="stVerticalBlock"]
      > [data-testid="stElementContainer"] > .stHtml > .v-head) {
      position: relative; border-radius: .8rem; cursor: pointer;
      transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease; }
  [data-testid="stLayoutWrapper"]:has(
      > [data-testid="stVerticalBlock"]
      > [data-testid="stElementContainer"] > .stHtml > .v-head):hover {
      transform: translateY(-3px);
      box-shadow: 0 10px 26px -12px rgba(0,0,0,.42);
      border-color: color-mix(in srgb, currentColor 30%, transparent); }
  /* C'est le stElementContainer du bouton qu'il faut etirer, pas le .stButton :
     Streamlit lui impose sa propre hauteur, et le raccourci `inset` est
     ignore. D'ou les proprietes longues en !important. */
  [data-testid="stLayoutWrapper"]:has(
      > [data-testid="stVerticalBlock"]
      > [data-testid="stElementContainer"] > .stHtml > .v-head)
      [data-testid="stElementContainer"]:has(.stButton) {
      position: absolute !important; top: 0 !important; left: 0 !important;
      width: 100% !important; height: 100% !important; margin: 0 !important;
      z-index: 4; }
  [data-testid="stLayoutWrapper"]:has(
      > [data-testid="stVerticalBlock"]
      > [data-testid="stElementContainer"] > .stHtml > .v-head)
      .stButton, [data-testid="stLayoutWrapper"]:has(
      > [data-testid="stVerticalBlock"]
      > [data-testid="stElementContainer"] > .stHtml > .v-head)
      .stButton button {
      width: 100% !important; height: 100% !important; opacity: 0;
      border: none; background: none; cursor: pointer; }

  /* Tuiles de l'accueil : grands coins arrondis, elevation au survol */
  [data-testid="stLayoutWrapper"]:has(
      > [data-testid="stVerticalBlock"]
      > [data-testid="stElementContainer"] > .stHtml > .tuile) {
      border-radius: var(--rayon); padding: 2rem 1.9rem 1.9rem;
      border-color: var(--trait);
      transition: transform .3s cubic-bezier(.2,.7,.3,1), box-shadow .3s ease,
                  border-color .3s ease; }
  [data-testid="stLayoutWrapper"]:has(
      > [data-testid="stVerticalBlock"]
      > [data-testid="stElementContainer"] > .stHtml > .tuile):hover {
      transform: translateY(-4px); box-shadow: var(--ombre);
      border-color: var(--trait-fort); }
  [data-testid="stLayoutWrapper"]:has(
      > [data-testid="stVerticalBlock"]
      > [data-testid="stElementContainer"] > .stHtml > .tuile):hover .vedette {
      background: var(--surface2); }

  /* Bouton principal en pastille pleine largeur */
  button[kind="primary"] {
      border-radius: 99px !important; padding: .85rem 1.5rem !important;
      font-weight: 600 !important; font-size: .93rem !important;
      background: var(--accent) !important; border: none !important;
      color: #fff !important; transition: background .2s ease !important; }
  button[kind="primary"]:hover { background: var(--accent-survol) !important; }

  .chip { display: inline-flex; align-items: center; gap: .3rem; cursor: help;
          padding: .12rem .5rem .12rem .4rem; border-radius: 99px;
          font-size: .69rem; font-weight: 650; white-space: nowrap; }
  .badge { display: inline-block; padding: .08rem .45rem; border-radius: 99px;
           font-size: .64rem; font-weight: 700; letter-spacing: .015em; }
  .aide { cursor: help; opacity: .38; font-weight: 700; font-size: .72rem;
          border: 1px solid currentColor; border-radius: 50%; width: 1.05rem;
          height: 1.05rem; display: inline-flex; align-items: center;
          justify-content: center; }

  /* ---------- Specifications en pastilles ---------- */
  .specs { display: flex; flex-wrap: wrap; gap: .3rem; margin: .55rem 0 0; }
  .specs span { font-size: .74rem; font-weight: 600; padding: .14rem .55rem;
                border-radius: .35rem; background: var(--trait); opacity: .85; }

  /* ---------- Blocs forts / faibles ---------- */
  .bloc { border-radius: .6rem; padding: .8rem .95rem; height: 100%; }
  .bloc h4 { font-size: .78rem; font-weight: 700; letter-spacing: .07em;
             text-transform: uppercase; margin: 0 0 .55rem; }
  .bloc ul { margin: 0; padding: 0; list-style: none; }
  .bloc li { display: grid; grid-template-columns: 1.1rem 1fr; gap: .45rem;
             font-size: .85rem; line-height: 1.45; margin: .35rem 0; }
  .bloc-ok { background: #16a34a12; } .bloc-ok h4 { color: #16a34a; }
  .bloc-ko { background: #dc262612; } .bloc-ko h4 { color: #dc2626; }

  .note { padding: .65rem .9rem; border-radius: .5rem; font-size: .84rem;
          line-height: 1.5; border-left: 3px solid; }
  .note-rouge { border-color: #dc2626; background: #dc26260f; }
  .note-verte { border-color: #16a34a; background: #16a34a0f; }
  .note-bleue { border-color: #2563eb; background: #2563eb0f; }

  .fiche { width: 100%; border-collapse: collapse; font-size: .85rem; }
  .fiche td { padding: .45rem .2rem; border-bottom: 1px solid var(--trait); }
  .fiche td:first-child { opacity: .52; width: 30%; }
  .fiche td:last-child { text-align: right; }

  /* ---------- Mobile : la grille s'effondre en une seule colonne ---------- */
  @media (max-width: 760px) {
    [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; }
    [data-testid="stColumn"] { min-width: 100% !important; flex: 1 1 100% !important; }
    .hero { padding: 2.4rem .5rem 1.4rem; }
    .stats { gap: 1.6rem 2.2rem; }
    .v-tags { min-height: 0; }
  }
  @media (prefers-reduced-motion: reduce) {
    .anim, .halo { animation: none; }
    [data-testid="stVerticalBlockBorderWrapper"] { transition: none; }
  }
</style>
""")

NEUTRE = "#94a3b8"


def logo_svg(taille=34):
    """
    Marque CarFlipper : silhouette de voiture surmontee d'une fleche
    ascendante vert-vers-bleu.

    Redessine en SVG plutot qu'importe en PNG pour trois raisons : le fichier
    reste net a toutes les tailles, il pese quelques centaines d'octets, et
    ses couleurs suivent la palette de l'application.

    POUR UTILISER TON PNG A LA PLACE : depose logo.png a cote de ce fichier,
    puis remplace le corps de cette fonction par :
        donnees = base64.b64encode(Path("logo.png").read_bytes()).decode()
        return f'<img src="data:image/png;base64,{donnees}" ...>'
    """
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" '
        f'width="{taille}" height="{taille}">'
        '<defs><linearGradient id="fl" x1="0" y1="1" x2="1" y2="0">'
        '<stop offset="0" stop-color="#2FA95C"/>'
        '<stop offset=".55" stop-color="#2E7BE8"/>'
        '<stop offset="1" stop-color="#1F5AD8"/></linearGradient></defs>'
        # Fleche : arc qui enveloppe la voiture puis pointe vers le haut
        '<path d="M7 30C5 15 16 6 29 7" fill="none" stroke="url(#fl)" '
        'stroke-width="3.4" stroke-linecap="round"/>'
        '<path d="M24 3.5 34 8.5 25 14z" fill="#2E7BE8"/>'
        # Carrosserie
        '<path d="M6 33q0-5 5-6l6-5q2-2 5-2h7q4 0 6 3l3 4 4 1q3 1 3 4v2q0 '
        '2-2 2h-3a4 4 0 0 0-8 0H19a4 4 0 0 0-8 0H8q-2 0-2-2z" '
        'fill="#1F5AD8"/>'
        # Roues
        '<circle cx="15" cy="34" r="4.6" fill="#1F5AD8"/>'
        '<circle cx="15" cy="34" r="2.1" fill="#fff"/>'
        '<circle cx="33" cy="34" r="4.6" fill="#1F5AD8"/>'
        '<circle cx="33" cy="34" r="2.1" fill="#fff"/>'
        '</svg>')
    donnees = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return (f'<img src="data:image/svg+xml;base64,{donnees}" width="{taille}" '
            f'height="{taille}" alt="CarFlipper" style="display:block">')


def habiller(graphe, hauteur=None):
    """
    Applique la palette courante a un graphique Altair.

    Sans cela les graphiques gardent leur habillage clair par defaut : axes
    gris fonce et fond blanc, qui deviennent illisibles en mode sombre.
    """
    graphe = (graphe
              .configure_view(strokeWidth=0, fill=None)
              .configure_axis(labelColor=P["attenue"], titleColor=P["attenue"],
                              gridColor=P["trait"], domainColor=P["trait"],
                              tickColor=P["trait"], labelFontSize=11,
                              titleFontSize=11, titleFontWeight="normal")
              .configure_legend(labelColor=P["attenue"], titleColor=P["attenue"])
              .configure_title(color=P["texte"]))
    return graphe.properties(height=hauteur) if hauteur else graphe


def svg_en_image(svg, largeur_max=250):
    """
    Encode un SVG en image inline.

    POURQUOI CE DETOUR : st.html fait passer son contenu dans un nettoyeur de
    securite qui SUPPRIME purement et simplement les balises <svg>. Un graphique
    dessine a la main disparaissait donc sans le moindre message d'erreur — le
    radar de la fiche vehicule etait invisible depuis le debut.

    Une balise <img>, elle, survit au nettoyage. On encode donc le SVG en
    base64 dans une URL de donnees.

    CONSEQUENCE : l'image est isolee de la page, `currentColor` n'y fonctionne
    plus. Toutes les couleurs doivent etre ecrites explicitement dans le SVG.
    """
    donnees = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return (f'<img src="data:image/svg+xml;base64,{donnees}" '
            f'style="width:100%;max-width:{largeur_max}px;display:block;'
            f'margin:0 auto" alt="Profil du vehicule">')


# =============================================================================
# FAQ
# =============================================================================
# Chaque reponse est ecrite pour quelqu'un qui n'a aucune notion de finance.
# Regle : si un mot technique est indispensable, il est explique dans la
# phrase meme, pas renvoye ailleurs.

FAQ = {
    "fr": [
    ("C'est quoi la différence entre les trois analyses ?",
     ["Une voiture ne se juge pas de la même façon selon ce qu'on veut en faire.",
      "<b>Acquisition personnelle</b> : tu la gardes 5 à 10 ans. Ce qui compte, "
      "c'est qu'elle ne tombe pas en panne et qu'elle ne te coûte pas une "
      "fortune. La fiabilité pèse 30 %.",
      "<b>Mise en location</b> : tu la loues. Ce qui compte, c'est combien elle "
      "rapporte par jour et si elle risque de se faire voler. La fiabilité "
      "tombe à 15 % — mais le revenu monte à 30 %.",
      "<b>Revente à court terme</b> : tu la gardes deux mois. La fiabilité "
      "disparaît presque : en deux mois, il n'arrive rien. Ce qui compte, c'est "
      "de l'acheter en dessous du prix et de la revendre vite.",
      "C'est pour ça que la BMW Série 3 est dernière en acquisition "
      "personnelle et bien mieux placée en revente : justement parce que tout "
      "le monde la brade, il y a de la place pour négocier."]),

    ("Le score sur 100, il veut dire quoi exactement ?",
     ["C'est une note de comparaison, pas une note absolue. Elle répond à : "
      "« parmi ces 31 modèles, lesquels sont les mieux placés pour cet usage ? »",
      "Chaque critère est ramené sur une échelle de 0 à 100, puis multiplié "
      "par son poids. Un véhicule à 90 n'est pas « 90 % rentable » — il est "
      "simplement très bien placé sur les critères qui comptent pour cet usage.",
      "L'onglet <b>Méthode</b> montre le poids de chaque critère et pourquoi. "
      "Dans la fiche d'un véhicule, le graphique « D'où vient le score » montre "
      "exactement où il gagne et où il perd des points."]),

    ("Pourquoi une voiture usagée peut rapporter plus qu'une neuve ?",
     ["Parce que le prix d'achat s'effondre beaucoup plus vite que le prix de "
      "location.",
      "Exemple réel dans l'outil : un RAV4 2026 coûte 55 000 $ et se loue "
      "90 $/jour. Un RAV4 2019 coûte 22 600 $ — <b>59 % moins cher</b> — mais "
      "se loue encore 76 $/jour, soit seulement <b>16 % moins cher</b>.",
      "Résultat : le 2019 rapporte 12,2 % de rendement contre 5,6 % pour le "
      "neuf, soit plus du double. Un locataire ne paie pas deux fois plus cher "
      "parce que la voiture a sept ans de moins.",
      "L'onglet <b>Quelle année acheter</b> calcule ce point d'équilibre pour "
      "chaque modèle. Il n'est pas le même partout : le RAV4 optimise en 2019, "
      "la Sienna en 2024."]),

    ("Pourquoi le RAV4 a un bon score alors qu'il se fait voler tout le temps ?",
     ["Parce que le vol n'est qu'un critère sur quatre ou cinq, et qu'il pèse "
      "20 à 25 % selon l'usage.",
      "Le RAV4 est le véhicule le plus volé au Canada (2 080 vols par an). Il "
      "perd donc presque tous ses points sur ce critère. Mais il est excellent "
      "sur les trois autres : fiabilité, valeur à la revente et coût "
      "d'entretien.",
      "C'est un arbitrage assumé, pas un oubli. Si le vol est éliminatoire "
      "pour toi — par exemple si tu n'as pas de garage — regarde plutôt les "
      "modèles avec un risque de vol à 2/10 : Subaru Crosstrek, Impreza, "
      "Mazda 3, Chevrolet Trax."]),

    ("Est-ce que les chiffres sont vrais ?",
     ["En partie, et l'outil te dit toujours lesquels.",
      "Chaque valeur porte une étiquette : <b>sourcé</b> (documenté dans la "
      "recherche), <b>converti</b> (une mention comme « Excellente » traduite "
      "en note de 9), ou <b>estimé</b> (une valeur plausible posée faute de "
      "source).",
      "Aujourd'hui : 35 % des champs sont sourcés, 40 % convertis, <b>24 % "
      "estimés</b>. Les deux plus gros trous sont les coûts d'entretien "
      "(estimés pour 26 modèles sur 31) et les prix d'achat des modèles "
      "ajoutés en deuxième vague.",
      "Onglet <b>Données et sources</b> dans chaque fiche pour voir le détail "
      "véhicule par véhicule."]),

    ("Pourquoi l'app ne se connecte pas à Turo en direct ?",
     ["Parce que Turo n'offre pas d'accès public à ses données et que ses "
      "conditions d'utilisation interdisent de les aspirer automatiquement.",
      "Une première version simulait des chiffres pour faire fonctionner les "
      "flèches de tendance. Elle a été <b>supprimée</b> : un faux chiffre "
      "affiché à côté d'un vrai finit toujours par être pris pour vrai.",
      "À la place, l'indicateur de saison utilise le calendrier de demande "
      "documenté dans la recherche, croisé avec le mois en cours. C'est réel "
      "et ça bouge tout seul chaque mois.",
      "Si tu veux du tarif réel, note ce que tu vois sur Turo dans le fichier "
      "de relevés (bouton dans la barre latérale). Trente minutes par semaine "
      "suffisent."]),

    ("Le « seuil de rentabilité », ça veut dire quoi ?",
     ["C'est le nombre de jours que tu dois louer dans l'année juste pour "
      "rentrer dans tes frais. En dessous, tu perds de l'argent.",
      "Exemple : une Sienna doit être louée 85 jours par an — environ 7 jours "
      "par mois — avant de commencer à rapporter quoi que ce soit. Tout ce qui "
      "dépasse est du profit.",
      "Plus ce nombre est bas, plus le véhicule est facile à rentabiliser. "
      "C'est souvent plus utile que le score : un seuil de 170 jours veut dire "
      "que la voiture doit être louée presque un jour sur deux."]),

    ("Pourquoi presque tous les flips sortent perdants ?",
     ["À cause d'une règle fiscale québécoise, et c'est la découverte la plus "
      "utile de l'outil.",
      "Depuis le 1<sup>er</sup> janvier 2025, quand tu achètes une voiture à un "
      "particulier, la TVQ ne se calcule pas sur ce que tu as payé, mais sur la "
      "<b>valeur estimative</b> du Guide Hebdo — sauf si tu as payé plus cher.",
      "Concrètement : tu négocies 9 000 $ de rabais, tu paies quand même "
      "910 $ de taxe sur ces 9 000 $ que tu n'as jamais dépensés.",
      "Conséquence : il faut négocier <b>entre 15 et 21 % sous la valeur du "
      "marché</b> selon le modèle, juste pour ne rien perdre. En dessous, "
      "l'opération est perdante quelle que soit la voiture.",
      "Une exception importante : un commerçant licencié ne paie pas la TVQ "
      "sur son inventaire. Ça change complètement le calcul."]),

    ("Est-ce que je peux me fier à ça pour acheter ?",
     ["Pour <b>écarter des options</b>, oui. Pour <b>décider d'un achat "
      "précis</b>, non — pas seul.",
      "L'outil compare des modèles avec des données de marché générales. Il ne "
      "connaît pas l'exemplaire que tu regardes : son entretien passé, ses "
      "accidents, son kilométrage réel, l'état de sa transmission.",
      "Utilise-le pour réduire une liste de 31 modèles à 3 ou 4 candidats. "
      "Ensuite : inspection mécanique, rapport d'historique, essai routier. "
      "Aucun logiciel ne remplace ces trois étapes.",
      "Et les projections financières reposent en partie sur des formules "
      "estimées, notamment l'assurance. Demande de vraies soumissions avant "
      "d'engager de l'argent."]),

    ("Comment je mets mes propres chiffres ?",
     ["Trois niveaux, du plus simple au plus complet.",
      "<b>1. Les curseurs</b> — dans chaque fiche, tu peux ajuster le prix "
      "d'achat, le tarif journalier, le nombre de jours loués, le rabais "
      "négocié. Les projections se recalculent immédiatement.",
      "<b>2. Tes relevés Turo</b> — barre latérale, section « Relevés de "
      "marché », bouton pour créer le fichier. Tu y inscris les tarifs que tu "
      "vois vraiment. L'outil compare alors ton relevé à la référence.",
      "<b>3. La base elle-même</b> — le fichier <b>donnees_voitures.py</b> "
      "contient tous les véhicules. Tu peux corriger un chiffre ou ajouter un "
      "modèle sans toucher aux calculs ni à l'affichage.",
      "Les valeurs et formules utilisées sont toutes documentées dans les "
      "fichiers du projet."]),
    ],
    "en": [
    ("What is the difference between the three analyses?",
     ["A car cannot be judged the same way regardless of what you plan to do "
      "with it.",
      "<b>Personal ownership</b>: you keep it 5 to 10 years. What matters is "
      "that it does not break down and does not cost a fortune. Reliability "
      "carries 30 % of the weight.",
      "<b>Rental income</b>: you rent it out. What matters is how much it earns "
      "per day and whether it is likely to be stolen. Reliability drops to "
      "15 % — but income rises to 30 %.",
      "<b>Short-term resale</b>: you keep it two months. Reliability nearly "
      "disappears: in two months, little goes wrong. What matters is buying "
      "below market and reselling quickly.",
      "That is why the BMW 3 Series ranks last for personal ownership yet does "
      "far better for resale: precisely because everyone dumps it, there is "
      "room to negotiate."]),

    ("What does the score out of 100 actually mean?",
     ["It is a comparison score, not an absolute one. It answers: among these "
      "31 models, which are best positioned for this use?",
      "Each criterion is scaled from 0 to 100, then multiplied by its weight. A "
      "vehicle at 90 is not '90 % profitable' — it is simply very well placed "
      "on the criteria that matter for that use.",
      "On each vehicle page, the chart 'Where the score comes from' shows "
      "exactly where it gains and loses points."]),

    ("Why can a used car earn more than a new one?",
     ["Because the purchase price collapses much faster than the rental rate.",
      "A real example from the tool: a 2026 RAV4 costs $55,000 and rents for "
      "$90/day. A 2019 RAV4 costs $22,600 — <b>59 % less</b> — but still rents "
      "for $76/day, only <b>16 % less</b>.",
      "The result: the 2019 returns 12.2 % versus 5.6 % for the new one, more "
      "than double. A renter will not pay twice as much because the car is "
      "seven years newer.",
      "The <b>Which year to buy</b> tab computes this break point for every "
      "model. It is not the same everywhere: the RAV4 optimises at 2019, the "
      "Sienna at 2024."]),

    ("Why does the RAV4 score well when it gets stolen constantly?",
     ["Because theft is only one criterion out of four or five, and it carries "
      "20 to 25 % of the weight depending on the use.",
      "The RAV4 is the most stolen vehicle in Canada (2,080 thefts a year). It "
      "therefore loses almost all its points on that criterion. But it is "
      "excellent on the other three: reliability, resale value and maintenance "
      "cost.",
      "That is a deliberate trade-off, not an oversight. If theft is "
      "disqualifying for you — say you have no garage — look instead at models "
      "with a theft risk of 2/10: Subaru Crosstrek, Impreza, Mazda 3, "
      "Chevrolet Trax."]),

    ("Is the data real?",
     ["Partly, and the tool always tells you which parts.",
      "Every value carries a label: <b>sourced</b> (documented in the "
      "research), <b>converted</b> (a rating such as 'Excellent' translated "
      "into a 9), or <b>estimated</b> (a plausible value set for lack of a "
      "source).",
      "Today: 35 % of fields are sourced, 40 % converted, <b>24 % estimated</b>. "
      "The two largest gaps are maintenance costs (estimated for 26 of 31 "
      "models) and purchase prices for the models added in the second round.",
      "See the <b>Data and sources</b> tab on each vehicle page for the "
      "breakdown."]),

    ("Why doesn't the app connect to Turo live?",
     ["Because Turo offers no public access to its data and its terms of "
      "service prohibit automated scraping.",
      "An early version simulated figures to make the trend arrows work. It was "
      "<b>removed</b>: a fake number displayed beside a real one always ends up "
      "being taken as real.",
      "Instead, the season indicator uses the demand calendar documented in the "
      "research, crossed with the current month. That is real, and it updates "
      "itself every month.",
      "If you want real rates, record what you see on Turo in the observations "
      "file (button in the sidebar). Thirty minutes a week is enough."]),

    ("What does 'break-even' mean?",
     ["It is the number of days you must rent the car out in a year just to "
      "cover your costs. Below that, you lose money.",
      "For example, a Sienna must be rented 85 days a year — about 7 days a "
      "month — before it starts earning anything. Everything beyond that is "
      "profit.",
      "The lower that number, the easier the vehicle is to make profitable. It "
      "is often more useful than the score: a threshold of 170 days means the "
      "car must be rented almost every second day."]),

    ("Why do almost all flips come out losing?",
     ["Because of a Quebec tax rule, and this is the most useful finding the "
      "tool produced.",
      "Since January 1, 2025, when you buy a car from a private seller, the "
      "sales tax is not computed on what you paid but on the <b>appraised "
      "value</b> from the Guide Hebdo — unless you paid more.",
      "In practice: you negotiate a $9,000 discount and still pay $910 in tax "
      "on those $9,000 you never spent.",
      "The consequence: you must negotiate <b>between 15 and 21 % below market "
      "value</b> depending on the model, just to break even. Below that, the "
      "deal loses money whatever the car.",
      "One important exception: a licensed dealer pays no sales tax on "
      "inventory. That changes the calculation entirely."]),

    ("Can I rely on this to buy a car?",
     ["To <b>rule options out</b>, yes. To <b>decide on a specific purchase</b>, "
      "no — not on its own.",
      "The tool compares models using general market data. It knows nothing "
      "about the specific car you are looking at: its service history, past "
      "accidents, true mileage, or the state of its transmission.",
      "Use it to narrow 31 models down to 3 or 4 candidates. Then: mechanical "
      "inspection, history report, test drive. No software replaces those three "
      "steps.",
      "The financial projections also rest partly on estimated formulas, "
      "notably insurance. Get real quotes before committing money."]),

    ("How do I put in my own numbers?",
     ["Three levels, from simplest to most complete.",
      "<b>1. The sliders</b> — on each vehicle page you can adjust the purchase "
      "price, daily rate, days rented and negotiated discount. Projections "
      "update immediately.",
      "<b>2. Your Turo observations</b> — sidebar, 'Market observations', "
      "button to create the file. You record the rates you actually see. The "
      "tool then compares your observation to the reference.",
      "<b>3. The database itself</b> — the file <b>donnees_voitures.py</b> "
      "holds every vehicle. You can correct a figure or add a model without "
      "touching the calculations or the display.",
      "All values and formulas used are documented in the project files."]),

    ],
}


def argent(montant, decimales=0, markdown=False):
    """
    Formate un montant en dollars canadiens.

    `markdown=True` echappe le symbole dollar : sans cela Streamlit interprete
    une paire de $ comme une formule LaTeX et fait disparaitre les deux
    symboles. Ne concerne que caption / info / warning / error / markdown.
    """
    texte = f"{montant:,.{decimales}f}".replace(",", " ")
    return texte + (r" \$" if markdown else " $")


def ordinal(rang):
    """
    Ordinal dans la langue courante.

    Le francais distingue seulement le premier rang (1re, puis 2e, 3e...),
    l'anglais a quatre suffixes selon le dernier chiffre, avec l'exception
    des nombres 11 a 13 qui prennent tous "th" (11th, 12th, 13th).
    """
    if lg.langue() == "fr":
        return "1<sup>re</sup>" if rang == 1 else f"{rang}<sup>e</sup>"
    if 11 <= rang % 100 <= 13:
        suffixe = "th"
    else:
        suffixe = {1: "st", 2: "nd", 3: "rd"}.get(rang % 10, "th")
    return f"{rang}<sup>{suffixe}</sup>"


def badge(niveau):
    couleurs = {"recherche": "#16a34a", "converti": "#ca8a04", "estime": "#dc2626"}
    cles = {"recherche": "badge_sourced", "converti": "badge_converti",
            "estime": "badge_estime"}
    c = couleurs.get(niveau, NEUTRE)
    return (f'<span class="badge" style="background:{c}1f;color:{c}">'
            f'{t(cles.get(niveau, niveau))}</span>')


def chip_signal(info):
    return (f'<span class="chip" title="{info["explication"]}" '
            f'style="background:{info["couleur"]}1a;color:{info["couleur"]}">'
            f'{info["icone"]} {info["libelle"]}</span>')


# =============================================================================
# ETAT ET NAVIGATION
# =============================================================================

st.session_state.setdefault("vue", "accueil")
st.session_state.setdefault("mode", "individuel")
st.session_state.setdefault("selection", None)


def aller_mode(mode_choisi):
    st.session_state.mode = mode_choisi
    st.session_state.vue = "tableau"
    st.session_state.selection = None


def accueil():
    st.session_state.vue = "accueil"
    st.session_state.selection = None


def ouvrir(n):
    st.session_state.selection = n


def fermer():
    st.session_state.selection = None


mois = sig.mois_courant()
observations, maj_obs = sig.charger_observations()
signaux = {nom(v): sig.signal(v, observations, mois) for v in VOITURES}


# =============================================================================
# PAGE D'ACCUEIL
# =============================================================================

def vue_accueil():
    st.html("<style>section[data-testid='stSidebar']{display:none}</style>")

    entete, langue_col = st.columns([5, 1])
    entete.html(
        '<div class="barre-marque anim" style="border:0;padding:0;margin:0">'
        '<div class="marque">' + logo_svg() + 'CarFlipper</div></div>')
    with langue_col:
        selecteur_langue("accueil")
    st.html('<div style="border-bottom:1px solid var(--trait);'
            'margin:.4rem 0 2.5rem"></div>')

    st.html(
        '<div class="hero">'
        f'<p class="kicker anim" style="animation-delay:.04s"><i></i>'
        f'{t("region_couverte", region=REGION)}</p>'
        f'<h1 class="anim" style="animation-delay:.12s">{t("hero_titre")}</h1>'
        f'<p class="intro anim" style="animation-delay:.22s">'
        f'{t("hero_intro", n=len(VOITURES), annees=sc.AGE_MAX + 1)}</p>'
        '</div>')
    st.write("")

    cadres = [("01", "individuel"), ("02", "turo"), ("03", "flip")]

    fleche = svg_en_image(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="11" '
        'height="11" fill="none" stroke="' + P["positif"] + '" stroke-width="3" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M5 10l7-7m0 0l7 7m-7-7v18"/></svg>', 11)

    for i, ((num, cle), col) in enumerate(
            zip(cadres, st.columns(3, gap="medium"))):
        meilleur, score = sc.classement(VOITURES, cle)[0]
        with col.container(border=True):
            st.html(
                f'<div class="tuile anim" style="animation-delay:{.3 + i * .09:.2f}s">'
                f'<div class="num">{num}</div><h3>{t("mode_" + cle)}</h3>'
                f'<p class="quoi">{t("cadre_" + cle)}</p>'
                f'<div class="vedette"><em>{t("premier_classement")}</em>'
                f'<div class="ligne"><b>{nom(meilleur)}</b>'
                f'<span class="pts">{fleche}{score}</span></div></div></div>')
            st.button(t("ouvrir_analyse"), key=f"go_{cle}", width="stretch",
                      type="primary", on_click=aller_mode, args=(cle,))

    en_saison = sum(1 for v in VOITURES
                    if sig.CALENDRIER[v["saison"]][mois] in ("pic", "hausse"))
    champs = sum(len(v["sources"]) for v in VOITURES)
    sourcees = sum(1 for v in VOITURES for n in v["sources"].values()
                   if n == "recherche")

    stats = [(t("stat_modeles"), len(VOITURES)),
             (t("stat_combinaisons"), len(VOITURES) * (sc.AGE_MAX + 1)),
             (t("stat_champs"), f"{sourcees}/{champs}"),
             (t("stat_saison", mois=lg.mois_nom(mois)), en_saison),
             (t("stat_simulees"), "0")]
    st.html('<div class="stats">'
            + '<div class="sep"></div>'.join(
                f'<div class="anim" style="animation-delay:{.6 + i * .05:.2f}s">'
                f'<div class="l">{libelle}</div><div class="v">{valeur}</div></div>'
                for i, (libelle, valeur) in enumerate(stats))
            + "</div>")

    # ---- Capacités -------------------------------------------------------
    st.html(f'<div class="section"><p class="eyebrow">{t("cap_eyebrow")}</p>'
            f'<h2>{t("cap_titre")}</h2>'
            f'<p class="chapeau">{t("cap_chapeau")}</p><div class="capacites">'
            + "".join(f'<article><h3>{t(f"cap{i}_titre")}</h3>'
                      f'<p>{t(f"cap{i}_texte")}</p></article>'
                      for i in range(1, 5))
            + "</div></div>")

    # ---- Sources ---------------------------------------------------------
    sources = ["Consumer Reports 2026", "Canadian Black Book 2026",
               "Équité Association", "Groupement des assureurs automobiles",
               "SAAQ", "Revenu Québec", "Agence du revenu du Canada", "Turo"]
    st.html(f'<div class="section"><p class="eyebrow">{t("src_eyebrow")}</p>'
            f'<h2>{t("src_titre")}</h2>'
            f'<p class="chapeau">{t("src_chapeau")}</p><div class="sources">'
            + "".join(f"<span>{s}</span>" for s in sources) + "</div></div>")

    # ---- Couverture ------------------------------------------------------
    st.html(f'<div class="section"><p class="eyebrow">{t("couv_eyebrow")}</p>'
            f'<h2>{t("couv_titre")}</h2>'
            f'<p class="chapeau">{t("couv_chapeau", region=REGION)}</p></div>')

    # ---- FAQ -------------------------------------------------------------
    st.html(f'<div class="section"><p class="eyebrow">{t("faq_eyebrow")}</p>'
            f'<h2>{t("faq_titre")}</h2>'
            f'<p class="chapeau">{t("faq_chapeau")}</p></div>')
    st.write("")

    for question, reponse in FAQ[lg.langue()]:
        with st.expander(question):
            for paragraphe in reponse:
                st.html(f'<p class="faq-r">{paragraphe}</p>')

    # ---- Limite ----------------------------------------------------------
    st.html(f'<div class="pied">{t("pied", n=len(VOITURES))}</div>')
    pied_legal()


def pied_legal():
    """Mentions obligatoires avant toute mise en ligne publique."""
    st.html(f'<div class="legal"><b>{t("legal_titre")}</b> — {t("legal_texte")}'
            f'<div class="rangee"><span>{t("legal_sources")}</span></div>'
            f'<div class="rangee"><span>© {sc.ANNEE_COURANTE} {MARQUE}</span>'
            f'<span>{t("legal_maj", annee=sc.ANNEE_COURANTE, mois=lg.mois_nom(mois).capitalize())}</span>'
            f'</div></div>')


# =============================================================================
# GRAPHIQUES
# =============================================================================

def radar_svg(sous_scores, couleur, taille=250):
    """
    Radar dessine en SVG. Chaque critere est un axe partant du centre ; on
    place un point a une distance proportionnelle au score, puis on relie.

    Les couleurs sont ecrites en dur (et non via `currentColor`) parce que le
    SVG est encapsule dans une balise <img> par svg_en_image : il n'a plus
    acces au style de la page. Le gris ardoise choisi reste lisible aussi bien
    sur fond clair que sur fond sombre.
    """
    cles = list(sous_scores)
    n = len(cles)
    cx = cy = taille / 2
    rayon = taille / 2 - 48
    trait = NEUTRE

    def pos(i, valeur, marge=0):
        angle = -math.pi / 2 + 2 * math.pi * i / n
        d = rayon * max(valeur, 0) / 100 + marge
        return cx + d * math.cos(angle), cy + d * math.sin(angle)

    grille = "".join(
        f'<polygon points="{points}" fill="none" stroke="{trait}" '
        f'stroke-opacity=".35" stroke-width="1"/>'
        for points in (" ".join(f"{x:.1f},{y:.1f}" for x, y in
                                (pos(i, niv * 100) for i in range(n)))
                       for niv in (.25, .5, .75, 1)))
    axes = "".join(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" '
                   f'stroke="{trait}" stroke-opacity=".35"/>'
                   for x, y in (pos(i, 100) for i in range(n)))

    etiquettes = ""
    for i, cle in enumerate(cles):
        lx, ly = pos(i, 100, marge=23)
        ancre = "middle" if abs(lx - cx) < 14 else ("start" if lx > cx else "end")
        etiquettes += (
            f'<text x="{lx:.1f}" y="{ly-4:.1f}" text-anchor="{ancre}" font-size="9" '
            f'font-family="system-ui,sans-serif" fill="{trait}">'
            f'{lg.critere(cle).split()[0]}</text>'
            f'<text x="{lx:.1f}" y="{ly+7:.1f}" text-anchor="{ancre}" font-size="10.5" '
            f'font-family="system-ui,sans-serif" font-weight="700" fill="{couleur}">'
            f'{sous_scores[cle]:.0f}</text>')

    sommets = [pos(i, sous_scores[c]) for i, c in enumerate(cles)]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {taille} {taille}" '
           f'width="{taille}" height="{taille}">{grille}{axes}'
           f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in sommets)}" '
           f'fill="{couleur}" fill-opacity=".2" stroke="{couleur}" '
           f'stroke-width="2" stroke-linejoin="round"/>'
           + "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.8" fill="{couleur}"/>'
                     for x, y in sommets) + etiquettes + "</svg>")
    return svg_en_image(svg, taille)


def graphe_contributions(contribs, poids):
    df = pd.DataFrame([{t("critere"): lg.critere(c),
                        t("obtenu"): round(contribs[c], 1),
                        t("maximum"): round(poids[c] * 100, 1)} for c in contribs])
    y = alt.Y(f'{t("critere")}:N', sort="-x", title=None,
              axis=alt.Axis(labelLimit=190))
    fond = alt.Chart(df).mark_bar(color=NEUTRE, opacity=.18, height=16,
                                  cornerRadius=3).encode(
        x=alt.X(f'{t("maximum")}:Q', title=t("points_sur_100")), y=y)
    barres = alt.Chart(df).mark_bar(height=16, cornerRadius=3).encode(
        x=f'{t("obtenu")}:Q', y=y,
        color=alt.Color(f'{t("obtenu")}:Q', legend=None,
                        scale=alt.Scale(scheme="blues", domainMin=0)),
        tooltip=[t("critere"), t("obtenu"), t("maximum")])
    return habiller((fond + barres).properties(height=len(df) * 32 + 24))


def graphe_postes(dico, titre=None):
    titre = titre or t("par_annee")
    df = pd.DataFrame([{t("poste"): k, t("montant"): round(v)}
                       for k, v in dico.items()])
    return habiller(alt.Chart(df).mark_bar(cornerRadius=3, height=18).encode(
        x=alt.X(f'{t("montant")}:Q', title=titre),
        y=alt.Y(f'{t("poste")}:N', sort="-x", title=None,
                axis=alt.Axis(labelLimit=190)),
        color=alt.Color(f'{t("montant")}:Q', legend=None,
                        scale=alt.Scale(scheme="oranges")),
        tooltip=[t("poste"), t("montant")]).properties(height=len(df) * 30 + 24))


# =============================================================================
# TABLEAU DE BORD
# =============================================================================

mode = st.session_state.mode


def barre_laterale():
    with st.sidebar:
        st.button(t("accueil"), on_click=accueil, width="stretch")
        selecteur_langue("barre")
        libelle = st.segmented_control(
            "Mode", [t("mode_" + k) for k in sc.MODES],
            default=t("mode_" + mode), width="stretch",
            label_visibility="collapsed")
        if libelle and libelle != t("mode_" + mode):
            st.session_state.mode = next(
                k for k in sc.MODES if t("mode_" + k) == libelle)
            st.rerun()

        with st.expander(t("filtres")):
            f = {
                "carrosserie": st.multiselect(
                    t("carrosserie"), sorted({v["carrosserie"] for v in VOITURES}),
                    format_func=lg.terme),
                "carburant": st.multiselect(
                    t("carburant"), sorted({v["carburant"] for v in VOITURES}),
                    format_func=lg.terme),
                "awd": st.checkbox(t("awd_seulement")),
                "budget": st.slider(t("budget_max"), 12000, 120000, 120000,
                                    1000, format="%d $"),
            }

        with st.expander(t("hypotheses")):
            if mode == "turo":
                plan = st.selectbox(t("plan_turo"), list(sc.PLANS_TURO))
                st.caption(sc.PLANS_TURO[plan]["description"])
                p = {"plan": plan,
                     "jours_par_mois": st.slider(t("jours_mois"), 1, 30, 12),
                     "km_par_location": st.slider(t("km_location"), 50, 600, 200, 25)}
            elif mode == "flip":
                p = {"mois_detention": st.slider(t("mois_detention"), 1, 12, 2),
                     "rabais_achat": st.slider(
                         t("rabais_achat"), 0, 45,
                         int(sc.RABAIS_ACHAT_DEFAUT * 100), 1, format="%d %%") / 100}
            else:
                p = {"km_par_an": st.slider(t("km_annee"), 5000, 40000, 15000, 1000)}

        with st.expander(t("releves")):
            if observations:
                st.success(t("releves_charges", n=len(observations))
                           + (f" — {maj_obs}" if maj_obs else ""))
                utiliser = st.toggle(t("utiliser_score"), value=True)
            else:
                st.caption(t("aucun_releve"))
                utiliser = False
                if st.button(t("creer_releves"), width="stretch"):
                    if sig.creer_modele_observations(VOITURES):
                        st.rerun()
            st.caption(t("note_turo_api"))
    return f, p, utiliser


filtres, params, utiliser_observes = ((None, None, False)
                                      if st.session_state.vue == "accueil"
                                      else barre_laterale())

@st.cache_data(show_spinner=False)
def _scores_caches(mode_choisi, cle_tarifs):
    """
    Les scores ne dependent que du mode et des tarifs observes. Les recalculer
    a chaque interaction (un curseur deplace, un filtre coche) est inutile.

    Le cache prend une CLE de tarifs plutot que le dictionnaire lui-meme :
    un dictionnaire n'est pas hachable et ferait echouer la mise en cache.
    """
    tarifs_reels = sig.tarifs_observes(observations) if cle_tarifs else None
    return {nom(v): sc.calculer_score(v, VOITURES, mode_choisi, tarifs_reels)
            for v in VOITURES}


if st.session_state.vue != "accueil":
    tarifs = sig.tarifs_observes(observations) if utiliser_observes else None
    scores = _scores_caches(mode, bool(utiliser_observes and observations))
    rangs = {n: i for i, (n, _) in enumerate(
        sorted(scores.items(), key=lambda p: p[1], reverse=True), start=1)}

    def passe(v):
        if filtres["carrosserie"] and v["carrosserie"] not in filtres["carrosserie"]:
            return False
        if filtres["carburant"] and v["carburant"] not in filtres["carburant"]:
            return False
        if filtres["awd"] and not any(t in v["traction"] for t in ("AWD", "4RM")):
            return False
        return v["prix_min"] <= filtres["budget"]

    visibles = sorted([v for v in VOITURES if passe(v)],
                      key=lambda v: scores[nom(v)], reverse=True)


# =============================================================================
# VUE DETAIL
# =============================================================================

def afficher_detail(v):
    n = nom(v)
    score = scores[n]
    libelle_tier, couleur = sc.tier(score)
    ss, contribs, poids = sc.detail_score(v, VOITURES, mode, tarifs)

    st.button(t("retour_liste"), on_click=fermer)

    specs = [lg.terme(v["carrosserie"]), lg.terme(v["carburant"]),
             lg.terme(v["traction"]), f'{v["places"]} {t("places")}',
             lg.terme(v["transmission"])]
    g, d = st.columns([3, 1])
    with g:
        st.html(f'<p class="titre-page">{n}</p>'
                f'<div class="specs">'
                + "".join(f"<span>{s}</span>" for s in specs)
                + f'</div><div style="margin-top:.55rem">'
                  f'{chip_signal(signaux[n])}</div>')
    with d:
        st.html(f'<div style="text-align:right"><div style="color:{couleur};'
                f'font-size:2.5rem;font-weight:800;letter-spacing:-.045em;'
                f'line-height:1;font-variant-numeric:tabular-nums">{score}'
                f'<span style="font-size:.9rem;opacity:.5">/100</span>'
                f'<div style="font-size:.6rem;font-weight:600;opacity:.45;'
                f'letter-spacing:.04em;margin-top:.3rem">'
                f'{lg.terme(libelle_tier).upper()} · {ordinal(rangs[n])} '
                f'{t("sur")} {len(VOITURES)}</div></div></div>')

    alerte = lg.vehicule(n, "alerte", v.get("alerte"))
    if alerte:
        st.html(f'<div class="note note-rouge"><b>{t("alerte")}</b> — {alerte}</div>')
    st.write("")

    apercu, millesimes, finances, donnees = st.tabs(
        [t("onglet_apercu"), t("onglet_annees"), t("onglet_finances"),
         t("onglet_donnees")])

    with apercu:
        c1, c2 = st.columns([1, 1.3])
        c1.html(radar_svg(ss, couleur))
        with c2:
            st.html('<div style="display:flex;align-items:center;gap:.45rem;'
                    'margin-bottom:.2rem"><b style="font-size:.88rem">'
                    f'{t("origine_score")}</b><span class="aide" '
                    f'title="{t("aide_score")}">?</span></div>')
            st.altair_chart(graphe_contributions(contribs, poids), width="stretch")
        st.write("")
        forts = lg.vehicule(n, "points_forts", v.get("points_forts", []))
        faibles = lg.vehicule(n, "points_faibles", v.get("points_faibles", []))
        a, b = st.columns(2)
        a.html(f'<div class="bloc bloc-ok"><h4>{t("points_forts")}</h4><ul>'
               + "".join(f'<li><span>✅</span><span>{p}</span></li>' for p in forts)
               + "</ul></div>")
        b.html(f'<div class="bloc bloc-ko"><h4>{t("points_faibles")}</h4><ul>'
               + "".join(f'<li><span>❌</span><span>{p}</span></li>' for p in faibles)
               + "</ul></div>")

    with millesimes:
        _millesimes(v)

    with finances:
        {"turo": _finances_turo, "flip": _finances_flip}.get(
            mode, _finances_individuel)(v)

    with donnees:
        _fiche_donnees(v)


def _millesimes(v):
    lignes, meilleur = sc.analyse_millesimes(v, mode, params)
    df = pd.DataFrame(lignes)
    libelle = lignes[0]["libelle_indicateur"]

    intro = {
        "individuel": "L'année la moins chère à POSSÉDER n'est pas le moins "
                      "cher a acheter. Un vehicule recent coute cher en "
                      "depreciation, un vieux coute cher en entretien. "
                      "L'optimum est entre les deux.",
        "turo": "Le prix d'achat s'effondre avec l'age, mais le tarif de "
                "location baisse beaucoup plus lentement : un locataire ne paie "
                "pas le double parce que la voiture a deux ans de moins. "
                "C'est cet écart de vitesse qui crée une année optimale.",
        "flip": "Les vieilles années offrent plus d'écart de prix donc "
                "plus de marge, mais leur remise en etat coute plus cher et la "
                "TVQ reste calculee sur la valeur estimative.",
    }[mode]
    st.caption(intro)

    prix_neuf = df[df.age == 0].iloc[0]
    ecart_prix = (1 - meilleur["prix"] / prix_neuf["prix"]) * 100
    detail = ""
    if mode == "turo":
        ecart_tarif = (1 - meilleur["tarif"] / prix_neuf["tarif"]) * 100
        detail = (f" Il coute {ecart_prix:.0f} % moins cher que l'année "
                  f"{prix_neuf['annee']}, mais ne se loue que {ecart_tarif:.0f} % "
                  f"moins cher — {meilleur['tarif']} $/jour contre "
                  f"{prix_neuf['tarif']} $/jour.")
    st.html(f'<div class="note note-verte"><b>Meilleure année à acheter : '
            f'{meilleur["annee"]}</b> — {argent(meilleur["prix"])}.{detail}</div>')
    st.write("")

    base = alt.Chart(df).encode(
        x=alt.X("annee:O", title="année du véhicule",
                axis=alt.Axis(labelAngle=0, labelFontSize=11)))
    prix = base.mark_bar(cornerRadiusEnd=3, color=NEUTRE, opacity=.42).encode(
        y=alt.Y("prix:Q", title="prix d'achat estime ($)"),
        tooltip=[alt.Tooltip("annee:O", title="Année"),
                 alt.Tooltip("prix:Q", title="Prix", format=",.0f"),
                 alt.Tooltip("entretien:Q", title="Entretien/an", format=",.0f")])
    surligne = base.mark_bar(cornerRadiusEnd=3, color="#16a34a").encode(
        y="prix:Q").transform_filter(alt.datum.optimal)
    courbe = base.mark_line(color="#2563eb", strokeWidth=2.5, point=alt.OverlayMarkDef(
        color="#2563eb", size=45)).encode(
        y=alt.Y("indicateur:Q", title=libelle,
                scale=alt.Scale(zero=(mode != "individuel"))),
        tooltip=[alt.Tooltip("annee:O", title="Année"),
                 alt.Tooltip("indicateur:Q", title=libelle, format=".1f")])
    st.altair_chart(
        habiller(alt.layer(prix + surligne, courbe).resolve_scale(y="independent")
                 .properties(height=340)), width="stretch")
    st.caption("Barres grises = prix d'achat (echelle de gauche). Barre verte = "
               "meilleure année. Ligne bleue = " + libelle.lower()
               + " (echelle de droite).")

    colonnes = {"annee": "Année", "age": "Âge", "prix": "Prix estime",
                "entretien": "Entretien/an"}
    if mode == "turo":
        colonnes |= {"tarif": "Tarif/jour", "benefice": "Benefice net/an",
                     "indicateur": "Rendement %"}
    elif mode == "flip":
        colonnes |= {"profit": "Profit/operation", "indicateur": "Rendement annualise %"}
    else:
        colonnes |= {"depreciation": "Depreciation/an", "cout_annuel": "Cout total/an"}

    table = df[list(colonnes)].rename(columns=colonnes)
    if mode == "individuel":
        table = table.drop(columns=[])
    st.dataframe(table.round(1), hide_index=True, width="stretch",
                 column_config={
                     "Prix estime": st.column_config.NumberColumn(format="%d $"),
                     "Entretien/an": st.column_config.NumberColumn(format="%d $"),
                     "Tarif/jour": st.column_config.NumberColumn(format="%d $"),
                     "Benefice net/an": st.column_config.NumberColumn(format="%d $"),
                     "Profit/operation": st.column_config.NumberColumn(format="%d $"),
                     "Depreciation/an": st.column_config.NumberColumn(format="%d $"),
                     "Cout total/an": st.column_config.NumberColumn(format="%d $"),
                 })

    st.html('<div class="note note-bleue"><b>Comment ces prix sont obtenus</b> — '
            "la courbe de dépréciation donne seulement la FORME de la chute "
            "(−20 % la première année, puis de moins en moins). Cette forme est "
            "ensuite recalée sur la fourchette réelle du rapport : l'année la "
            f'plus ancienne vaut exactement {argent(v["prix_min"])} et la plus '
            f'récente {argent(v["prix_max"])}. <b>Aucun prix n\'est inventé</b> : '
            "une fourchette documentée est répartie sur onze années. Pour passer "
            "à du prix réel, il faudrait des annonces datées.</div>")


def _fiche_donnees(v):
    n = nom(v)
    src_fiab = lg.vehicule(n, "fiabilite_source", v["fiabilite_source"])
    src_retention = lg.vehicule(n, "retention_source", v["retention_source"])
    src_vol = lg.vehicule(n, "vol_source", v["vol_source"])

    fd = sc.fiabilite_detail(v)
    if fd:
        ligne_fiab = (t("d_fiabilite"),
                     f"{fd['note']}/10 — {t('fiab_methode')}", "recherche")
    else:
        ligne_fiab = (t("d_fiabilite"), f"{v['fiabilite']}/10 — {src_fiab}",
                     v["sources"].get("fiabilite", "converti"))

    lignes = [
        (t("d_prix"), f"{v['prix_min']:,} $ – {v['prix_max']:,} $".replace(",", " "),
         v["sources"].get("prix", "estime")),
        (t("d_tarif"), f"{v['tarif_min']} – {v['tarif_max']} $/jour",
         v["sources"].get("tarif", "estime")),
        ligne_fiab,
        (t("d_retention"), f"{v['retention_valeur']}/10 — {src_retention}",
         v["sources"].get("retention_valeur", "converti")),
        (t("d_vol"), f"{v['risque_vol']}/10 — {src_vol}"
         + (" · " + t("vols_an", n=f"{v['vols_annuels']:,}".replace(",", " "))
            if v.get("vols_annuels") else ""),
         v["sources"].get("risque_vol", "converti")),
        (t("d_entretien"), f"{v['cout_entretien']} $ {t('neuf')}",
         v["sources"].get("cout_entretien", "estime")),
        (t("d_conso"),
         f"{v['conso_L_100km']} L/100 km" if v["conso_L_100km"] else t("electrique"),
         "recherche"),
        (t("d_saison"),
         {"ete": t("saison_ete_long"), "hiver": t("saison_hiver_long"),
          "toute_annee": t("saison_stable_long")}[v["saison"]], "recherche"),
    ]
    st.html('<table class="fiche">' + "".join(
        f"<tr><td>{k}</td><td>{val}</td><td>{badge(src)}</td></tr>"
        for k, val, src in lignes) + "</table>")
    if v.get("notes"):
        st.caption(lg.vehicule(n, "notes", v["notes"]))

    st.write("")
    with st.expander(t("fiab_methode")):
        if not fd:
            st.caption(t("fiab_aucun_historique"))
        else:
            st.html(f'<p class="faq-r">{t("fiab_intro")}</p>')
            if fd["provisoire"]:
                st.warning(t("fiab_provisoire", n=fd["annees_observees"]))
            st.caption(t("fiab_total", n=fd["total_rappels"],
                        annees=fd["annees_observees"]))

            rep = fd["repartition"]
            lignes_rep = [
                (t("fiab_urgent"), rep["urgent"]),
                (t("fiab_critique"), rep["critique"]),
                (t("fiab_securite"), rep["securite"]),
                (t("fiab_autre"), rep["autre"] + rep["distance"]),
            ]
            df_rep = pd.DataFrame(lignes_rep, columns=[t("poste"), t("montant")])
            df_rep = df_rep[df_rep[t("montant")] > 0]
            if not df_rep.empty:
                st.dataframe(df_rep, hide_index=True, width="stretch")


def _finances_individuel(v):
    prix = st.slider("Prix d'achat retenu", v["prix_min"], v["prix_max"],
                     prix_moyen(v), 500, format="%d $", key="p_ind")
    postes = sc.cout_possession_annuel(v, prix, params["km_par_an"])
    total = postes.pop("TOTAL")
    c = st.columns(3)
    c[0].metric("Cout total annuel", argent(total), border=True,
                help="Depreciation + entretien + assurance + energie.")
    c[1].metric("Par mois", argent(total / 12), border=True)
    c[2].metric("Par kilometre", f"{total / params['km_par_an']:.2f} $", border=True,
                help="Cout total divise par le kilometrage annuel.")
    st.altair_chart(graphe_postes(postes), width="stretch")
    st.caption("La dépréciation est calculée à partir de la note de valeur à la "
               "revente, et l'assurance à partir d'une formule d'estimation. "
               "Ce sont des estimations, pas de vraies soumissions.")


def _finances_turo(v):
    obs = signaux[nom(v)].get("observation")
    defaut = obs["tarif"] if obs else tarif_moyen(v)
    c1, c2 = st.columns(2)
    tarif = c1.slider("Tarif journalier", max(v["tarif_min"] - 20, 10),
                      v["tarif_max"] + 60, int(defaut), 5, format="%d $", key="t_turo")
    prix = c2.slider("Prix d'achat retenu", v["prix_min"], v["prix_max"],
                     prix_moyen(v), 500, format="%d $", key="p_turo")
    r = sc.simulation_turo(v, prix_achat=prix, tarif_jour=tarif,
                           jours_par_mois=params["jours_par_mois"],
                           plan=params["plan"],
                           km_par_location=params["km_par_location"])
    m = st.columns(4)
    m[0].metric("Revenu brut annuel", argent(r["revenu_brut"]), border=True,
                help="Tarif journalier x jours loues, avant toute charge.")
    m[1].metric("Benefice net", argent(r["benefice_net"]),
                f"{r['marge']:.0f} % de marge", border=True,
                help="Apres commission Turo, entretien, assurance commerciale, "
                     "depreciation et nettoyage.")
    m[2].metric("Rendement sur capital", f"{r['rendement']:.1f} %", border=True,
                help="Benefice net divise par le prix d'achat. A comparer au "
                     "rendement d'un placement.")
    m[3].metric("Retour sur investissement",
                f"{r['retour_annees']:.1f} ans" if r["retour_annees"] else "jamais",
                border=True, help="Annees pour recuperer le capital investi, "
                                  "depreciation exclue du calcul de tresorerie.")
    st.altair_chart(graphe_postes(r["charges"]), width="stretch")

    if r["seuil_jours"]:
        atteint = params["jours_par_mois"] * 12 >= r["seuil_jours"]
        st.html(f'<div class="note note-{"verte" if atteint else "rouge"}">'
                f'<b>Seuil de rentabilite : {r["seuil_jours"]:.0f} jours par annee</b> '
                f'({r["seuil_jours"]/12:.1f} par mois). Ton hypothese : '
                f'{r["jours_annuels"]} jours.</div>')
    if r["assujetti_tps_tvq"]:
        st.warning(f"Revenus bruts de {argent(r['revenu_brut'], markdown=True)} : "
                   f"au-dela de {argent(sc.SEUIL_INSCRIPTION_TPS_TVQ, markdown=True)}, "
                   f"l'inscription aux fichiers TPS/TVQ devient obligatoire.")
    if r["depasse_plafond_couverture"]:
        st.error(f"Valeur au-dessus du plafond de couverture Turo de "
                 f"{argent(sc.PLAFOND_VALEUR_TURO, markdown=True)}.")

    with st.expander("Traitement fiscal — deduction pour amortissement"):
        dpa = sc.deduction_amortissement(v, prix, premiere_annee=True)
        st.markdown(f"**{dpa['categorie']}**")
        d = st.columns(3)
        d[0].metric("Plafond de cout", argent(dpa["plafond"]))
        d[1].metric("Taux 1re annee", f"{dpa['taux_applique']:.0%}")
        d[2].metric("Deduction 1re annee", argent(dpa["deduction"]))
        if dpa["cout_non_amortissable"]:
            st.warning(f"{argent(dpa['cout_non_amortissable'], markdown=True)} du prix "
                       f"depassent le plafond et ne pourront JAMAIS etre amortis.")
        st.caption("Turo declare les revenus des hotes a l'ARC depuis 2024. "
                   "La deduction s'applique au prorata du kilometrage locatif.")


def _finances_flip(v):
    st.caption("On part de la valeur de marche d'UN exemplaire precis, puis on achete "
               "en dessous grace a la negociation. Le profit vient de l'ecart de "
               "negociation — pas de l'ecart entre une 2016 de base et une 2024 haut "
               "de gamme, qui ne sont pas la meme voiture.")
    valeur = st.slider("Valeur de marche de l'exemplaire vise", v["prix_min"],
                       v["prix_max"], prix_moyen(v), 500, format="%d $", key="m_flip")
    rabais = params["rabais_achat"]
    r = sc.simulation_flip(v, valeur_marche=valeur, rabais_achat=rabais,
                           mois_detention=params["mois_detention"])
    m = st.columns(4)
    m[0].metric("Profit par operation", argent(r["profit"]),
                f"{r['marge_pct']:.1f} % du prix de revente", border=True)
    m[1].metric("Capital immobilise", argent(r["capital_immobilise"]), border=True,
                help="Achat + TVQ + remise en etat. C'est l'argent reellement "
                     "bloque pendant l'operation.")
    m[2].metric("Rendement par operation", f"{r['rendement_operation']:.1f} %",
                border=True)
    m[3].metric("Rendement annualise", f"{r['rendement_annualise']:.1f} %",
                f"{r['rotations_par_an']:.0f} rotations/an", border=True,
                help="Rendement par operation multiplie par le nombre de "
                     "rotations possibles dans l'annee.")
    st.caption(f"Achat a {argent(r['prix_achat'], markdown=True)} · revente a "
               f"{argent(r['prix_revente'], markdown=True)} (valeur de marche moins "
               f"{sc.DECOTE_REVENTE_RAPIDE:.0%} pour vendre vite) · rabais "
               f"negocie {rabais:.0%}, ajustable dans la barre laterale")
    st.altair_chart(graphe_postes(r["couts"], "$ par operation"), width="stretch")

    seuil = r["rabais_seuil"]
    if seuil is not None:
        viable = rabais >= seuil
        st.html(f'<div class="note note-{"verte" if viable else "rouge"}">'
                f'<b>{"Operation viable" if viable else "Operation perdante"}</b> — '
                f'il faut negocier au moins <b>{seuil:.0%}</b> sous la valeur de '
                f'marche, soit {argent(seuil * valeur)}, pour couvrir les '
                f'{argent(r["frais_fixes"])} de frais fixes. '
                f'Ton hypothese : {rabais:.0%}.</div>')
    taxes = r["taxes"]
    if taxes["surtaxe"] > 50:
        st.error(f"**Piege fiscal SAAQ — le facteur qui tue la plupart des flips** : "
                 f"tu paies la TVQ sur {argent(taxes['base_taxable'], markdown=True)} "
                 f"(valeur estimative du Guide Hebdo) alors que tu n'as deboursé que "
                 f"{argent(taxes['prix_paye'], markdown=True)}. Ton rabais de "
                 f"{argent(taxes['base_taxable'] - taxes['prix_paye'], markdown=True)} "
                 f"te coute quand meme {argent(taxes['surtaxe'], markdown=True)} de "
                 f"taxe sur de l'argent jamais depense.")
    st.caption("Depuis le 1er janvier 2025, la TVQ entre particuliers se calcule sur la "
               "valeur estimative du Guide Hebdo, sauf si le prix paye est superieur, "
               "pour tout vehicule de 14 ans ou moins. Ce modele suppose un flip entre "
               "PARTICULIERS : un commercant licencie ne paie pas la TVQ sur son "
               "inventaire, ce qui change toute l'equation.")


# =============================================================================
# VUES LISTE
# =============================================================================

def carte(v, colonne):
    n = nom(v)
    score = scores[n]
    _, couleur = sc.tier(score)
    _, meilleur = sc.analyse_millesimes(v, mode, params)

    mesures = [
        (t("prix"), f'{v["prix_min"] // 1000}–{v["prix_max"] // 1000} k$'),
        (t("location"), f'{v["tarif_min"]}–{v["tarif_max"]} $/j'),
        (t("risque_vol_court"), f'{v["risque_vol"]}/10'),
    ]
    tags = [lg.terme(v["carrosserie"]), lg.terme(v["traction"]),
            lg.terme(v["carburant"])]

    with colonne.container(border=True):
        st.html(
            f'<div class="v-head"><p class="v-nom">{n}</p>'
            f'<div class="v-score" style="color:{couleur}">{score}'
            f'<span>/100</span></div></div>'
            f'<div class="v-tags">'
            + "".join(f'<span style="background:{couleur}14"><i>{t}</i></span>'
                      for t in tags)
            + f'</div>'
            f'<div class="v-bar"><i style="width:{score}%;background:{couleur}"></i></div>'
            f'{chip_signal(signaux[n])}'
            f'<div class="v-mesures">'
            + "".join(f"<div><em>{lib}</em><b>{val}</b></div>"
                      for lib, val in mesures)
            + f'<div><em>{t("meilleure_annee")}</em>'
              f'<b style="color:{couleur}">{meilleur["annee"]}</b></div>'
            + "</div>")
        st.button(t("voir_detail"), key=f"b_{n}", width="stretch",
                  on_click=ouvrir, args=(n,))


def vue_explorer():
    st.caption(f"{len(visibles)} vehicule(s) sur {len(VOITURES)}, classes par score. "
               "Clique n'importe ou sur une carte pour l'ouvrir. Survole la "
               "pastille de saison pour savoir pourquoi elle pointe dans ce sens.")
    for i in range(0, len(visibles), 4):
        for v, col in zip(visibles[i:i + 4], st.columns(4)):
            carte(v, col)


def vue_classement():
    df = pd.DataFrame([{
        "#": rangs[nom(v)], "Vehicule": nom(v), "Score": scores[nom(v)],
        "Saison": signaux[nom(v)]["icone"], "Carrosserie": v["carrosserie"],
        "Prix median": prix_moyen(v), "Tarif/jour": tarif_moyen(v),
        "Fiabilite": v["fiabilite"], "Retention": v["retention_valeur"],
        "Vol": v["risque_vol"], "Entretien": v["cout_entretien"],
    } for v in visibles])
    st.dataframe(df, hide_index=True, height=520, width="stretch", column_config={
        "Score": st.column_config.ProgressColumn("Score", min_value=0,
                                                 max_value=100, format="%d"),
        "Prix median": st.column_config.NumberColumn(format="%d $"),
        "Tarif/jour": st.column_config.NumberColumn(format="%d $"),
        "Entretien": st.column_config.NumberColumn(format="%d $"),
        "Fiabilite": st.column_config.ProgressColumn("Fiabilite", min_value=0,
                                                     max_value=10, format="%d"),
        "Vol": st.column_config.ProgressColumn("Vol (10 = pire)", min_value=0,
                                               max_value=10, format="%d")})

    st.markdown("#### Prix d'acquisition contre score")
    nuage = pd.DataFrame([{
        "Vehicule": nom(v), "Prix median": prix_moyen(v), "Score": scores[nom(v)],
        "Tarif/jour": tarif_moyen(v), "Carrosserie": v["carrosserie"]}
        for v in visibles])
    st.altair_chart(habiller(alt.Chart(nuage).mark_circle(
        opacity=.75, stroke="white", strokeWidth=.7).encode(
        x=alt.X("Prix median:Q", title="prix d'acquisition median ($)",
                scale=alt.Scale(zero=False)),
        y=alt.Y("Score:Q", scale=alt.Scale(domain=[0, 100]),
                title=f"score {sc.MODES[mode]['libelle'].lower()}"),
        size=alt.Size("Tarif/jour:Q", legend=None, scale=alt.Scale(range=[70, 850])),
        color=alt.Color("Carrosserie:N", legend=alt.Legend(
            orient="bottom", columns=3, labelFontSize=10, title=None)),
        tooltip=["Vehicule", "Score", "Prix median", "Tarif/jour"]
    ).properties(height=400).interactive()), width="stretch")
    st.caption("Taille des bulles = tarif journalier. En haut a gauche : les "
               "meilleurs rapports qualite-prix.")


def vue_comparer():
    noms = [nom(v) for v in visibles]
    choix = st.multiselect("Vehicules a comparer", noms, default=noms[:3],
                           max_selections=4)
    if len(choix) < 2:
        st.info("Choisis au moins deux vehicules.")
        return
    selection = [v for v in VOITURES if nom(v) in choix]
    for v, col in zip(selection, st.columns(len(selection))):
        n = nom(v)
        _, couleur = sc.tier(scores[n])
        ss, _, _ = sc.detail_score(v, VOITURES, mode, tarifs)
        with col:
            st.html(f'<p class="carte-nom">{n}</p><div class="carte-score" '
                    f'style="color:{couleur}">{scores[n]}'
                    f'<small>/100 · {ordinal(rangs[n])}</small></div>')
            st.html(radar_svg(ss, couleur, taille=205))

    st.markdown("#### Comparaison chiffree")
    st.dataframe(pd.DataFrame([{"Critere": lib, **{nom(v): f(v) for v in selection}}
                               for lib, f in [
        ("Score", lambda v: scores[nom(v)]),
        ("Rang", lambda v: rangs[nom(v)]),
        ("Meilleure année à acheter", lambda v: sc.analyse_millesimes(v, mode, params)[1]["annee"]),
        ("Prix de cette année ($)",
         lambda v: sc.analyse_millesimes(v, mode, params)[1]["prix"]),
        ("Tarif median ($/jour)", tarif_moyen),
        ("Fiabilite /10", lambda v: v["fiabilite"]),
        ("Retention /10", lambda v: v["retention_valeur"]),
        ("Risque de vol /10", lambda v: v["risque_vol"]),
        ("Entretien ($/an)", lambda v: v["cout_entretien"]),
        ("Places", lambda v: v["places"]),
        ("Dispersion du marche (%)", lambda v: round(sc.dispersion_marche(v))),
        ("Liquidite /10", sc.liquidite),
        ("Part de l'annee exploitable", lambda v: f"{sc.facteur_saison(v):.0%}"),
    ]]), hide_index=True, width="stretch")

    st.markdown("#### " + {"turo": "Benefice net annuel",
                           "flip": "Profit annualise",
                           "individuel": "Cout de possession annuel"}[mode])
    if mode == "turo":
        donnees = [(nom(v), sc.simulation_turo(
            v, jours_par_mois=params["jours_par_mois"], plan=params["plan"],
            km_par_location=params["km_par_location"])["benefice_net"])
            for v in selection]
    elif mode == "flip":
        donnees = [(nom(v), sc.simulation_flip(
            v, mois_detention=params["mois_detention"],
            rabais_achat=params["rabais_achat"])["profit_annualise"])
            for v in selection]
    else:
        donnees = [(nom(v), -sc.cout_possession_annuel(
            v, km_par_an=params["km_par_an"])["TOTAL"]) for v in selection]
    df = pd.DataFrame(donnees, columns=["Vehicule", "Montant"])
    st.altair_chart(habiller(alt.Chart(df).mark_bar(cornerRadius=4, height=30).encode(
        x=alt.X("Montant:Q", title="$ par annee"),
        y=alt.Y("Vehicule:N", sort="-x", title=None),
        color=alt.condition(alt.datum.Montant > 0, alt.value(P["positif"]),
                            alt.value("#dc2626")),
        tooltip=["Vehicule", "Montant"]
    ).properties(height=len(df) * 44 + 24)), width="stretch")


# =============================================================================
# ASSEMBLAGE
# =============================================================================

if st.session_state.vue == "accueil":
    vue_accueil()
elif st.session_state.selection:
    vehicule = next((v for v in VOITURES if nom(v) == st.session_state.selection), None)
    if vehicule:
        afficher_detail(vehicule)
    else:
        fermer()
        st.rerun()
else:
    en_saison = sum(1 for v in VOITURES
                    if sig.CALENDRIER[v["saison"]][mois] in ("pic", "hausse"))
    st.html('<div class="barre-marque" style="padding-bottom:1.4rem;'
            'margin-bottom:1.8rem">'
            '<div class="marque">' + logo_svg() + ''
            'CarFlipper</div>'
            f'<div class="droite">{REGION} · '
            f'{lg.mois_nom(mois).capitalize()} {sc.ANNEE_COURANTE}</div></div>')
    g, d = st.columns([3, 1.1])
    g.html(f'<p class="titre-page">{t("mode_" + mode)}</p>'
           f'<p class="sous-titre">'
           f'{t("sous_titre_tableau", n=len(VOITURES), annees=sc.AGE_MAX + 1)}</p>')
    d.html(f'<div style="text-align:right;font-size:.77rem;color:var(--attenue);'
           f'padding-top:.45rem">{t("en_saison", n=en_saison)}</div>')
    st.write("")

    onglets = st.tabs([t("onglet_explorer"), t("onglet_classement"),
                       t("onglet_comparer")])
    with onglets[0]:
        vue_explorer()
    with onglets[1]:
        vue_classement()
    with onglets[2]:
        vue_comparer()
    pied_legal()
