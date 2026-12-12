plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.columbina.mmdpet"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.columbina.mmdpet"
        minSdk = 26
        targetSdk = 35
        versionCode = 2
        versionName = "1.1.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            // 方便側載：沒有自訂簽章時用 debug 金鑰簽署 release 版
            signingConfig = signingConfigs.getByName("debug")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
    buildFeatures {
        buildConfig = true
    }
    androidResources {
        // wasm / zip 不再壓縮，WebView 讀取較快
        noCompress += listOf("wasm", "zip")
    }
}

dependencies {
    implementation("androidx.webkit:webkit:1.12.1")
}
