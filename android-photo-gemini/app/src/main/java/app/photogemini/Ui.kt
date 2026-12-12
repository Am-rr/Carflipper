package app.photogemini

import android.content.Context
import android.content.res.ColorStateList
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.graphics.drawable.RippleDrawable
import android.text.InputType
import android.view.Gravity
import android.view.View
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView

/** Couleurs de l'appli : thème sombre aux tons chauds, accent orange argile. */
object Palette {
    const val BG = 0xFF1F1E1D.toInt()
    const val CARD = 0xFF2A2927.toInt()
    const val FIELD = 0xFF1A1918.toInt()
    const val BORDER = 0xFF3B3A37.toInt()
    const val TEXT = 0xFFF0EEE6.toInt()
    const val MUTED = 0xFFA6A39A.toInt()
    const val HINT = 0xFF77746C.toInt()
    const val ACCENT = 0xFFD97757.toInt()
    const val OK = 0xFF8CC08F.toInt()
    const val BAD = 0xFFE5836F.toInt()
}

/**
 * Petits « briques » d'interface réutilisables (carte, champ, bouton…).
 * Tout est construit en code : pas de fichier de mise en page XML, et aucune bibliothèque externe.
 */
class Ui(private val c: Context) {

    fun dp(v: Int) = (v * c.resources.displayMetrics.density).toInt()

    fun rounded(fill: Int, radiusDp: Int, stroke: Int? = null) = GradientDrawable().apply {
        setColor(fill)
        cornerRadius = dp(radiusDp).toFloat()
        if (stroke != null) setStroke(dp(1), stroke)
    }

    private fun ripple(base: GradientDrawable) =
        RippleDrawable(ColorStateList.valueOf(0x33FFFFFF), base, null)

    private fun wide(topMarginDp: Int) = LinearLayout.LayoutParams(
        LinearLayout.LayoutParams.MATCH_PARENT,
        LinearLayout.LayoutParams.WRAP_CONTENT,
    ).apply { topMargin = dp(topMarginDp) }

    fun card() = LinearLayout(c).apply {
        orientation = LinearLayout.VERTICAL
        background = rounded(Palette.CARD, 20, Palette.BORDER)
        setPadding(dp(18), dp(16), dp(18), dp(18))
        layoutParams = wide(14)
    }

    fun text(value: String, sizeSp: Float = 15f, color: Int = Palette.TEXT, bold: Boolean = false) =
        TextView(c).apply {
            text = value
            textSize = sizeSp
            setTextColor(color)
            if (bold) setTypeface(typeface, Typeface.BOLD)
            setLineSpacing(0f, 1.15f)
        }

    fun sectionTitle(value: String) = text(value.uppercase(), 12f, Palette.MUTED, bold = true).apply {
        letterSpacing = 0.08f
        setPadding(0, 0, 0, dp(6))
    }

    fun label(value: String) = text(value, 13f, Palette.MUTED).apply {
        setPadding(0, dp(12), 0, dp(6))
    }

    fun field(value: String, hint: String, multiLine: Boolean = false, secret: Boolean = false) =
        EditText(c).apply {
            setText(value)
            this.hint = hint
            textSize = 15f
            setTextColor(Palette.TEXT)
            setHintTextColor(Palette.HINT)
            background = rounded(Palette.FIELD, 12, Palette.BORDER)
            setPadding(dp(14), dp(12), dp(14), dp(12))
            inputType = when {
                secret -> InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD
                multiLine -> InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_MULTI_LINE
                else -> InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS
            }
            if (multiLine) {
                minLines = 3
                gravity = Gravity.TOP or Gravity.START
            }
        }

    /** Bouton plein, couleur d'accent : l'action principale. */
    fun primaryButton(value: String, onClick: () -> Unit) = baseButton(value, onClick).apply {
        setTextColor(0xFFFFFFFF.toInt())
        background = ripple(rounded(Palette.ACCENT, 14))
    }

    /** Bouton discret, simple contour. */
    fun secondaryButton(value: String, onClick: () -> Unit) = baseButton(value, onClick).apply {
        setTextColor(Palette.TEXT)
        background = ripple(rounded(Palette.CARD, 14, Palette.BORDER))
    }

    private fun baseButton(value: String, onClick: () -> Unit) = Button(c).apply {
        text = value
        textSize = 15f
        isAllCaps = false
        stateListAnimator = null // pas d'ombre « Material » : style plat
        setTypeface(typeface, Typeface.BOLD)
        setPadding(dp(16), dp(14), dp(16), dp(14))
        layoutParams = wide(10)
        setOnClickListener { onClick() }
    }

    /** Petite pastille cliquable (ex. choix rapide du modèle). */
    fun chip(value: String, onClick: () -> Unit) = text(value, 13f).apply {
        setPadding(dp(12), dp(7), dp(12), dp(7))
        layoutParams = LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.WRAP_CONTENT,
            LinearLayout.LayoutParams.WRAP_CONTENT,
        ).apply { marginEnd = dp(8) }
        setOnClickListener { onClick() }
    }

    fun styleChip(chip: TextView, selected: Boolean) {
        chip.background = rounded(if (selected) 0x33D97757 else Palette.FIELD, 999, if (selected) Palette.ACCENT else Palette.BORDER)
        chip.setTextColor(if (selected) Palette.TEXT else Palette.MUTED)
    }

    fun statusRow(): StatusRow {
        val dot = text("●", 12f)
        val label = text("", 15f).apply { setPadding(dp(10), 0, 0, 0) }
        val view = row(dot, label).apply { setPadding(0, dp(5), 0, dp(5)) }
        return StatusRow(view, dot, label)
    }

    fun row(vararg views: View) = LinearLayout(c).apply {
        orientation = LinearLayout.HORIZONTAL
        gravity = Gravity.CENTER_VERTICAL
        views.forEach { addView(it) }
    }
}

/** Ligne « ● texte » dont la pastille est verte (ok) ou orange-rouge (à faire). */
class StatusRow(val view: LinearLayout, private val dot: TextView, private val label: TextView) {
    fun set(ok: Boolean, text: String) {
        dot.setTextColor(if (ok) Palette.OK else Palette.BAD)
        label.text = text
    }
}
