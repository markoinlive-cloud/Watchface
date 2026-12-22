plugins { id("com.android.application") }
android {
    namespace = "com.marko.ultrared"
    compileSdk = 36
    defaultConfig {
        applicationId = "com.marko.ultrared"
        minSdk = 33
        targetSdk = 36
        versionCode = 2
        versionName = "1.1"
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
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"))
        }
    }
}