package com.columbina.glbviewer

import android.annotation.SuppressLint
import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.view.View
import android.view.WindowInsets
import android.webkit.RenderProcessGoneDetail
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout

/** 整個介面都是網頁（assets/web/index.html），這裡只負責開檔、存檔、返回鍵與系統列。 */
class MainActivity : Activity() {
    private lateinit var web: WebView
    private lateinit var root: FrameLayout
    private lateinit var inbox: Inbox
    private var picking: ValueCallback<Array<Uri>>? = null

    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        inbox = Inbox(contentResolver)
        // 從最近使用列表重開時，舊的 intent 會再送一次，權限已經失效，不處理
        val replay = state != null || (intent.flags and Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY) != 0
        if (!replay) inbox.accept(intent)

        root = FrameLayout(this)
        root.setBackgroundColor(getColor(R.color.bar))
        // Android 15 起強制全螢幕，所有版本統一自己留白，避免被系統列與鍵盤蓋住
        root.setOnApplyWindowInsetsListener { v, insets ->
            if (Build.VERSION.SDK_INT >= 30) {
                val b = insets.getInsets(WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout() or WindowInsets.Type.ime())
                v.setPadding(b.left, b.top, b.right, b.bottom)
                WindowInsets.CONSUMED
            } else {
                @Suppress("DEPRECATION")
                v.setPadding(insets.systemWindowInsetLeft, insets.systemWindowInsetTop, insets.systemWindowInsetRight, insets.systemWindowInsetBottom)
                @Suppress("DEPRECATION")
                insets.consumeSystemWindowInsets()
            }
        }
        if (Build.VERSION.SDK_INT >= 30) {
            window.setDecorFitsSystemWindows(false)
        } else {
            @Suppress("DEPRECATION")
            window.decorView.systemUiVisibility = window.decorView.systemUiVisibility or View.SYSTEM_UI_FLAG_LAYOUT_STABLE or
                View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN or View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
        }
        web = createWeb()
        root.addView(web, FrameLayout.LayoutParams(FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT))
        setContentView(root)
        web.loadUrl("$ORIGIN/index.html")
        checkEngine()
    }

    @SuppressLint("SetJavaScriptEnabled")
    private fun createWeb() = WebView(this).apply {
        with(settings) {
            javaScriptEnabled = true
            domStorageEnabled = true
            allowFileAccess = false
            allowContentAccess = true // 讀取系統選擇器選到的檔案
            cacheMode = WebSettings.LOAD_NO_CACHE
            setSupportZoom(false)
            textZoom = 100
        }
        setBackgroundColor(getColor(R.color.bar))
        overScrollMode = View.OVER_SCROLL_NEVER
        isVerticalScrollBarEnabled = false
        addJavascriptInterface(Bridge(this@MainActivity, inbox), "GlbApp")
        webViewClient = Client()
        webChromeClient = Chrome()
        WebView.setWebContentsDebuggingEnabled(BuildConfig.DEBUG)
    }

    /** 頁面與傳入的檔案都由 App 提供，其他網址一律擋掉。 */
    private inner class Client : WebViewClient() {
        override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? {
            val url = request.url
            if (url.scheme == "blob" || url.scheme == "data") return null
            val path = url.path.orEmpty()
            if (url.host == HOST) {
                if (path == "/index.html") return WebResourceResponse("text/html", "utf-8", assets.open("web/index.html"))
                if (path.startsWith("/inbox/")) {
                    val body = path.removePrefix("/inbox/").toIntOrNull()?.let { inbox.open(it) }
                    if (body != null) return WebResourceResponse("application/octet-stream", null, body)
                }
            }
            return WebResourceResponse("text/plain", "utf-8", 404, "Not Found", emptyMap(), "".byteInputStream())
        }

        override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest) = true

        /** 模型太大把繪圖程序撐爆時，重開頁面，不讓整個 App 閃退。 */
        override fun onRenderProcessGone(view: WebView, detail: RenderProcessGoneDetail): Boolean {
            root.removeView(view)
            view.destroy()
            recreate()
            return true
        }
    }

    private inner class Chrome : WebChromeClient() {
        override fun onShowFileChooser(view: WebView, callback: ValueCallback<Array<Uri>>, params: FileChooserParams): Boolean {
            picking?.onReceiveValue(null)
            picking = callback
            // .glb、.vrm 在多數手機沒有對應的類型，篩選會讓檔案變成灰色不能選，所以全部開放
            val pick = Intent(Intent.ACTION_OPEN_DOCUMENT).apply {
                addCategory(Intent.CATEGORY_OPENABLE)
                type = "*/*"
                putExtra(Intent.EXTRA_ALLOW_MULTIPLE, params.mode == FileChooserParams.MODE_OPEN_MULTIPLE)
            }
            return try {
                @Suppress("DEPRECATION")
                startActivityForResult(pick, PICK)
                true
            } catch (_: Exception) {
                picking = null
                false
            }
        }
    }

    @Deprecated("Deprecated in Java")
    override fun onActivityResult(request: Int, result: Int, data: Intent?) {
        @Suppress("DEPRECATION")
        super.onActivityResult(request, result, data)
        if (request != PICK) return
        val uris = ArrayList<Uri>()
        if (result == RESULT_OK && data != null) {
            data.clipData?.let { c -> for (i in 0 until c.itemCount) uris += c.getItemAt(i).uri }
            if (uris.isEmpty()) data.data?.let { uris += it }
        }
        picking?.onReceiveValue(if (uris.isEmpty()) null else uris.toTypedArray())
        picking = null
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        if (inbox.accept(intent)) web.evaluateJavascript("globalThis.glbViewer?.receive?.()", null)
    }

    /** 先讓網頁關對話框、離開走動模式、取消選取；都沒有才離開 App。 */
    @Deprecated("Deprecated in Java")
    override fun onBackPressed() {
        web.evaluateJavascript("globalThis.glbViewer?.back?.() === true") { if (it != "true") moveTaskToBack(true) }
    }

    override fun onResume() {
        super.onResume()
        web.onResume()
    }

    override fun onPause() {
        web.onPause()
        super.onPause()
    }

    override fun onDestroy() {
        web.destroy()
        super.onDestroy()
    }

    /** 頁面用到較新的 CSS 與 JavaScript，WebView 太舊會排版錯亂，先提醒更新。 */
    private fun checkEngine() {
        val now = WebView.getCurrentWebViewPackage()?.versionName?.substringBefore('.')?.toIntOrNull() ?: return
        if (now >= ENGINE) return
        AlertDialog.Builder(this)
            .setTitle("請更新 Android System WebView")
            .setMessage("目前是第 $now 版，至少需要第 $ENGINE 版，畫面才會正常。可以到 Play 商店更新。")
            .setPositiveButton("去更新") { _, _ ->
                runCatching { startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("market://details?id=com.google.android.webview"))) }
            }
            .setNegativeButton("先用看看", null)
            .show()
    }

    companion object {
        const val HOST = "appassets.androidplatform.net"
        const val ORIGIN = "https://$HOST"
        private const val PICK = 1
        private const val ENGINE = 123
    }
}
