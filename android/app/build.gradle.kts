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
        versionCode = 19
        versionName = "1.6.12"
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
    // 個人圖示（tools/personal_icon.py 產生，不進版本控制）：存在時覆蓋預設圖示
    if (file("src/personal/res").exists()) {
        sourceSets.getByName("debug").res.srcDirs("src/personal/res")
        sourceSets.getByName("release").res.srcDirs("src/personal/res")
    }
    androidResources {
        // wasm / zip 不再壓縮，WebView 讀取較快
        noCompress += listOf("wasm", "zip")
    }
}

dependencies {
    implementation("androidx.webkit:webkit:1.12.1")
}
