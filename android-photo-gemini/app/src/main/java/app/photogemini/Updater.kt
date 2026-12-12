package app.photogemini

import android.content.Context
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

/**
 * Vérifie sur GitHub s'il existe une version plus récente de l'appli.
 *
 * Chaque compilation sur GitHub publie une « Release » nommée apk-N, où N est aussi
 * le numéro de version de l'APK (versionCode). Si N est plus grand que la version installée,
 * l'appli propose de télécharger la nouvelle. Android demande toujours un tap pour installer :
 * une appli installée à la main ne peut pas se mettre à jour toute seule en silence.
 */
object Updater {
    private const val LATEST_RELEASE = "https://api.github.com/repos/Am-rr/Carflipper/releases/latest"
    const val DOWNLOAD_URL = "https://github.com/Am-rr/Carflipper/releases/latest/download/PhotoGemini.apk"

    fun installedVersion(c: Context): Long =
        c.packageManager.getPackageInfo(c.packageName, 0).longVersionCode

    /** Appel réseau bloquant : à lancer hors du thread principal. Renvoie N si apk-N est plus récent, sinon null. */
    fun newerVersion(c: Context): Long? = try {
        val conn = URL(LATEST_RELEASE).openConnection() as HttpURLConnection
        try {
            conn.connectTimeout = 10_000
            conn.readTimeout = 10_000
            conn.setRequestProperty("Accept", "application/vnd.github+json")
            if (conn.responseCode != 200) {
                null
            } else {
                val tag = JSONObject(conn.inputStream.bufferedReader().use { it.readText() }).optString("tag_name")
                val latest = tag.removePrefix("apk-").toLongOrNull()
                latest?.takeIf { it > installedVersion(c) }
            }
        } finally {
            conn.disconnect()
        }
    } catch (_: Exception) {
        null // pas de réseau, GitHub indisponible… on réessaiera à la prochaine ouverture
    }
}
