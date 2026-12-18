plugins { id("com.android.application") version "8.7.3"; id("org.jetbrains.kotlin.android") version "2.0.21" }
android {
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    namespace = "com.deltax.translator"; compileSdk = 35
defaultConfig { applicationId = "com.deltax.translator"; minSdk = 26; targetSdk = 35; versionCode = 4; versionName = "0.4" } }

dependencies { implementation("com.google.mlkit:translate:17.0.3") }
