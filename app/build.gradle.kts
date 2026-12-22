plugins { id("com.android.application") }
android {
    namespace = "com.marko.ultrared"
    compileSdk = 36
    defaultConfig {
        applicationId = "com.marko.ultrared.watch8"
        minSdk = 33
        targetSdk = 36
        versionCode = 10
        versionName = "1.3"
    }
    buildTypes {
        debug {
            isMinifyEnabled = true
            isShrinkResources = false
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"))
        }
        release {
            isMinifyEnabled = true
            isShrinkResources = false
            signingConfig = signingConfigs.getByName("debug")
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"))
        }
    }
}
