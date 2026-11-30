plugins {
    alias(libs.plugins.android.application)
}

android {
    namespace = "com.example.locacar"
    compileSdk {
        version = release(37)
    }

    defaultConfig {
        applicationId = "com.example.locacar"
        minSdk = 26
        targetSdk = 37
        versionCode = 1
        versionName = "1.0"
    }

    buildTypes {
        release {
            optimization {
                enable = false
            }
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }
}

dependencies {
    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.appcompat)
    implementation(libs.material)
    implementation(libs.androidx.constraintlayout)
    implementation(libs.androidx.recyclerview)
    testImplementation(libs.junit)
}

// Tâche utilitaire : compile l'APK puis lance le parcours de test + captures d'écran sur l'émulateur (adb)
tasks.register<Exec>("capturesPortfolio") {
    group = "portfolio"
    description = "Installe LocaCar sur l'émulateur et prend les captures du portfolio"
    dependsOn("assembleDebug")
    workingDir = rootDir
    commandLine(
        "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
        "-File", "outils/capture_portfolio.ps1", "-SkipBuild"
    )
    isIgnoreExitValue = true
}
