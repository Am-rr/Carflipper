package app.photogemini

import android.accessibilityservice.AccessibilityService
import android.view.KeyEvent
import android.view.accessibility.AccessibilityEvent

/**
 * Service d'accessibilité utilisé UNIQUEMENT pour capter les boutons de volume,
 * même quand une autre appli est au premier plan ou que l'écran est verrouillé.
 * Il ne lit pas le contenu de l'écran.
 *
 * Quand le système est activé, le bouton choisi est "consommé" : il ne change plus le volume.
 * Désactive le système (tuile ou notification) pour retrouver le volume normal.
 */
class VolumeKeyService : AccessibilityService() {

    override fun onKeyEvent(event: KeyEvent): Boolean {
        if (!CaptureService.running) return false // système désactivé : comportement normal
        val target = if (Prefs.useVolumeUp(this)) KeyEvent.KEYCODE_VOLUME_UP else KeyEvent.KEYCODE_VOLUME_DOWN
        if (event.keyCode != target) return false
        if (event.action == KeyEvent.ACTION_DOWN && event.repeatCount == 0) {
            CaptureService.requestCapture()
        }
        return true
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {}

    override fun onInterrupt() {}
}
