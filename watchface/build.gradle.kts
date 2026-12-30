plugins {
    alias(libs.plugins.android.application)
}

android {
    enableKotlin = false
    namespace = "io.github.niezalogowany22.nightgauges"
    compileSdk = 34

    defaultConfig {
        applicationId = "io.github.niezalogowany22.nightgauges"
        minSdk = 34 // Wear OS 5: pogoda wymaga Watch Face Format v2
        targetSdk = 34
        versionCode = 3
        versionName = "1.2"
    }

    // Klucz podpisu przychodzi z sekretów GitHuba (KEYSTORE_BASE64, KEYSTORE_PASSWORD).
    // Bez nich lokalny build używa zwykłego klucza debug.
    val keystorePath = System.getenv("KEYSTORE_FILE")
    if (keystorePath != null) {
        signingConfigs {
            create("release") {
                storeFile = file(keystorePath)
                storePassword = System.getenv("KEYSTORE_PASSWORD")
                keyAlias = "nightgauges"
                keyPassword = System.getenv("KEYSTORE_PASSWORD")
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = true
            isShrinkResources = false
            signingConfig = signingConfigs.getByName(if (keystorePath != null) "release" else "debug")
        }
        debug {
            isMinifyEnabled = true
        }
    }
}
