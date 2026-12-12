package app.photogemini

import android.Manifest
import android.app.Activity
import android.content.ComponentName
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.text.Editable
import android.text.TextWatcher
import android.view.View
import android.widget.EditText
import android.widget.HorizontalScrollView
import android.widget.LinearLayout
import android.widget.RadioButton
import android.widget.RadioGroup
import android.widget.ScrollView
import android.widget.SeekBar
import android.widget.Switch
import android.widget.TextView
import android.widget.Toast

/**
 * Écran de réglages, en cartes sur fond sombre.
 * Tout est construit en code (voir Ui.kt) : pas de fichier de mise en page.
 */
class MainActivity : Activity() {

    private val ui = Ui(this)

    // Carte « état »
    private lateinit var stateCard: LinearLayout
    private lateinit var stateTitle: TextView
    private lateinit var stateHint: TextView
    private lateinit var masterSwitch: Switch
    private var updatingSwitch = false

    // Carte « mise en route »
    private lateinit var cameraRow: StatusRow
    private lateinit var accessRow: StatusRow
    private lateinit var keyRow: StatusRow
    private lateinit var accessButton: View
    private lateinit var permButton: View

    // Réglages
    private lateinit var apiKey: EditText
    private lateinit var model: EditText
    private lateinit var prompt: EditText
    private lateinit var vibrate: Switch
    private lateinit var volUp: RadioButton
    private lateinit var volDown: RadioButton
    private val modelChips = mutableListOf<Pair<String, TextView>>()

    // Carte « voix »
    private lateinit var speak: Switch
    private lateinit var voiceGemini: RadioButton
    private lateinit var voicePhone: RadioButton
    private lateinit var waitSound: Switch
    private lateinit var rateBar: SeekBar
    private lateinit var rateLabel: TextView
    private var selectedVoice = ""
    private val voiceChips = mutableListOf<Pair<String, TextView>>()
    // Créés seulement si on appuie sur « Écouter un exemple ».
    private val previewVoiceLazy = lazy { GeminiVoice(applicationContext) }
    private val previewSpeakerLazy = lazy { Speaker(applicationContext) }
    private val previewVoice by previewVoiceLazy
    private val previewSpeaker by previewSpeakerLazy

    // Mise à jour
    private lateinit var updateCard: LinearLayout
    private lateinit var updateTitle: TextView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        title = getString(R.string.app_name)
        buildUi()
        if (Prefs.apiKey(this).isEmpty()) requestBasicPermissions()
        checkForUpdate()
    }

    override fun onResume() {
        super.onResume()
        refreshStatus()
    }

    override fun onPause() {
        save()
        super.onPause()
    }

    override fun onDestroy() {
        if (previewVoiceLazy.isInitialized()) previewVoice.stop()
        if (previewSpeakerLazy.isInitialized()) previewSpeaker.shutdown()
        super.onDestroy()
    }

    // ---------- Construction de l'écran ----------

    private fun buildUi() {
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(ui.dp(18), ui.dp(20), ui.dp(18), ui.dp(36))
        }
        setContentView(ScrollView(this).apply {
            fitsSystemWindows = true
            setBackgroundColor(Palette.BG)
            addView(root)
        })

        root.addView(header())
        root.addView(updateCard())
        root.addView(stateCard())
        root.addView(setupCard())
        root.addView(geminiCard())
        root.addView(voiceCard())
        root.addView(optionsCard())

        root.addView(ui.primaryButton("Prendre une photo de test") { testCapture() }.apply {
            (layoutParams as LinearLayout.LayoutParams).topMargin = ui.dp(18)
        })
        root.addView(ui.secondaryButton("Historique des photos") {
            startActivity(Intent(this, HistoryActivity::class.java))
        })
        root.addView(ui.secondaryButton("Enregistrer") {
            save()
            toast("Enregistré")
            refreshStatus()
        })
        root.addView(ui.secondaryButton("Nouvelle conversation") {
            CaptureService.resetConversation()
            toast("Gemini a oublié les photos précédentes")
        })
        root.addView(ui.text(
            "Double appui rapide sur le bouton de volume : Gemini répète sa dernière réponse.\n\n" +
                "Astuce : ajoute la tuile « Photo → Gemini » dans tes réglages rapides " +
                "(glisse depuis le haut, icône crayon) pour activer ou désactiver en un geste.",
            13f, Palette.MUTED,
        ).apply { setPadding(ui.dp(4), ui.dp(18), ui.dp(4), 0) })
    }

    private fun header() = LinearLayout(this).apply {
        orientation = LinearLayout.VERTICAL
        setPadding(ui.dp(4), 0, ui.dp(4), ui.dp(4))
        addView(ui.text("Photo → Gemini", 30f).apply { typeface = android.graphics.Typeface.SERIF })
        addView(ui.text("Un appui sur le volume, une photo, la réponse à l'oreille.", 14f, Palette.MUTED)
            .apply { setPadding(0, ui.dp(4), 0, 0) })
        addView(ui.text("Version n°${Updater.installedVersion(this@MainActivity)}", 12f, Palette.HINT)
            .apply { setPadding(0, ui.dp(6), 0, 0) })
    }

    private fun updateCard() = ui.card().apply {
        updateCard = this
        visibility = View.GONE
        background = ui.rounded(0x26D97757, 20, Palette.ACCENT)
        updateTitle = ui.text("", 17f, bold = true)
        addView(updateTitle)
        addView(ui.text(
            "Télécharge-la, ouvre le fichier puis appuie sur « Mettre à jour ». Tes réglages sont gardés.",
            14f, Palette.MUTED,
        ).apply { setPadding(0, ui.dp(4), 0, 0) })
        addView(ui.primaryButton("Télécharger la mise à jour") { openUrl(Updater.DOWNLOAD_URL) })
    }

    private fun stateCard() = ui.card().apply {
        stateCard = this
        stateTitle = ui.text("", 24f, bold = true)
        stateHint = ui.text("", 14f, Palette.MUTED).apply { setPadding(0, ui.dp(2), 0, 0) }
        val texts = LinearLayout(this@MainActivity).apply {
            orientation = LinearLayout.VERTICAL
            layoutParams = LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f)
            addView(stateTitle)
            addView(stateHint)
        }
        masterSwitch = Switch(this@MainActivity).apply {
            scaleX = 1.25f
            scaleY = 1.25f
            setOnCheckedChangeListener { _, checked -> if (!updatingSwitch) onMasterToggled(checked) }
        }
        addView(ui.row(texts, masterSwitch))
    }

    private fun setupCard() = ui.card().apply {
        addView(ui.sectionTitle("Mise en route"))
        cameraRow = ui.statusRow()
        accessRow = ui.statusRow()
        keyRow = ui.statusRow()
        addView(cameraRow.view)
        addView(accessRow.view)
        addView(keyRow.view)
        permButton = ui.secondaryButton("Autoriser caméra et notifications") { requestBasicPermissions() }
        accessButton = ui.secondaryButton("Autoriser les boutons de volume") {
            startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
            toast("Cherche « Photo → Gemini » et active-le")
        }
        addView(permButton)
        addView(accessButton)
    }

    private fun geminiCard() = ui.card().apply {
        addView(ui.sectionTitle("Gemini"))

        addView(ui.label("Clé API"))
        apiKey = ui.field(Prefs.apiKey(this@MainActivity), "AIza…", secret = true)
        addView(apiKey)
        addView(ui.text("Obtenir une clé gratuite sur aistudio.google.com/apikey ›", 13f, Palette.ACCENT).apply {
            setPadding(0, ui.dp(8), 0, 0)
            setOnClickListener { openUrl("https://aistudio.google.com/apikey") }
        })

        addView(ui.label("Modèle"))
        model = ui.field(Prefs.model(this@MainActivity), Prefs.DEFAULT_MODEL)
        model.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {}
            override fun afterTextChanged(s: Editable?) = refreshChips()
        })
        addView(model)
        val chipsRow = LinearLayout(this@MainActivity).apply { setPadding(0, ui.dp(10), 0, 0) }
        for (choice in Prefs.MODEL_CHOICES) {
            val chip = ui.chip(choice.label) { model.setText(choice.id) }
            modelChips.add(choice.id to chip)
            chipsRow.addView(chip)
        }
        addView(HorizontalScrollView(this@MainActivity).apply {
            isHorizontalScrollBarEnabled = false
            addView(chipsRow)
        })
        refreshChips()

        addView(ui.label("Consigne envoyée avec chaque photo"))
        prompt = ui.field(Prefs.prompt(this@MainActivity), Prefs.DEFAULT_PROMPT, multiLine = true)
        addView(prompt)
    }

    private fun optionsCard() = ui.card().apply {
        addView(ui.sectionTitle("Options"))
        addView(ui.label("Bouton qui prend la photo"))
        volUp = radio("Volume +")
        volDown = radio("Volume −")
        addView(RadioGroup(this@MainActivity).apply {
            orientation = RadioGroup.HORIZONTAL
            addView(volUp)
            addView(volDown)
        })
        if (Prefs.useVolumeUp(this@MainActivity)) volUp.isChecked = true else volDown.isChecked = true

        vibrate = option("Vibrer quand la photo est prise", Prefs.vibrate(this@MainActivity))
        addView(vibrate)
    }

    private fun voiceCard() = ui.card().apply {
        val ctx = this@MainActivity
        addView(ui.sectionTitle("Voix"))
        speak = option("Lire la réponse à voix haute (Bluetooth inclus)", Prefs.speak(ctx)).apply {
            setPadding(0, 0, 0, 0)
        }
        addView(speak)

        addView(ui.label("Quelle voix ?"))
        voiceGemini = radio("Gemini · naturelle")
        voicePhone = radio("Téléphone · instantanée")
        addView(RadioGroup(ctx).apply {
            orientation = RadioGroup.HORIZONTAL
            addView(voiceGemini)
            addView(voicePhone)
        })
        if (Prefs.useGeminiVoice(ctx)) voiceGemini.isChecked = true else voicePhone.isChecked = true
        addView(ui.text(
            "La voix Gemini démarre environ une seconde plus tard. Si elle est indisponible " +
                "(réseau, quota gratuit), l'appli prend automatiquement la voix du téléphone.",
            13f, Palette.MUTED,
        ).apply { setPadding(0, ui.dp(6), 0, 0) })

        addView(ui.label("Voix Gemini"))
        selectedVoice = Prefs.geminiVoice(ctx)
        val chipsRow = LinearLayout(ctx)
        for (choice in Prefs.GEMINI_VOICES) {
            val chip = ui.chip(choice.label) {
                selectedVoice = choice.id
                refreshVoiceChips()
            }
            voiceChips.add(choice.id to chip)
            chipsRow.addView(chip)
        }
        addView(HorizontalScrollView(ctx).apply {
            isHorizontalScrollBarEnabled = false
            addView(chipsRow)
        })
        refreshVoiceChips()

        rateLabel = ui.label("")
        addView(rateLabel)
        rateBar = SeekBar(ctx).apply {
            max = 8 // 0,7× … 1,5× par pas de 0,1
            progress = ((Prefs.speechRate(ctx) - 0.7f) * 10).toInt().coerceIn(0, 8)
            setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(bar: SeekBar?, value: Int, fromUser: Boolean) = refreshRateLabel()
                override fun onStartTrackingTouch(bar: SeekBar?) {}
                override fun onStopTrackingTouch(bar: SeekBar?) {}
            })
        }
        addView(rateBar)
        refreshRateLabel()

        waitSound = option("Petit bip pendant que Gemini réfléchit", Prefs.waitSound(ctx))
        addView(waitSound)
        addView(ui.secondaryButton("Écouter un exemple") { previewVoiceSample() })
    }

    private fun currentRate() = 0.7f + rateBar.progress / 10f

    private fun refreshRateLabel() {
        rateLabel.text = "Vitesse de lecture : ${"%.1f".format(currentRate())}×"
    }

    private fun refreshVoiceChips() {
        for ((id, chip) in voiceChips) ui.styleChip(chip, id == selectedVoice)
    }

    /** Lit une phrase d'exemple avec les réglages affichés (même avant d'activer le système). */
    private fun previewVoiceSample() {
        save()
        val sample = "Bonjour ! Voici ma voix pour lire les réponses de Gemini."
        val rate = currentRate()
        previewVoice.stop()
        previewSpeaker.stop()
        if (!voiceGemini.isChecked) {
            previewSpeaker.speak(sample, rate)
            return
        }
        if (Prefs.apiKey(this).isEmpty()) {
            toast("Saisis d'abord ta clé API Gemini")
            return
        }
        toast("Préparation de la voix Gemini…")
        Thread {
            try {
                previewVoice.speak(sample, rate) {}
            } catch (e: Exception) {
                runOnUiThread { toast("Voix Gemini indisponible : ${e.message}. Voix du téléphone utilisée.") }
                previewSpeaker.speak(sample, rate)
            }
        }.start()
    }

    private fun radio(label: String) = RadioButton(this).apply {
        text = label
        textSize = 15f
        setTextColor(Palette.TEXT)
        setPadding(ui.dp(4), 0, ui.dp(20), 0)
    }

    private fun option(label: String, checked: Boolean) = Switch(this).apply {
        text = label
        textSize = 15f
        setTextColor(Palette.TEXT)
        isChecked = checked
        setPadding(0, ui.dp(12), 0, 0)
    }

    // ---------- Actions ----------

    private fun onMasterToggled(checked: Boolean) {
        save()
        if (checked) {
            if (!hasCamera()) {
                requestBasicPermissions()
                setSwitch(false)
                return
            }
            if (Prefs.apiKey(this).isEmpty()) {
                toast("Saisis d'abord ta clé API Gemini")
                setSwitch(false)
                return
            }
            CaptureService.start(this)
        } else {
            CaptureService.stop(this)
        }
        masterSwitch.postDelayed({ refreshStatus() }, 500)
    }

    private fun testCapture() {
        save()
        if (CaptureService.requestCapture()) {
            toast("Photo en cours… la réponse arrive dans la notification")
        } else {
            toast("Active d'abord le système (interrupteur en haut)")
        }
    }

    private fun save() {
        if (!::vibrate.isInitialized) return // écran pas encore construit (vibrate = dernier réglage créé)
        Prefs.save(
            this,
            Prefs.Settings(
                apiKey = apiKey.text.toString(),
                model = model.text.toString(),
                prompt = prompt.text.toString(),
                speak = speak.isChecked,
                vibrate = vibrate.isChecked,
                useVolumeUp = volUp.isChecked,
                useGeminiVoice = voiceGemini.isChecked,
                geminiVoice = selectedVoice,
                speechRate = currentRate(),
                waitSound = waitSound.isChecked,
            ),
        )
    }

    /** Demande à GitHub (en arrière-plan) s'il existe une version plus récente. */
    private fun checkForUpdate() {
        val app = applicationContext
        Thread {
            val newer = Updater.newerVersion(app) ?: return@Thread
            runOnUiThread {
                if (isFinishing) return@runOnUiThread
                updateTitle.text = "Nouvelle version n°$newer disponible"
                updateCard.visibility = View.VISIBLE
            }
        }.start()
    }

    // ---------- Affichage de l'état ----------

    private fun refreshStatus() {
        val running = CaptureService.running
        setSwitch(running)
        val key = if (Prefs.useVolumeUp(this)) "Volume +" else "Volume −"
        stateTitle.text = if (running) "Activé" else "Désactivé"
        stateTitle.setTextColor(if (running) Palette.ACCENT else Palette.TEXT)
        stateHint.text = if (running) "$key prend une photo et l'envoie à Gemini." else "Le volume fonctionne normalement."
        stateCard.background = ui.rounded(Palette.CARD, 20, if (running) Palette.ACCENT else Palette.BORDER)

        val camera = hasCamera()
        val access = isAccessibilityOn()
        val hasKey = Prefs.apiKey(this).isNotEmpty()
        cameraRow.set(camera, if (camera) "Caméra autorisée" else "Caméra pas encore autorisée")
        accessRow.set(access, if (access) "Boutons de volume captés" else "Accessibilité à activer")
        keyRow.set(hasKey, if (hasKey) "Clé API enregistrée" else "Clé API manquante")
        permButton.visibility = if (camera) View.GONE else View.VISIBLE
        accessButton.visibility = if (access) View.GONE else View.VISIBLE
    }

    private fun refreshChips() {
        val current = model.text.toString().trim()
        for ((id, chip) in modelChips) ui.styleChip(chip, id == current)
    }

    private fun setSwitch(value: Boolean) {
        updatingSwitch = true
        masterSwitch.isChecked = value
        updatingSwitch = false
    }

    // ---------- Permissions et utilitaires ----------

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

    private fun openUrl(url: String) {
        try {
            startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
        } catch (_: Exception) {
            toast("Aucun navigateur trouvé")
        }
    }

    private fun toast(message: String) = Toast.makeText(this, message, Toast.LENGTH_LONG).show()
}
