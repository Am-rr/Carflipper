# Photo → Gemini

Appli Android : un appui sur **Volume +** (ou −) prend une photo **silencieuse, sans flash**, l'envoie
à **Gemini** avec une consigne fixe, puis **lit la réponse à voix haute** (sur le Bluetooth si connecté).

## Obtenir l'appli (APK)
1. Sur GitHub : onglet **Actions → Build Android APK → Run workflow**.
2. Quand c'est fini, télécharge l'artefact `photo-gemini-debug-apk`, dézippe, copie `app-debug.apk` sur le téléphone et installe-le
   (autorise l'installation depuis ce navigateur / gestionnaire de fichiers).

Ou ouvre le dossier `android-photo-gemini` dans Android Studio et lance « Run ».

## Mise en route (une seule fois)
1. Crée une clé API gratuite : https://aistudio.google.com/apikey et colle-la dans l'appli.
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
- « Nouvelle conversation » efface la mémoire des photos précédentes.

## À savoir
- La « conversation » est celle de l'appli avec l'API Gemini (elle garde les 8 derniers échanges). Elle n'apparaît **pas** dans l'appli Gemini.
- Écran éteint : selon Android, les boutons de volume peuvent ne pas être captés. À tester sur ton Pixel. Écran allumé (même verrouillé) c'est le cas le plus fiable.
- Active le système **depuis l'appli ou la tuile** (pas depuis un autre programme) : Android n'autorise la caméra en arrière-plan qu'à cette condition.
- Désactive l'optimisation de batterie pour l'appli si le service est tué en arrière-plan.
- Avec l'offre gratuite de l'API, Google peut utiliser les photos envoyées pour améliorer ses modèles : évite les documents sensibles.
- Ne photographie pas des personnes à leur insu : c'est illégal dans de nombreux pays.
- Le modèle par défaut est `gemini-2.5-flash` ; il se change dans l'appli si Google le retire.
