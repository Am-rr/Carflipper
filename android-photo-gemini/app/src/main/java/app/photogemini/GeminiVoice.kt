package app.photogemini

import android.content.Context
import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioTrack
import android.media.PlaybackParams
import android.util.Base64
import org.json.JSONArray
import org.json.JSONObject
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL
import kotlin.math.max

/**
 * Voix naturelle de Gemini (modèle de synthèse vocale de Google).
 *
 * Le son arrive par morceaux (« streaming ») et on joue chaque morceau dès qu'il arrive :
 * la voix démarre sans attendre que toute la phrase soit fabriquée.
 * Format reçu : PCM 16 bits, mono, 24 000 Hz (son brut, sans en-tête).
 */
class GeminiVoice(private val context: Context) {

    @Volatile private var cancelled = false
    @Volatile private var conn: HttpURLConnection? = null
    @Volatile private var track: AudioTrack? = null

    /**
     * Lit [text] et ne rend la main qu'à la fin de la lecture (à lancer hors du thread principal).
     * [onStart] est appelé au premier son. Lance une exception si la voix est indisponible
     * (pas de réseau, quota dépassé…) : l'appelant peut alors utiliser la voix du téléphone.
     * Un appel à [stop] arrête tout sans exception.
     */
    fun speak(text: String, rate: Float, onStart: () -> Unit) {
        cancelled = false
        try {
            stream(text, rate, onStart)
        } catch (e: Exception) {
            if (!cancelled) throw e
        } finally {
            release()
        }
    }

    fun stop() {
        cancelled = true
        try {
            track?.pause()
            track?.flush()
        } catch (_: Exception) {
        }
        try {
            conn?.disconnect()
        } catch (_: Exception) {
        }
    }

    private fun stream(text: String, rate: Float, onStart: () -> Unit) {
        val key = Prefs.apiKey(context)
        if (key.isEmpty()) throw IllegalStateException("clé API manquante")
        val clean = Speaker.cleanForSpeech(text)
        if (clean.isEmpty()) return

        val body = JSONObject()
            .put("contents", JSONArray().put(
                JSONObject().put("role", "user").put("parts", JSONArray().put(JSONObject().put("text", clean))),
            ))
            .put("generationConfig", JSONObject()
                .put("responseModalities", JSONArray().put("AUDIO"))
                .put("speechConfig", JSONObject().put("voiceConfig", JSONObject().put("voice", Prefs.geminiVoice(context)))))

        val c = URL("https://generativelanguage.googleapis.com/v1beta/models/${Prefs.TTS_MODEL}:streamGenerateContent?alt=sse")
            .openConnection() as HttpURLConnection
        conn = c
        c.requestMethod = "POST"
        c.connectTimeout = 10_000
        c.readTimeout = 30_000
        c.doOutput = true
        c.setRequestProperty("Content-Type", "application/json")
        c.setRequestProperty("x-goog-api-key", key)
        c.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }

        val code = c.responseCode
        if (code !in 200..299) {
            val err = c.errorStream?.bufferedReader()?.use { it.readText() }.orEmpty()
            val msg = try {
                JSONObject(err).optJSONObject("error")?.optString("message").orEmpty()
            } catch (_: Exception) {
                ""
            }
            throw IOException(if (code == 429) "quota de la voix Gemini atteint" else "voix Gemini HTTP $code $msg".trim())
        }

        var framesWritten = 0L
        var leftover: Byte? = null // un octet isolé entre deux morceaux (un échantillon = 2 octets)
        c.inputStream.bufferedReader(Charsets.UTF_8).use { reader ->
            while (!cancelled) {
                val line = reader.readLine() ?: break
                if (!line.startsWith("data:")) continue
                val parts = JSONObject(line.removePrefix("data:").trim())
                    .optJSONArray("candidates")?.optJSONObject(0)
                    ?.optJSONObject("content")?.optJSONArray("parts") ?: continue
                for (i in 0 until parts.length()) {
                    val inline = parts.optJSONObject(i)?.optJSONObject("inlineData") ?: continue
                    var pcm = Base64.decode(inline.optString("data"), Base64.DEFAULT)
                    if (pcm.isEmpty()) continue
                    if (isWav(pcm)) pcm = pcm.copyOfRange(44, pcm.size) // au cas où un en-tête WAV serait envoyé
                    leftover?.let { pcm = byteArrayOf(it) + pcm }
                    leftover = if (pcm.size % 2 == 1) pcm.last() else null
                    val evenSize = pcm.size - pcm.size % 2

                    val t = track ?: openTrack(sampleRate(inline.optString("mimeType")), rate).also {
                        it.play()
                        onStart()
                    }
                    if (cancelled) return
                    writeAll(t, pcm, evenSize)
                    framesWritten += evenSize / 2
                }
            }
        }
        if (track == null) throw IOException("la voix Gemini n'a envoyé aucun son")
        waitUntilPlayed(framesWritten)
    }

    private fun openTrack(sampleRate: Int, rate: Float): AudioTrack {
        val minBuffer = AudioTrack.getMinBufferSize(sampleRate, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT)
        val t = AudioTrack.Builder()
            .setAudioAttributes(
                AudioAttributes.Builder()
                    .setUsage(AudioAttributes.USAGE_MEDIA)
                    .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                    .build(),
            )
            .setAudioFormat(
                AudioFormat.Builder()
                    .setSampleRate(sampleRate)
                    .setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                    .setChannelMask(AudioFormat.CHANNEL_OUT_MONO)
                    .build(),
            )
            .setTransferMode(AudioTrack.MODE_STREAM)
            .setBufferSizeInBytes(max(minBuffer, sampleRate)) // ≈ 0,5 s de son d'avance
            .build()
        if (rate != 1f) {
            try {
                t.playbackParams = PlaybackParams().setSpeed(rate)
            } catch (_: Exception) {
                // vitesse non prise en charge : on garde la vitesse normale
            }
        }
        track = t
        return t
    }

    /**
     * Écrit le son sans jamais bloquer indéfiniment : si [stop] met la lecture en pause,
     * la boucle voit « cancelled » et s'arrête au lieu d'attendre un tampon qui ne se vide plus.
     */
    private fun writeAll(t: AudioTrack, data: ByteArray, size: Int) {
        var offset = 0
        while (offset < size && !cancelled) {
            val n = t.write(data, offset, size - offset, AudioTrack.WRITE_NON_BLOCKING)
            if (n < 0) throw IOException("lecture audio impossible ($n)")
            offset += n
            if (n == 0) Thread.sleep(20) // tampon plein : on laisse le haut-parleur jouer
        }
    }

    /** Attend que le haut-parleur ait vraiment joué tout le son envoyé (sinon la fin serait coupée). */
    private fun waitUntilPlayed(frames: Long) {
        val t = track ?: return
        var stuck = 0
        var last = -1
        while (!cancelled && t.playbackHeadPosition < frames && stuck < 40) {
            val pos = t.playbackHeadPosition
            if (pos == last) stuck++ else stuck = 0
            last = pos
            Thread.sleep(50)
        }
    }

    private fun release() {
        try {
            track?.stop()
        } catch (_: Exception) {
        }
        track?.release()
        track = null
        conn?.disconnect()
        conn = null
    }

    private fun isWav(b: ByteArray) =
        b.size > 44 && b[0] == 'R'.code.toByte() && b[1] == 'I'.code.toByte() && b[2] == 'F'.code.toByte()

    /** Lit la fréquence dans « audio/L16;rate=24000 » ; 24 000 Hz par défaut. */
    private fun sampleRate(mimeType: String): Int =
        Regex("rate=(\\d+)").find(mimeType)?.groupValues?.get(1)?.toIntOrNull() ?: 24_000
}
