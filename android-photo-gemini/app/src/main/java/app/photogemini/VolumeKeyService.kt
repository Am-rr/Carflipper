package app.photogemini

import android.accessibilityservice.AccessibilityService
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.view.KeyEvent
import android.view.accessibility.AccessibilityEvent

/**
 * Service d'accessibilité utilisé UNIQUEMENT pour capter les boutons de volume,
 * même quand une autre appli est au premier plan ou que l'écran est verrouillé.
 * Il ne lit pas le contenu de l'écran.
 *
 * Quand le système est activé, le bouton choisi est "consommé" : il ne change plus le volume.
 * - 1 appui  → photo (après un court délai, le temps de voir si un 2e appui arrive)
 * - 2 appuis rapides → répète la dernière réponse
 * Désactive le système (tuile ou notification) pour retrouver le volume normal.
 */
class VolumeKeyService : AccessibilityService() {

    private val handler = Handler(Looper.getMainLooper())
    private var lastPress = 0L
    private val singlePress = Runnable { CaptureService.requestCapture() }

    override fun onKeyEvent(event: KeyEvent): Boolean {
        if (!CaptureService.running) return false // système désactivé : comportement normal
        val target = if (Prefs.useVolumeUp(this)) KeyEvent.KEYCODE_VOLUME_UP else KeyEvent.KEYCODE_VOLUME_DOWN
        if (event.keyCode != target) return false
        if (event.action == KeyEvent.ACTION_DOWN && event.repeatCount == 0) onPress()
        return true
    }

    private fun onPress() {
        val now = SystemClock.uptimeMillis()
        if (now - lastPress < DOUBLE_PRESS_MS) {
            handler.removeCallbacks(singlePress)
            lastPress = 0
            CaptureService.repeatLast()
        } else {
            lastPress = now
            handler.postDelayed(singlePress, DOUBLE_PRESS_MS)
        }
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {}

    override fun onInterrupt() {}

    private companion object {
        const val DOUBLE_PRESS_MS = 350L
    }
}
