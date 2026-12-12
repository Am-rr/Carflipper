package app.photogemini

import android.content.Context

/** Un choix proposé en pastille dans l'appli (modèle ou voix) : identifiant + texte affiché. */
data class ModelChoice(val id: String, val label: String)

/** Réglages enregistrés sur le téléphone (stockage privé de l'appli). */
object Prefs {
    const val DEFAULT_MODEL = "gemini-4-hydrogen"
    const val DEFAULT_PROMPT = "Décris brièvement ce que tu vois sur cette photo."

    /** Nombre d'échanges (photo + réponse) dont Gemini se souvient. */
    const val MAX_HISTORY = 8

    /** Raccourcis affichés dans l'appli. On peut toujours taper un autre nom à la main. */
    val MODEL_CHOICES = listOf(
        ModelChoice("gemini-4-hydrogen", "4 Hydrogen · gratuit"),
        ModelChoice("gemini-3.8-flash", "3.8 Flash · gratuit"),
        ModelChoice("gemini-3.5-flash-lite", "3.5 Flash-Lite · gratuit, rapide"),
        ModelChoice("gemini-4-neon", "4 Neon · payant"),
    )

    /** Modèle de voix de Gemini : rapide, gratuit avec une clé AI Studio. */
    const val TTS_MODEL = "gemini-3.8-flash-lite-tts"
    const val DEFAULT_VOICE = "Achird"

    /** Quelques voix de Gemini (elles parlent toutes français ; le nom décrit le timbre). */
    val GEMINI_VOICES = listOf(
        ModelChoice("Achird", "Achird · amicale"),
        ModelChoice("Kore", "Kore · ferme"),
        ModelChoice("Charon", "Charon · posée"),
        ModelChoice("Aoede", "Aoede · légère"),
        ModelChoice("Iapetus", "Iapetus · claire"),
        ModelChoice("Puck", "Puck · enjouée"),
    )

    /** Modèles que Google a fermés aux nouvelles clés : on bascule sur le modèle par défaut. */
    private val RETIRED_MODELS = setOf("gemini-2.5-flash", "gemini-2.5-pro")

    private fun sp(c: Context) = c.getSharedPreferences("settings", Context.MODE_PRIVATE)

    fun apiKey(c: Context): String = sp(c).getString("api_key", "").orEmpty().trim()

    fun model(c: Context): String {
        val saved = sp(c).getString("model", "").orEmpty().trim().removePrefix("models/")
        return if (saved.isEmpty() || saved in RETIRED_MODELS) DEFAULT_MODEL else saved
    }

    fun prompt(c: Context): String =
        sp(c).getString("prompt", "").orEmpty().trim().ifEmpty { DEFAULT_PROMPT }

    fun speak(c: Context): Boolean = sp(c).getBoolean("speak", true)
    fun vibrate(c: Context): Boolean = sp(c).getBoolean("vibrate", true)
    fun useVolumeUp(c: Context): Boolean = sp(c).getBoolean("use_volume_up", true)

    /** true = voix naturelle de Gemini (petit délai), false = voix du téléphone (instantanée). */
    fun useGeminiVoice(c: Context): Boolean = sp(c).getBoolean("gemini_voice_on", true)
    fun geminiVoice(c: Context): String = sp(c).getString("gemini_voice", "").orEmpty().ifEmpty { DEFAULT_VOICE }

    /** Vitesse de lecture : 1.0 = normale. */
    fun speechRate(c: Context): Float = sp(c).getFloat("speech_rate", 1.0f)

    /** Petit bip régulier pendant que Gemini réfléchit. */
    fun waitSound(c: Context): Boolean = sp(c).getBoolean("wait_sound", true)

    /** Tous les réglages modifiables dans l'écran principal. */
    data class Settings(
        val apiKey: String,
        val model: String,
        val prompt: String,
        val speak: Boolean,
        val vibrate: Boolean,
        val useVolumeUp: Boolean,
        val useGeminiVoice: Boolean,
        val geminiVoice: String,
        val speechRate: Float,
        val waitSound: Boolean,
    )

    fun save(c: Context, s: Settings) {
        sp(c).edit()
            .putString("api_key", s.apiKey.trim())
            .putString("model", s.model.trim())
            .putString("prompt", s.prompt.trim())
            .putBoolean("speak", s.speak)
            .putBoolean("vibrate", s.vibrate)
            .putBoolean("use_volume_up", s.useVolumeUp)
            .putBoolean("gemini_voice_on", s.useGeminiVoice)
            .putString("gemini_voice", s.geminiVoice)
            .putFloat("speech_rate", s.speechRate)
            .putBoolean("wait_sound", s.waitSound)
            .apply()
    }
}
