package app.photogemini

import android.Manifest
import android.app.Activity
import android.content.ComponentName
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.text.InputType
import android.view.View
import android.widget.Button
import android.widget.CompoundButton
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.RadioButton
import android.widget.RadioGroup
import android.widget.ScrollView
import android.widget.Switch
import android.widget.TextView
import android.widget.Toast

/** Écran de réglages : clé API, consigne, activation. Tout est construit en code (pas de fichier de mise en page). */
class MainActivity : Activity() {

    private lateinit var status: TextView
    private lateinit var masterSwitch: Switch
    private lateinit var apiKey: EditText
    private lateinit var model: EditText
    private lateinit var prompt: EditText
    private lateinit var speak: Switch
    private lateinit var vibrate: Switch
    private lateinit var volUp: RadioButton
    private lateinit var volDown: RadioButton
    private var updatingSwitch = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        title = getString(R.string.app_name)
        buildUi()
        if (Prefs.apiKey(this).isEmpty()) requestBasicPermissions()
    }

    override fun onResume() {
        super.onResume()
        refreshStatus()
    }

    override fun onPause() {
        save()
        super.onPause()
    }

    private fun buildUi() {
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(16), dp(16), dp(16), dp(32))
        }
        val scroll = ScrollView(this).apply {
            fitsSystemWindows = true
            addView(root)
        }
        setContentView(scroll)

        root.addView(TextView(this).apply {
            text = "Photo → Gemini"
            textSize = 24f
        })

        status = TextView(this).apply {
            textSize = 15f
            setPadding(0, dp(12), 0, dp(12))
        }
        root.addView(status)

        masterSwitch = Switch(this).apply {
            text = "ACTIVER (volume = photo)"
            textSize = 18f
            setOnCheckedChangeListener { _, checked -> if (!updatingSwitch) onMasterToggled(checked) }
        }
        root.addView(masterSwitch)

        root.addView(button("1. Autoriser les boutons de volume (accessibilité)") {
            startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
            Toast.makeText(this, "Cherche « Photo → Gemini » et active-le", Toast.LENGTH_LONG).show()
        })
        root.addView(button("2. Autoriser caméra et notifications") { requestBasicPermissions() })

        root.addView(label("Clé API Gemini (aistudio.google.com/apikey)"))
        apiKey = edit(Prefs.apiKey(this), "AIza…").apply {
            inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD
        }
        root.addView(apiKey)

        root.addView(label("Modèle Gemini"))
        model = edit(Prefs.model(this), Prefs.DEFAULT_MODEL)
        root.addView(model)

        root.addView(label("Consigne envoyée avec chaque photo"))
        prompt = edit(Prefs.prompt(this), Prefs.DEFAULT_PROMPT).apply {
            inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_MULTI_LINE
            minLines = 3
        }
        root.addView(prompt)

        root.addView(label("Bouton qui déclenche la photo"))
        volUp = RadioButton(this).apply { text = "Volume +" }
        volDown = RadioButton(this).apply { text = "Volume −" }
        root.addView(RadioGroup(this).apply {
            orientation = RadioGroup.HORIZONTAL
            addView(volUp)
            addView(volDown)
        })
        if (Prefs.useVolumeUp(this)) volUp.isChecked = true else volDown.isChecked = true

        speak = Switch(this).apply {
            text = "Lire la réponse à voix haute (Bluetooth inclus)"
            isChecked = Prefs.speak(this@MainActivity)
        }
        vibrate = Switch(this).apply {
            text = "Vibration courte quand la photo est prise"
            isChecked = Prefs.vibrate(this@MainActivity)
        }
        root.addView(speak)
        root.addView(vibrate)

        root.addView(button("Enregistrer") {
            save()
            Toast.makeText(this, "Enregistré", Toast.LENGTH_SHORT).show()
            refreshStatus()
        })
        root.addView(button("Test : prendre une photo maintenant") {
            save()
            if (!CaptureService.requestCapture()) {
                Toast.makeText(this, "Active d'abord le système (interrupteur du haut)", Toast.LENGTH_LONG).show()
            } else {
                Toast.makeText(this, "Photo en cours… la réponse arrive dans la notification", Toast.LENGTH_LONG).show()
            }
        })
        root.addView(button("Nouvelle conversation avec Gemini (oublier les photos précédentes)") {
            CaptureService.resetConversation()
            Toast.makeText(this, "Conversation réinitialisée", Toast.LENGTH_SHORT).show()
        })
        root.addView(TextView(this).apply {
            text = "Astuce : ajoute la tuile « Photo → Gemini » dans tes réglages rapides " +
                "(glisse depuis le haut, icône crayon) pour activer / désactiver en un tap."
            textSize = 13f
            setPadding(0, dp(16), 0, 0)
        })
    }

    private fun onMasterToggled(checked: Boolean) {
        save()
        if (checked) {
            if (!hasCamera()) {
                requestBasicPermissions()
                setSwitch(false)
                return
            }
            if (Prefs.apiKey(this).isEmpty()) {
                Toast.makeText(this, "Saisis d'abord ta clé API Gemini", Toast.LENGTH_LONG).show()
                setSwitch(false)
                return
            }
            CaptureService.start(this)
        } else {
            CaptureService.stop(this)
        }
        masterSwitch.postDelayed({ refreshStatus() }, 500)
    }

    private fun save() {
        if (!::apiKey.isInitialized) return
        Prefs.save(
            this,
            apiKey.text.toString(),
            model.text.toString(),
            prompt.text.toString(),
            speak.isChecked,
            vibrate.isChecked,
            volUp.isChecked,
        )
    }

    private fun refreshStatus() {
        val running = CaptureService.running
        setSwitch(running)
        fun mark(ok: Boolean) = if (ok) "✅" else "❌"
        status.text = buildString {
            appendLine("${mark(running)} Système ${if (running) "ACTIVÉ" else "désactivé"}")
            appendLine("${mark(hasCamera())} Permission caméra")
            appendLine("${mark(isAccessibilityOn())} Boutons de volume (accessibilité)")
            append("${mark(Prefs.apiKey(this@MainActivity).isNotEmpty())} Clé API Gemini")
        }
    }

    private fun setSwitch(value: Boolean) {
        updatingSwitch = true
        masterSwitch.isChecked = value
        updatingSwitch = false
    }

    private fun hasCamera() =
        checkSelfPermission(Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED

    private fun requestBasicPermissions() {
        val perms = mutableListOf(Manifest.permission.CAMERA)
        if (Build.VERSION.SDK_INT >= 33) perms.add(Manifest.permission.POST_NOTIFICATIONS)
        requestPermissions(perms.toTypedArray(), 1)
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        refreshStatus()
    }

    private fun isAccessibilityOn(): Boolean {
        val enabled = Settings.Secure.getString(contentResolver, Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES)
            ?: return false
        val cn = ComponentName(this, VolumeKeyService::class.java)
        return enabled.split(':').any {
            it.equals(cn.flattenToString(), true) || it.equals(cn.flattenToShortString(), true)
        }
    }

    private fun dp(v: Int) = (v * resources.displayMetrics.density).toInt()

    private fun label(text: String) = TextView(this).apply {
        this.text = text
        textSize = 14f
        setPadding(0, dp(14), 0, dp(2))
    }

    private fun edit(value: String, hint: String) = EditText(this).apply {
        setText(value)
        this.hint = hint
        setSingleLine(false)
    }

    private fun button(text: String, onClick: () -> Unit) = Button(this).apply {
        this.text = text
        isAllCaps = false
        setOnClickListener { onClick() }
        layoutParams = LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT,
            LinearLayout.LayoutParams.WRAP_CONTENT,
        ).apply { topMargin = dp(8) }
    }
}
