package app.photogemini

import android.content.Context
import android.media.AudioAttributes
import android.speech.tts.TextToSpeech
import android.speech.tts.Voice
import java.util.Locale

/**
 * Voix du téléphone (synthèse vocale Android) : instantanée, sans Internet.
 * Android envoie automatiquement le son vers l'appareil Bluetooth connecté.
 * Sert aussi de secours quand la voix de Gemini est indisponible.
 */
class Speaker(context: Context) {

    private var tts: TextToSpeech? = null
    private var ready = false
    private var pending: Pair<String, Float>? = null

    init {
        tts = TextToSpeech(context.applicationContext) { status ->
            synchronized(this) {
                val engine = tts
                if (status == TextToSpeech.SUCCESS && engine != null) {
                    engine.setAudioAttributes(
                        AudioAttributes.Builder()
                            .setUsage(AudioAttributes.USAGE_MEDIA)
                            .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                            .build(),
                    )
                    useBestVoice(engine)
                    ready = true
                    pending?.let { (text, rate) -> doSpeak(text, rate) }
                    pending = null
                }
            }
        }
    }

    @Synchronized
    fun speak(text: String, rate: Float = 1f) {
        if (!ready) {
            pending = text to rate
            return
        }
        doSpeak(text, rate)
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

    /**
     * Choisit la plus belle voix installée dans la langue du téléphone
     * (au lieu de la voix par défaut, souvent la plus robotique).
     */
    private fun useBestVoice(engine: TextToSpeech) {
        val lang = Locale.getDefault().language
        val best = try {
            engine.voices.orEmpty()
                .filter { it.locale.language == lang }
                .filterNot { TextToSpeech.Engine.KEY_FEATURE_NOT_INSTALLED in it.features.orEmpty() }
                .maxWithOrNull(compareBy<Voice>({ it.quality }, { !it.isNetworkConnectionRequired }, { -it.latency }))
        } catch (_: Exception) {
            null
        }
        if (best != null) engine.voice = best else engine.language = Locale.getDefault()
    }

    private fun doSpeak(text: String, rate: Float) {
        val clean = cleanForSpeech(text).take(3500) // limite du moteur vocal : ~4000 caractères
        if (clean.isEmpty()) return
        tts?.setSpeechRate(rate)
        tts?.speak(clean, TextToSpeech.QUEUE_FLUSH, null, "reply")
    }

    companion object {
        /** Enlève ce qui se lit mal à voix haute : liens, symboles de mise en forme, espaces en trop. */
        fun cleanForSpeech(text: String): String = text
            .replace(Regex("https?://\\S+"), " lien ")
            .replace(Regex("[*#`_>~|]"), "")
            .replace(Regex("\\s+"), " ")
            .trim()
    }
}
