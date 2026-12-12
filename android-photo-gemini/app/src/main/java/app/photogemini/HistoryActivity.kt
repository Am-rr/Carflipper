package app.photogemini

import android.app.Activity
import android.app.AlertDialog
import android.graphics.BitmapFactory
import android.os.Bundle
import android.text.format.DateUtils
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ScrollView

/** Écran « Historique » : les dernières photos avec la réponse de Gemini, de la plus récente à la plus ancienne. */
class HistoryActivity : Activity() {

    private val ui = Ui(this)
    private lateinit var list: LinearLayout

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        title = "Historique"
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(ui.dp(18), ui.dp(20), ui.dp(18), ui.dp(36))
        }
        setContentView(ScrollView(this).apply {
            fitsSystemWindows = true
            setBackgroundColor(Palette.BG)
            addView(root)
        })

        root.addView(ui.text("Historique", 30f).apply { typeface = android.graphics.Typeface.SERIF })
        root.addView(ui.text("Les 30 dernières photos restent sur ton téléphone. Rien n'est partagé.", 14f, Palette.MUTED)
            .apply { setPadding(0, ui.dp(4), 0, ui.dp(4)) })
        root.addView(ui.secondaryButton("Effacer tout l'historique") { confirmClear() })

        list = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        root.addView(list)
        fill()
    }

    private fun fill() {
        list.removeAllViews()
        val entries = History.list(this)
        if (entries.isEmpty()) {
            list.addView(ui.text("Aucune photo pour l'instant.", 15f, Palette.MUTED).apply {
                setPadding(ui.dp(4), ui.dp(24), 0, 0)
            })
            return
        }
        for (e in entries) list.addView(entryCard(e))
    }

    private fun entryCard(e: HistoryEntry) = ui.card().apply {
        BitmapFactory.decodeFile(e.photo.path)?.let { bmp ->
            addView(ImageView(this@HistoryActivity).apply {
                setImageBitmap(bmp)
                adjustViewBounds = true
                scaleType = ImageView.ScaleType.FIT_CENTER
                background = ui.rounded(Palette.FIELD, 14)
                clipToOutline = true // coins arrondis sur la photo
                layoutParams = LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT,
                    LinearLayout.LayoutParams.WRAP_CONTENT,
                ).apply { bottomMargin = ui.dp(12) }
            })
        }
        val date = DateUtils.formatDateTime(
            this@HistoryActivity, e.time,
            DateUtils.FORMAT_SHOW_DATE or DateUtils.FORMAT_SHOW_TIME or DateUtils.FORMAT_ABBREV_MONTH,
        )
        addView(ui.text("$date · ${e.model}", 12f, Palette.HINT))
        addView(ui.text(e.reply, 15f).apply {
            setTextIsSelectable(true) // appui long pour copier
            setPadding(0, ui.dp(6), 0, 0)
        })
    }

    private fun confirmClear() {
        AlertDialog.Builder(this)
            .setTitle("Effacer l'historique ?")
            .setMessage("Toutes les photos et réponses enregistrées seront supprimées. Impossible d'annuler.")
            .setPositiveButton("Effacer") { _, _ ->
                History.clear(this)
                fill()
            }
            .setNegativeButton("Annuler", null)
            .show()
    }
}
