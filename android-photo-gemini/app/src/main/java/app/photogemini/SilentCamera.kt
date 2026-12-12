package app.photogemini

import android.annotation.SuppressLint
import android.content.Context
import android.graphics.ImageFormat
import android.hardware.camera2.CameraAccessException
import android.hardware.camera2.CameraCaptureSession
import android.hardware.camera2.CameraCharacteristics
import android.hardware.camera2.CameraDevice
import android.hardware.camera2.CameraManager
import android.hardware.camera2.CaptureRequest
import android.hardware.camera2.CaptureResult
import android.hardware.camera2.TotalCaptureResult
import android.media.ImageReader
import android.os.Handler
import android.os.HandlerThread
import android.os.SystemClock

/**
 * Prend une photo avec la caméra arrière, sans aperçu, sans flash et sans bruit d'obturateur.
 * (Le son d'obturateur est joué par l'appli Appareil photo, pas par l'API Camera2.)
 * La caméra n'est ouverte que le temps de la photo : le voyant vert de confidentialité
 * d'Android ne s'allume donc qu'un court instant.
 */
class SilentCamera(private val context: Context) {

    private val thread = HandlerThread("silent-camera").also { it.start() }
    private val handler = Handler(thread.looper)

    fun release() {
        thread.quitSafely()
    }

    /** Le résultat (JPEG ou erreur) est livré sur le thread interne de la caméra. */
    fun capture(callback: (Result<ByteArray>) -> Unit) {
        handler.post {
            try {
                Shot(callback).start()
            } catch (e: Exception) {
                callback(Result.failure(e))
            }
        }
    }

    private inner class Shot(private val callback: (Result<ByteArray>) -> Unit) {
        private var camera: CameraDevice? = null
        private var session: CameraCaptureSession? = null
        private var stillReader: ImageReader? = null
        private var previewReader: ImageReader? = null
        private var finished = false
        private var stillRequested = false
        private var sessionStart = 0L
        private var sensorOrientation = 90

        private val stillFallback = Runnable { takeStill() }
        private val globalTimeout = Runnable { finish(Result.failure(IllegalStateException("Délai dépassé pour la photo"))) }

        @SuppressLint("MissingPermission")
        fun start() {
            val manager = context.getSystemService(CameraManager::class.java)!!
            val id = manager.cameraIdList.firstOrNull {
                manager.getCameraCharacteristics(it).get(CameraCharacteristics.LENS_FACING) ==
                    CameraCharacteristics.LENS_FACING_BACK
            } ?: throw IllegalStateException("Aucune caméra arrière trouvée")
            val chars = manager.getCameraCharacteristics(id)
            sensorOrientation = chars.get(CameraCharacteristics.SENSOR_ORIENTATION) ?: 90

            val map = chars.get(CameraCharacteristics.SCALER_STREAM_CONFIGURATION_MAP)
                ?: throw IllegalStateException("Configuration caméra introuvable")
            val sizes = map.getOutputSizes(ImageFormat.JPEG)
            // ~8 Mpx maximum : assez net pour l'IA, bien plus rapide à envoyer.
            val size = sizes.filter { it.width * it.height <= 8_500_000 }
                .maxByOrNull { it.width * it.height } ?: sizes.first()

            stillReader = ImageReader.newInstance(size.width, size.height, ImageFormat.JPEG, 1).also { reader ->
                reader.setOnImageAvailableListener({ r ->
                    val image = r.acquireLatestImage() ?: return@setOnImageAvailableListener
                    val bytes = try {
                        val buffer = image.planes[0].buffer
                        ByteArray(buffer.remaining()).also { buffer.get(it) }
                    } finally {
                        image.close()
                    }
                    finish(Result.success(bytes))
                }, handler)
            }
            // Surface d'aperçu "factice" : permet à l'exposition et à la mise au point de se régler.
            previewReader = ImageReader.newInstance(640, 480, ImageFormat.YUV_420_888, 2).also { reader ->
                reader.setOnImageAvailableListener({ r -> r.acquireLatestImage()?.close() }, handler)
            }

            handler.postDelayed(globalTimeout, 8000)

            manager.openCamera(id, object : CameraDevice.StateCallback() {
                override fun onOpened(device: CameraDevice) {
                    camera = device
                    if (finished) {
                        device.close()
                        return
                    }
                    createSession(device)
                }

                override fun onDisconnected(device: CameraDevice) {
                    finish(Result.failure(IllegalStateException("Caméra déconnectée")))
                }

                override fun onError(device: CameraDevice, error: Int) {
                    finish(Result.failure(IllegalStateException("Erreur caméra ($error). Une autre appli l'utilise peut-être.")))
                }
            }, handler)
        }

        @Suppress("DEPRECATION")
        private fun createSession(device: CameraDevice) {
            val surfaces = listOf(previewReader!!.surface, stillReader!!.surface)
            device.createCaptureSession(surfaces, object : CameraCaptureSession.StateCallback() {
                override fun onConfigured(s: CameraCaptureSession) {
                    session = s
                    if (finished) return
                    startPreview(device, s)
                }

                override fun onConfigureFailed(s: CameraCaptureSession) {
                    finish(Result.failure(IllegalStateException("Configuration de la caméra impossible")))
                }
            }, handler)
        }

        private fun startPreview(device: CameraDevice, s: CameraCaptureSession) {
            val request = device.createCaptureRequest(CameraDevice.TEMPLATE_PREVIEW).apply {
                addTarget(previewReader!!.surface)
                set(CaptureRequest.CONTROL_AE_MODE, CaptureRequest.CONTROL_AE_MODE_ON)
                set(CaptureRequest.FLASH_MODE, CaptureRequest.FLASH_MODE_OFF)
                set(CaptureRequest.CONTROL_AF_MODE, CaptureRequest.CONTROL_AF_MODE_CONTINUOUS_PICTURE)
            }.build()
            sessionStart = SystemClock.elapsedRealtime()
            handler.postDelayed(stillFallback, 1800)
            s.setRepeatingRequest(request, object : CameraCaptureSession.CaptureCallback() {
                override fun onCaptureCompleted(
                    session: CameraCaptureSession,
                    request: CaptureRequest,
                    result: TotalCaptureResult,
                ) {
                    if (stillRequested || finished) return
                    val ae = result.get(CaptureResult.CONTROL_AE_STATE)
                    val af = result.get(CaptureResult.CONTROL_AF_STATE)
                    val aeOk = ae == null ||
                        ae == CaptureResult.CONTROL_AE_STATE_CONVERGED ||
                        ae == CaptureResult.CONTROL_AE_STATE_FLASH_REQUIRED
                    val afOk = af == null ||
                        af == CaptureResult.CONTROL_AF_STATE_PASSIVE_FOCUSED ||
                        af == CaptureResult.CONTROL_AF_STATE_FOCUSED_LOCKED ||
                        af == CaptureResult.CONTROL_AF_STATE_NOT_FOCUSED_LOCKED
                    val elapsed = SystemClock.elapsedRealtime() - sessionStart
                    if (aeOk && afOk && elapsed >= 300) takeStill()
                }
            }, handler)
        }

        private fun takeStill() {
            val device = camera ?: return
            val s = session ?: return
            if (stillRequested || finished) return
            stillRequested = true
            handler.removeCallbacks(stillFallback)
            try {
                s.stopRepeating()
                val request = device.createCaptureRequest(CameraDevice.TEMPLATE_STILL_CAPTURE).apply {
                    addTarget(stillReader!!.surface)
                    set(CaptureRequest.CONTROL_AE_MODE, CaptureRequest.CONTROL_AE_MODE_ON) // jamais ON_AUTO_FLASH
                    set(CaptureRequest.FLASH_MODE, CaptureRequest.FLASH_MODE_OFF)
                    set(CaptureRequest.CONTROL_AF_MODE, CaptureRequest.CONTROL_AF_MODE_CONTINUOUS_PICTURE)
                    set(CaptureRequest.JPEG_QUALITY, 92.toByte())
                    set(CaptureRequest.JPEG_ORIENTATION, sensorOrientation) // photo "debout" en tenant le téléphone en portrait
                }.build()
                s.capture(request, object : CameraCaptureSession.CaptureCallback() {
                    override fun onCaptureFailed(
                        session: CameraCaptureSession,
                        request: CaptureRequest,
                        failure: android.hardware.camera2.CaptureFailure,
                    ) {
                        finish(Result.failure(IllegalStateException("La capture a échoué")))
                    }
                }, handler)
            } catch (e: CameraAccessException) {
                finish(Result.failure(e))
            } catch (e: IllegalStateException) {
                finish(Result.failure(e))
            }
        }

        private fun finish(result: Result<ByteArray>) {
            if (finished) return
            finished = true
            handler.removeCallbacks(stillFallback)
            handler.removeCallbacks(globalTimeout)
            try { session?.close() } catch (_: Exception) {}
            try { camera?.close() } catch (_: Exception) {}
            try { stillReader?.close() } catch (_: Exception) {}
            try { previewReader?.close() } catch (_: Exception) {}
            callback(result)
        }
    }
}
