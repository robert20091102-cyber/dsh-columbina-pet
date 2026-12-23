package com.columbina.glbviewer

import android.app.Activity
import android.content.ClipData
import android.content.ClipboardManager
import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Environment
import android.provider.MediaStore
import android.util.Base64
import android.webkit.JavascriptInterface
import org.json.JSONArray
import org.json.JSONObject
import java.io.OutputStream
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.atomic.AtomicInteger

/** 網頁看到的 window.GlbApp。方法都在 WebView 的背景執行緒呼叫。 */
class Bridge(private val activity: Activity, private val inbox: Inbox) {
    private class Job(val uri: Uri, val mime: String, val out: OutputStream)

    private val jobs = ConcurrentHashMap<Int, Job>()
    private val done = ConcurrentHashMap<Int, Pair<Uri, String>>()
    private val next = AtomicInteger(1)
    private val resolver get() = activity.contentResolver

    /** 開始存檔到「下載」資料夾，寫完前其他 App 看不到。失敗回傳 -1。 */
    @JavascriptInterface
    fun saveBegin(name: String): Int = try {
        val mime = mimeOf(name)
        val values = ContentValues().apply {
            put(MediaStore.Downloads.DISPLAY_NAME, name)
            put(MediaStore.Downloads.MIME_TYPE, mime)
            put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS)
            put(MediaStore.Downloads.IS_PENDING, 1)
        }
        val uri = resolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values)!!
        val id = next.getAndIncrement()
        jobs[id] = Job(uri, mime, resolver.openOutputStream(uri)!!)
        id
    } catch (_: Exception) {
        -1
    }

    @JavascriptInterface
    fun saveChunk(id: Int, base64: String): Boolean = try {
        jobs.getValue(id).out.write(Base64.decode(base64, Base64.DEFAULT))
        true
    } catch (_: Exception) {
        false
    }

    @JavascriptInterface
    fun saveEnd(id: Int): Boolean = try {
        val job = jobs.getValue(id)
        job.out.close()
        resolver.update(job.uri, ContentValues().apply { put(MediaStore.Downloads.IS_PENDING, 0) }, null, null)
        jobs.remove(id)
        done[id] = job.uri to job.mime
        true
    } catch (_: Exception) {
        false
    }

    /** 中途失敗時刪掉寫到一半的檔案。 */
    @JavascriptInterface
    fun saveAbort(id: Int) {
        val job = jobs.remove(id) ?: return
        runCatching { job.out.close() }
        runCatching { resolver.delete(job.uri, null, null) }
    }

    @JavascriptInterface
    fun share(id: Int) {
        val (uri, mime) = done[id] ?: return
        val send = Intent(Intent.ACTION_SEND).apply {
            type = mime
            putExtra(Intent.EXTRA_STREAM, uri)
            clipData = ClipData.newRawUri(null, uri)
            addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        }
        activity.runOnUiThread { runCatching { activity.startActivity(Intent.createChooser(send, null)) } }
    }

    @JavascriptInterface
    fun copy(text: String) {
        activity.runOnUiThread {
            val board = activity.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
            board.setPrimaryClip(ClipData.newPlainText("GLB 檢視器", text))
        }
    }

    /** 別的 App 傳來、還沒讀過的檔案：[{name, url}] */
    @JavascriptInterface
    fun takeInbox(): String {
        val arr = JSONArray()
        for (f in inbox.take()) arr.put(JSONObject().put("name", f.name).put("url", f.url))
        return arr.toString()
    }

    private fun mimeOf(name: String) = when (name.substringAfterLast('.').lowercase()) {
        "png" -> "image/png"
        "jpg", "jpeg" -> "image/jpeg"
        "webm" -> "video/webm"
        "mp4" -> "video/mp4"
        // 用 model/gltf-binary 的話，舊系統不認得，會在檔名後面多加副檔名
        else -> "application/octet-stream"
    }
}
