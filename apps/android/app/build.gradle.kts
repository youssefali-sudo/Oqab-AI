plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    buildFeatures { buildConfig = true }
    namespace = "ai.oqab.android"
    compileSdk = 35
    defaultConfig {
        applicationId = "ai.oqab.android"
        minSdk = 24
        targetSdk = 35
        versionCode = 1
        versionName = "0.1.0"
        buildConfigField("String", "OQAB_WEB_URL", "\"https://oqab-ai-open.vercel.app/\"")
    }
}
