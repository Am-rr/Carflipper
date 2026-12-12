# Photo → Gemini

Appli Android : un appui sur **Volume +** (ou −) prend une photo **silencieuse, sans flash**, l'envoie
à **Gemini** avec une consigne fixe, puis **lit la réponse à voix haute** (sur le Bluetooth si connecté).

## Obtenir l'appli (APK)
Sur le téléphone, ouvre ce lien dans Chrome, puis ouvre le fichier téléchargé :
https://github.com/Am-rr/Carflipper/releases/latest/download/PhotoGemini.apk

Chaque modification poussée dans `android-photo-gemini/` recompile l'APK automatiquement (GitHub Actions)
et publie une Release `apk-N`.

## Mises à jour
- L'appli vérifie GitHub à chaque ouverture. S'il y a une version plus récente, une carte orange
  « Nouvelle version disponible » apparaît : télécharge, ouvre le fichier, « Mettre à jour ».
- Android demande toujours ce dernier tap : une appli installée à la main ne peut pas se mettre à jour en silence.
- Les réglages (clé, consigne…) sont gardés, car toutes les versions sont signées avec la même clé
  (`app/signing/photogemini.p12`). Cette clé est publique dans ce dépôt : n'installe l'APK que depuis le lien ci-dessus.

## Mise en route (une seule fois)
1. Crée une clé API gratuite : https://aistudio.google.com/apikey (bouton « Copier la clé ») et colle-la dans l'appli.
2. Bouton **« Autoriser caméra et notifications »** → accepte.
3. **Réglages Android → Applications → Photo → Gemini → ⋮ (en haut à droite) → « Autoriser les paramètres restreints »**
   (Android 13+ bloque l'accessibilité pour les applis installées à la main tant que tu ne fais pas ça).
4. Bouton **« Autoriser les boutons de volume »** → active « Photo → Gemini » dans les services d'accessibilité.
   Ce service ne sert qu'à détecter le bouton de volume ; il ne lit pas l'écran.
5. Écris ta consigne, choisis Volume + ou −, enregistre.

## Utilisation
- **Activer / désactiver** : interrupteur dans l'appli, tuile « Photo → Gemini » des réglages rapides, ou bouton « Désactiver » de la notification.
- Quand c'est activé (notification visible), le bouton de volume choisi **ne règle plus le volume** : il prend la photo.
- Une vibration courte confirme la photo (désactivable). La réponse s'affiche aussi dans la notification.
- **Double appui rapide** sur le bouton : Gemini répète sa dernière réponse (un appui simple attend 0,35 s pour faire la différence).
- Un **petit bip** discret toutes les 1,4 s pendant que Gemini réfléchit (désactivable).
- **Historique** : les 30 dernières photos et réponses, gardées uniquement sur le téléphone (bouton « Effacer »).
- « Nouvelle conversation » efface la mémoire des photos précédentes.

## Voix
- **Gemini · naturelle** (par défaut) : modèle `gemini-3.8-flash-lite-tts`, gratuit avec la clé AI Studio. Le son est joué
  au fur et à mesure qu'il arrive (≈ 1 s de plus avant de parler). Plusieurs timbres au choix (Achird, Kore, Charon…).
- **Téléphone · instantanée** : synthèse vocale Android ; l'appli choisit la plus belle voix installée.
  Pour de meilleures voix : Réglages → Accessibilité → Sortie de la synthèse vocale → Google → Installer les données vocales.
- Si la voix Gemini échoue (réseau, quota gratuit atteint), l'appli passe automatiquement à la voix du téléphone.
- Gemini reçoit la consigne de répondre « comme à l'oral » (phrases courtes, sans listes ni symboles). Vitesse réglable de 0,7× à 1,5×.

## Modèle Gemini
- Par défaut : `gemini-4-hydrogen` (gratuit avec une clé AI Studio), avec une réflexion « basse » pour répondre vite.
- Raccourcis dans l'appli : 4 Hydrogen, 3.8 Flash, 3.5 Flash-Lite (gratuits) et 4 Neon (payant : facturation Google requise).
- On peut taper n'importe quel autre nom de modèle. `gemini-2.5-flash` est fermé aux nouvelles clés depuis le 1er décembre 2026 :
  l'appli le remplace automatiquement par le modèle par défaut.

## À savoir
- La « conversation » est celle de l'appli avec l'API Gemini (elle garde les 8 derniers échanges). Elle n'apparaît **pas** dans l'appli Gemini.
- Écran éteint : selon Android, les boutons de volume peuvent ne pas être captés. À tester sur ton Pixel. Écran allumé (même verrouillé) c'est le cas le plus fiable.
- Active le système **depuis l'appli ou la tuile** (pas depuis un autre programme) : Android n'autorise la caméra en arrière-plan qu'à cette condition.
- Désactive l'optimisation de batterie pour l'appli si le service est tué en arrière-plan.
- Avec l'offre gratuite de l'API, Google peut utiliser les photos envoyées pour améliorer ses modèles : évite les documents sensibles.
- Ne photographie pas des personnes à leur insu : c'est illégal dans de nombreux pays.
