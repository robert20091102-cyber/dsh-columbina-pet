package com.columbina.mmdpet

import android.annotation.SuppressLint
import android.content.Context
import android.graphics.Color
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.webkit.WebViewAssetLoader

/** 以 https://appassets.androidplatform.net/assets/ 提供 assets（讓 fetch / wasm / IndexedDB 正常運作，完全離線）。 */
object WebSetup {
    const val ORIGIN = "https://appassets.androidplatform.net"
    const val APP_URL = "$ORIGIN/assets/web/index.html"
    const val PET_URL = "$ORIGIN/assets/web/index.html?mode=pet"

    @SuppressLint("SetJavaScriptEnabled")
    fun create(context: Context, bridge: Bridge, transparent: Boolean): WebView {
        val loader = WebViewAssetLoader.Builder()
            .addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(context))
            .build()
        val web = WebView(context)
        with(web.settings) {
            javaScriptEnabled = true
            domStorageEnabled = true
            databaseEnabled = true
            allowFileAccess = false
            allowContentAccess = true
            mediaPlaybackRequiresUserGesture = false
            cacheMode = WebSettings.LOAD_NO_CACHE
            setSupportZoom(false)
            builtInZoomControls = false
            displayZoomControls = false
            textZoom = 100
        }
        if (transparent) web.setBackgroundColor(Color.TRANSPARENT)
        else web.setBackgroundColor(Color.parseColor("#1d1830"))
        web.isVerticalScrollBarEnabled = false
        web.isHorizontalScrollBarEnabled = false
        web.overScrollMode = WebView.OVER_SCROLL_NEVER
        web.webViewClient = object : WebViewClient() {
            override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? {
                val url = request.url
                if (url.host != "appassets.androidplatform.net") {
                    // 離線 App：除了本機資源與 blob/data 以外一律不連網
                    return if (url.scheme == "blob" || url.scheme == "data") null
                    else WebResourceResponse("text/plain", "utf-8", 403, "offline", emptyMap(), null)
                }
                val res = loader.shouldInterceptRequest(url) ?: return null
                if (url.path?.endsWith(".wasm") == true) res.mimeType = "application/wasm"
                return res
            }

            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest) = true
        }
        web.addJavascriptInterface(bridge, "Android")
        if (BuildConfig.DEBUG) WebView.setWebContentsDebuggingEnabled(true)
        return web
    }
}
