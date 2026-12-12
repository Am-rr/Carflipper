plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "app.photogemini"
    compileSdk = 35

    defaultConfig {
        applicationId = "app.photogemini"
        minSdk = 29
        targetSdk = 34
        // Numéro de la compilation GitHub (apk-N) : sert à détecter les mises à jour dans l'appli.
        val build = (project.findProperty("buildNumber") as String?)?.toIntOrNull() ?: 1
        versionCode = build
        versionName = "1.$build"
    }

    // Toujours la même clé de signature : Android accepte alors d'installer
    // une nouvelle version par-dessus l'ancienne (sans désinstaller, réglages gardés).
    signingConfigs {
        getByName("debug") {
            storeFile = file("signing/photogemini.p12")
            storeType = "pkcs12"
            storePassword = "photogemini"
            keyAlias = "photogemini"
            keyPassword = "photogemini"
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
}

// Volontairement aucune dépendance externe : uniquement l'API Android.
