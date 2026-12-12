package app.photogemini

import android.media.AudioManager
import android.media.ToneGenerator
import android.os.Handler
import android.os.HandlerThread

/**
 * Petit bip discret, répété pendant que Gemini réfléchit :
 * on sait que ça travaille, même téléphone en poche. Le son passe par le Bluetooth comme la réponse.
 */
class WaitingSound {

    private val thread = HandlerThread("waiting-sound").also { it.start() }
    private val handler = Handler(thread.looper)
    private var tone: ToneGenerator? = null

    private val tick = object : Runnable {
        override fun run() {
            try {
                val t = tone ?: ToneGenerator(AudioManager.STREAM_MUSIC, VOLUME).also { tone = it }
                t.startTone(ToneGenerator.TONE_PROP_BEEP, 60)
            } catch (_: Exception) {
                // son indisponible : tant pis, ce n'est qu'un confort
            }
            handler.postDelayed(this, INTERVAL_MS)
        }
    }

    fun start() {
        handler.removeCallbacks(tick)
        handler.postDelayed(tick, FIRST_DELAY_MS)
    }

    fun stop() {
        handler.removeCallbacks(tick)
    }

    fun release() {
        stop()
        handler.post {
            tone?.release()
            tone = null
        }
        thread.quitSafely()
    }

    private companion object {
        const val VOLUME = 30 // sur 100 : discret
        const val FIRST_DELAY_MS = 700L
        const val INTERVAL_MS = 1400L
    }
}
