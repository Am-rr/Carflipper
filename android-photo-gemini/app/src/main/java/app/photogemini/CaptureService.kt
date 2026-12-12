package app.photogemini

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.graphics.drawable.Icon
import android.os.IBinder
import android.os.VibrationEffect
import android.os.Vibrator
import android.service.quicksettings.TileService
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicBoolean

/**
 * Cœur de l'appli. Tant qu'il tourne (notification visible), le système est "activé" :
 * un appui sur le bouton de volume (capté par VolumeKeyService) déclenche
 * photo silencieuse → envoi à Gemini → lecture de la réponse.
 *
 * C'est un service de premier plan de type "camera" : c'est ce qui autorise Android
 * à laisser la caméra accessible quand l'écran est éteint ou qu'une autre appli est ouverte.
 */
class CaptureService : Service() {

    companion object {
        private const val CHANNEL_ID = "photo_gemini"
        private const val NOTIF_ID = 1
        private const val ACTION_STOP = "app.photogemini.STOP"

        @Volatile
        var running = false
            private set

        @Volatile
        private var instance: CaptureService? = null

        /** À appeler depuis une action de l'utilisateur (bouton, tuile) pour que la caméra reste autorisée. */
        fun start(context: Context) {
            context.startForegroundService(Intent(context, CaptureService::class.java))
        }

        fun stop(context: Context) {
            context.stopService(Intent(context, CaptureService::class.java))
        }

        /** Prend une photo si le système est activé. Renvoie false sinon. */
        fun requestCapture(): Boolean {
            val s = instance ?: return false
            s.capture()
            return true
        }

        fun resetConversation() {
            instance?.gemini?.reset()
        }
    }

    private lateinit var camera: SilentCamera
    private lateinit var gemini: GeminiClient
    private lateinit var speaker: Speaker
    private val worker = Executors.newSingleThreadExecutor()
    private val busy = AtomicBoolean(false)

    override fun onCreate() {
        super.onCreate()
        camera = SilentCamera(this)
        gemini = GeminiClient(this)
        speaker = Speaker(this)
        createChannel()
        startForeground(
            NOTIF_ID,
            buildNotification("Prêt : appuie sur le bouton de volume pour prendre une photo."),
            ServiceInfo.FOREGROUND_SERVICE_TYPE_CAMERA,
        )
        instance = this
        running = true
        refreshTile()
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP) stopSelf()
        return START_NOT_STICKY
    }

    override fun onDestroy() {
        running = false
        instance = null
        speaker.shutdown()
        camera.release()
        worker.shutdownNow()
        refreshTile()
        super.onDestroy()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    private fun capture() {
        if (!busy.compareAndSet(false, true)) return // déjà une photo en cours
        speaker.stop() // coupe la lecture de la réponse précédente
        if (Prefs.vibrate(this)) buzz(longArrayOf(0, 40))
        camera.capture { result ->
            result.onFailure { e ->
                busy.set(false)
                fail("Photo impossible : ${e.message}")
            }
            result.onSuccess { jpeg ->
                busy.set(false) // on peut déjà reprendre une autre photo
                try {
                    worker.execute { askGemini(jpeg) }
                } catch (_: Exception) {
                    // service en cours d'arrêt
                }
            }
        }
    }

    private fun askGemini(jpeg: ByteArray) {
        updateNotification("Photo envoyée à Gemini…")
        try {
            val reply = gemini.ask(jpeg)
            updateNotification(reply.take(300))
            if (Prefs.speak(this)) speaker.speak(reply)
        } catch (e: Exception) {
            fail("Erreur Gemini : ${e.message}")
        }
    }

    private fun fail(message: String) {
        updateNotification(message)
        if (Prefs.vibrate(this)) buzz(longArrayOf(0, 80, 80, 80))
        if (Prefs.speak(this)) speaker.speak("Erreur. " + message.take(120))
    }

    @Suppress("DEPRECATION")
    private fun buzz(pattern: LongArray) {
        val v = getSystemService(Vibrator::class.java) ?: return
        v.vibrate(VibrationEffect.createWaveform(pattern, -1))
    }

    private fun createChannel() {
        val channel = NotificationChannel(CHANNEL_ID, "Photo → Gemini", NotificationManager.IMPORTANCE_LOW)
        channel.lockscreenVisibility = Notification.VISIBILITY_SECRET
        getSystemService(NotificationManager::class.java)!!.createNotificationChannel(channel)
    }

    private fun buildNotification(text: String): Notification {
        val stop = PendingIntent.getService(
            this, 0,
            Intent(this, CaptureService::class.java).setAction(ACTION_STOP),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT,
        )
        val open = PendingIntent.getActivity(
            this, 1, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE,
        )
        val icon = Icon.createWithResource(this, R.drawable.ic_camera)
        return Notification.Builder(this, CHANNEL_ID)
            .setSmallIcon(icon)
            .setContentTitle("Photo → Gemini : ACTIVÉ")
            .setContentText(text)
            .setStyle(Notification.BigTextStyle().bigText(text))
            .setContentIntent(open)
            .setOngoing(true)
            .setVisibility(Notification.VISIBILITY_SECRET)
            .addAction(Notification.Action.Builder(icon, "Désactiver", stop).build())
            .build()
    }

    private fun updateNotification(text: String) {
        getSystemService(NotificationManager::class.java)!!.notify(NOTIF_ID, buildNotification(text))
    }

    private fun refreshTile() {
        try {
            TileService.requestListeningState(this, ComponentName(this, ActivationTileService::class.java))
        } catch (_: Exception) {
            // tuile pas encore ajoutée par l'utilisateur : rien à rafraîchir
        }
    }
}
