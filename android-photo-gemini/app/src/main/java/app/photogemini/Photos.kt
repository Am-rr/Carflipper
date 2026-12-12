package app.photogemini

import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Matrix
import android.media.ExifInterface
import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import kotlin.math.max
import kotlin.math.min

/** Traitements d'image : réduire une photo et la remettre à l'endroit. */
object Photos {

    /**
     * Réduit la photo (côté le plus long ≤ [maxSide] px), la remet à l'endroit (EXIF)
     * et la recompresse en JPEG. Renvoie la photo d'origine si elle est illisible.
     */
    fun resize(jpeg: ByteArray, maxSide: Int, quality: Int = 85): ByteArray {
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
        // Décodage déjà réduit (inSampleSize) : évite de charger 8 Mpx en mémoire pour rien.
        val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        BitmapFactory.decodeByteArray(jpeg, 0, jpeg.size, bounds)
        var sample = 1
        while (max(bounds.outWidth, bounds.outHeight) / (sample * 2) >= maxSide) sample *= 2
        val bmp = BitmapFactory.decodeByteArray(jpeg, 0, jpeg.size, BitmapFactory.Options().apply { inSampleSize = sample })
            ?: return jpeg
        val scale = min(1f, maxSide.toFloat() / max(bmp.width, bmp.height))
        val matrix = Matrix().apply {
            postScale(scale, scale)
            postRotate(rotation)
        }
        val out = Bitmap.createBitmap(bmp, 0, 0, bmp.width, bmp.height, matrix, true)
        val stream = ByteArrayOutputStream()
        out.compress(Bitmap.CompressFormat.JPEG, quality, stream)
        if (out !== bmp) out.recycle()
        bmp.recycle()
        return stream.toByteArray()
    }
}
