package app.photogemini

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Matrix
import android.media.ExifInterface
import android.util.Base64
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL
import kotlin.math.max
import kotlin.math.min

/**
 * Envoie la photo + la consigne fixe à l'API Gemini et garde l'historique de la conversation
 * (en texte seulement) pour que Gemini se souvienne des photos précédentes.
 * Cette conversation est propre à l'appli : elle n'apparaît pas dans l'appli Gemini.
 */
class GeminiClient(private val context: Context) {

    /** Paires (consigne envoyée, réponse de Gemini). */
    private val history = ArrayList<Pair<String, String>>()

    @Synchronized
    fun reset() {
        history.clear()
    }

    /** Appel bloquant : à lancer hors du thread principal. */
    @Synchronized
    fun ask(jpeg: ByteArray): String {
        val key = Prefs.apiKey(context)
        if (key.isEmpty()) throw IllegalStateException("Clé API Gemini manquante. Ouvre l'appli pour la saisir.")
        val prompt = Prefs.prompt(context)
        val model = Prefs.model(context)

        val contents = JSONArray()
        for ((oldPrompt, oldReply) in history) {
            contents.put(turn("user", JSONArray().put(JSONObject().put("text", "$oldPrompt [photo envoyée]"))))
            contents.put(turn("model", JSONArray().put(JSONObject().put("text", oldReply))))
        }
        val imageB64 = Base64.encodeToString(shrink(jpeg), Base64.NO_WRAP)
        contents.put(
            turn(
                "user",
                JSONArray()
                    .put(JSONObject().put("inlineData", JSONObject().put("mimeType", "image/jpeg").put("data", imageB64)))
                    .put(JSONObject().put("text", prompt)),
            ),
        )
        val body = JSONObject().put("contents", contents)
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

    /** Réduit la photo (≈1600 px max), la remet à l'endroit (EXIF) et la recompresse en JPEG. */
    private fun shrink(jpeg: ByteArray, maxSide: Int = 1600): ByteArray {
        val rotation = try {
            when (ExifInterface(ByteArrayInputStream(jpeg))
                .getAttributeInt(ExifInterface.TAG_ORIENTATION, ExifInterface.ORIENTATION_NORMAL)) {
                ExifInterface.ORIENTATION_ROTATE_90 -> 90f
                ExifInterface.ORIENTATION_ROTATE_180 -> 180f
                ExifInterface.ORIENTATION_ROTATE_270 -> 270f
                else -> 0f
            }
        } catch (_: Exception) {
            0f
        }
        val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        BitmapFactory.decodeByteArray(jpeg, 0, jpeg.size, bounds)
        var sample = 1
        while (max(bounds.outWidth, bounds.outHeight) / (sample * 2) >= maxSide) sample *= 2
        val opts = BitmapFactory.Options().apply { inSampleSize = sample }
        val bmp = BitmapFactory.decodeByteArray(jpeg, 0, jpeg.size, opts) ?: return jpeg
        val scale = min(1f, maxSide.toFloat() / max(bmp.width, bmp.height))
        val matrix = Matrix().apply {
            postScale(scale, scale)
            postRotate(rotation)
        }
        val out = Bitmap.createBitmap(bmp, 0, 0, bmp.width, bmp.height, matrix, true)
        val stream = ByteArrayOutputStream()
        out.compress(Bitmap.CompressFormat.JPEG, 85, stream)
        if (out !== bmp) out.recycle()
        bmp.recycle()
        return stream.toByteArray()
    }
}
