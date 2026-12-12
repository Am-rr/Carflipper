package app.photogemini

import android.content.Context

/** Réglages enregistrés sur le téléphone (stockage privé de l'appli). */
object Prefs {
    const val DEFAULT_MODEL = "gemini-2.5-flash"
    const val DEFAULT_PROMPT = "Décris brièvement ce que tu vois sur cette photo."
    private const val MAX_HISTORY = 8

    private fun sp(c: Context) = c.getSharedPreferences("settings", Context.MODE_PRIVATE)

    fun apiKey(c: Context): String = sp(c).getString("api_key", "")!!.trim()
    fun model(c: Context): String =
        sp(c).getString("model", DEFAULT_MODEL)!!.trim().removePrefix("models/").ifEmpty { DEFAULT_MODEL }
    fun prompt(c: Context): String =
        sp(c).getString("prompt", DEFAULT_PROMPT)!!.trim().ifEmpty { DEFAULT_PROMPT }
    fun speak(c: Context): Boolean = sp(c).getBoolean("speak", true)
    fun vibrate(c: Context): Boolean = sp(c).getBoolean("vibrate", true)
    fun useVolumeUp(c: Context): Boolean = sp(c).getBoolean("use_volume_up", true)
    fun maxHistory(): Int = MAX_HISTORY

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
