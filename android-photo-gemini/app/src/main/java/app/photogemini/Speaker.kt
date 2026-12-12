package app.photogemini

import android.content.Context
import android.media.AudioAttributes
import android.speech.tts.TextToSpeech
import java.util.Locale

/**
 * Lit un texte à voix haute. Android envoie automatiquement le son vers
 * l'appareil Bluetooth connecté (écouteurs, enceinte, voiture).
 */
class Speaker(context: Context) {

    private var tts: TextToSpeech? = null
    private var ready = false
    private var pending: String? = null

    init {
        tts = TextToSpeech(context.applicationContext) { status ->
            synchronized(this) {
                if (status == TextToSpeech.SUCCESS) {
                    tts?.setAudioAttributes(
                        AudioAttributes.Builder()
                            .setUsage(AudioAttributes.USAGE_MEDIA)
                            .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                            .build(),
                    )
                    tts?.setLanguage(Locale.getDefault())
                    ready = true
                    pending?.let { doSpeak(it) }
                    pending = null
                }
            }
        }
    }

    @Synchronized
    fun speak(text: String) {
        if (!ready) {
            pending = text
            return
        }
        doSpeak(text)
    }

    @Synchronized
    fun stop() {
        pending = null
        tts?.stop()
    }

    @Synchronized
    fun shutdown() {
        tts?.stop()
        tts?.shutdown()
        tts = null
        ready = false
    }

    private fun doSpeak(text: String) {
        val clean = text
            .replace(Regex("https?://\\S+"), " lien ")
            .replace(Regex("[*#`_>~]"), "")
            .replace(Regex("\\s+"), " ")
            .trim()
            .take(3500) // limite du moteur vocal : ~4000 caractères
        if (clean.isNotEmpty()) tts?.speak(clean, TextToSpeech.QUEUE_FLUSH, null, "reply")
    }
}
