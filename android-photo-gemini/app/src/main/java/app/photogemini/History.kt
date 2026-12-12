package app.photogemini

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/** Une photo prise et la réponse de Gemini. */
data class HistoryEntry(val time: Long, val reply: String, val model: String, val photo: File)

/**
 * Historique des dernières photos et réponses, gardé dans le stockage privé de l'appli
 * (dossier « history » : une petite image par photo + un fichier index.json).
 * Rien n'est envoyé ailleurs ; « Effacer » supprime tout.
 */
object History {
    private const val MAX_ENTRIES = 30

    private fun dir(c: Context) = File(c.filesDir, "history").apply { mkdirs() }
    private fun indexFile(c: Context) = File(dir(c), "index.json")

    @Synchronized
    fun add(c: Context, thumbnail: ByteArray, reply: String, model: String) {
        val time = System.currentTimeMillis()
        File(dir(c), "$time.jpg").writeBytes(thumbnail)
        val entries = listOf(HistoryEntry(time, reply, model, File(dir(c), "$time.jpg"))) + list(c)
        entries.drop(MAX_ENTRIES).forEach { it.photo.delete() }
        write(c, entries.take(MAX_ENTRIES))
    }

    /** Du plus récent au plus ancien. */
    @Synchronized
    fun list(c: Context): List<HistoryEntry> {
        val file = indexFile(c)
        if (!file.exists()) return emptyList()
        return try {
            val arr = JSONArray(file.readText())
            (0 until arr.length()).mapNotNull { i ->
                val o = arr.optJSONObject(i) ?: return@mapNotNull null
                val time = o.optLong("time")
                HistoryEntry(time, o.optString("reply"), o.optString("model"), File(dir(c), "$time.jpg"))
            }
        } catch (_: Exception) {
            emptyList() // index abîmé : on repart de zéro plutôt que de planter
        }
    }

    fun lastReply(c: Context): String? = list(c).firstOrNull()?.reply

    @Synchronized
    fun clear(c: Context) {
        dir(c).deleteRecursively()
    }

    private fun write(c: Context, entries: List<HistoryEntry>) {
        val arr = JSONArray()
        for (e in entries) arr.put(JSONObject().put("time", e.time).put("reply", e.reply).put("model", e.model))
        indexFile(c).writeText(arr.toString())
    }
}
