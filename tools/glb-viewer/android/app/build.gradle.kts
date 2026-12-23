import java.util.Properties

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// keystore.properties 有填就用自己的金鑰簽署，沒有就用這台電腦的 debug 金鑰（方便側載）
val keyFile = rootProject.file("keystore.properties")
val keys = Properties().apply { if (keyFile.exists()) keyFile.inputStream().use { load(it) } }

// 網頁只有一份：直接拿 ../dist/index.html，不在這裡放副本
abstract class CopyPage : DefaultTask() {
    @get:InputFile
    abstract val page: RegularFileProperty

    @get:OutputDirectory
    abstract val out: DirectoryProperty

    @TaskAction
    fun run() {
        page.get().asFile.copyTo(out.get().asFile.resolve("web/index.html"), overwrite = true)
    }
}

val copyPage = tasks.register<CopyPage>("copyPage") {
    page.set(rootProject.layout.projectDirectory.file("../dist/index.html"))
}

android {
    namespace = "com.columbina.glbviewer"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.columbina.glbviewer"
        minSdk = 29
        targetSdk = 35
        versionCode = 3
        versionName = "1.1.1"
    }
    signingConfigs {
        if (keyFile.exists()) create("own") {
            storeFile = rootProject.file(keys.getProperty("storeFile"))
            storePassword = keys.getProperty("storePassword")
            keyAlias = keys.getProperty("keyAlias")
            keyPassword = keys.getProperty("keyPassword")
        }
    }
    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.findByName("own") ?: signingConfigs.getByName("debug")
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
}

androidComponents {
    onVariants { v -> v.sources.assets?.addGeneratedSourceDirectory(copyPage, CopyPage::out) }
}
