package app.photogemini

import android.content.Context

/** Un modèle Gemini proposé dans l'appli (raccourci sous la case « Modèle »). */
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

    fun save(
        c: Context,
        apiKey: String,
        model: String,
        prompt: String,
        speak: Boolean,
        vibrate: Boolean,
        useVolumeUp: Boolean,
    ) {
        sp(c).edit()
            .putString("api_key", apiKey.trim())
            .putString("model", model.trim())
            .putString("prompt", prompt.trim())
            .putBoolean("speak", speak)
            .putBoolean("vibrate", vibrate)
            .putBoolean("use_volume_up", useVolumeUp)
            .apply()
    }
}
