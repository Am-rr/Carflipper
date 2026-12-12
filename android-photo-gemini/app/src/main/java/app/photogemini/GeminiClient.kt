package app.photogemini

import android.content.Context
import android.util.Base64
import org.json.JSONArray
import org.json.JSONObject
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL

/**
 * Envoie la photo + la consigne fixe à l'API Gemini et garde l'historique de la conversation
 * (en texte seulement) pour que Gemini se souvienne des photos précédentes.
 * Cette conversation est propre à l'appli : elle n'apparaît pas dans l'appli Gemini.
 */
class GeminiClient(private val context: Context) {

    private companion object {
        /** La réponse est faite pour être écoutée : on le dit à Gemini. */
        const val SPOKEN_STYLE =
            "Ta réponse sera lue à voix haute dans des écouteurs. Réponds dans la langue de la consigne, " +
                "en phrases courtes et naturelles, comme à l'oral. Pas de listes, pas de titres, " +
                "pas de symboles de mise en forme, pas d'émojis. Va à l'essentiel."
    }

    /** Paires (consigne envoyée, réponse de Gemini). */
    private val history = ArrayList<Pair<String, String>>()

    @Synchronized
    fun reset() {
        history.clear()
    }

    /** Appel bloquant : à lancer hors du thread principal. [photo] est déjà réduite (voir Photos.resize). */
    @Synchronized
    fun ask(photo: ByteArray): String {
        val key = Prefs.apiKey(context)
        if (key.isEmpty()) throw IllegalStateException("Clé API Gemini manquante. Ouvre l'appli pour la saisir.")
        val prompt = Prefs.prompt(context)
        val model = Prefs.model(context)

        val contents = JSONArray()
        for ((oldPrompt, oldReply) in history) {
            contents.put(turn("user", JSONArray().put(JSONObject().put("text", "$oldPrompt [photo envoyée]"))))
            contents.put(turn("model", JSONArray().put(JSONObject().put("text", oldReply))))
        }
        val imageB64 = Base64.encodeToString(photo, Base64.NO_WRAP)
        contents.put(
            turn(
                "user",
                JSONArray()
                    .put(JSONObject().put("inlineData", JSONObject().put("mimeType", "image/jpeg").put("data", imageB64)))
                    .put(JSONObject().put("text", prompt)),
            ),
        )
        val body = JSONObject()
            .put("systemInstruction", JSONObject().put("parts", JSONArray().put(JSONObject().put("text", SPOKEN_STYLE))))
            .put("contents", contents)
        // Réflexion « basse » : réponse plus rapide, largement suffisante pour décrire une photo.
        if (supportsLowThinking(model)) {
            body.put("generationConfig", JSONObject().put("thinkingConfig", JSONObject().put("thinkingLevel", "low")))
        }

        val conn = URL("https://generativelanguage.googleapis.com/v1beta/models/$model:generateContent")
            .openConnection() as HttpURLConnection
        try {
            conn.requestMethod = "POST"
            conn.connectTimeout = 15_000
            conn.readTimeout = 90_000
            conn.doOutput = true
            conn.setRequestProperty("Content-Type", "application/json")
            conn.setRequestProperty("x-goog-api-key", key)
            conn.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }

            val code = conn.responseCode
            val stream = if (code in 200..299) conn.inputStream else conn.errorStream
            val text = stream?.bufferedReader(Charsets.UTF_8)?.use { it.readText() } ?: ""
            if (code !in 200..299) throw IOException(explainError(code, model, errorMessage(text)))

            val reply = parseReply(text)
            history.add(prompt to reply)
            while (history.size > Prefs.MAX_HISTORY) history.removeAt(0)
            return reply
        } finally {
            conn.disconnect()
        }
    }

    /** Les modèles Gemini 3 et 4 acceptent le niveau « low » (sauf ceux qui génèrent des images). */
    private fun supportsLowThinking(model: String) =
        (model.startsWith("gemini-4") || model.startsWith("gemini-3")) && "image" !in model && "banana" !in model

    private fun turn(role: String, parts: JSONArray) = JSONObject().put("role", role).put("parts", parts)

    /** Transforme une erreur HTTP de Google en phrase compréhensible (lue à voix haute). */
    private fun explainError(code: Int, model: String, googleMessage: String): String {
        val hint = when {
            code == 404 -> "Le modèle « $model » n'existe pas ou n'est plus ouvert aux nouvelles clés. Choisis-en un autre dans l'appli."
            code == 429 -> "Quota dépassé : attends une minute, ou choisis un modèle gratuit si celui-ci est payant."
            code == 400 && googleMessage.contains("API key", ignoreCase = true) -> "Clé API invalide. Recopie-la depuis AI Studio."
            code == 403 -> "Accès refusé : vérifie ta clé API, ou la facturation si le modèle est payant."
            else -> "Gemini a répondu HTTP $code."
        }
        return "$hint ($googleMessage)"
    }

    private fun errorMessage(raw: String): String = try {
        JSONObject(raw).optJSONObject("error")?.optString("message").orEmpty().ifEmpty { raw.take(200) }
    } catch (_: Exception) {
        raw.take(200)
    }

    private fun parseReply(raw: String): String {
        val json = JSONObject(raw)
        val parts = json.optJSONArray("candidates")
            ?.optJSONObject(0)?.optJSONObject("content")?.optJSONArray("parts")
        val sb = StringBuilder()
        if (parts != null) {
            for (i in 0 until parts.length()) sb.append(parts.optJSONObject(i)?.optString("text").orEmpty())
        }
        val reply = sb.toString().trim()
        if (reply.isNotEmpty()) return reply
        val block = json.optJSONObject("promptFeedback")?.optString("blockReason").orEmpty()
        if (block.isNotEmpty()) throw IOException("Réponse bloquée par Gemini ($block)")
        throw IOException("Gemini n'a renvoyé aucun texte")
    }
}
