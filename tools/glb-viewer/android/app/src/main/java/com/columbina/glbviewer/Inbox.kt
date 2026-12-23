package com.columbina.glbviewer

import android.content.ContentResolver
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.provider.OpenableColumns
import java.io.InputStream

/** 從「開啟方式」或「分享」進來的檔案。網頁用一次性的網址讀取，不必先複製一份。 */
class Inbox(private val resolver: ContentResolver) {
    class Item(val id: Int, val name: String, val uri: Uri) {
        val url = "${MainActivity.ORIGIN}/inbox/$id"
    }

    private val all = HashMap<Int, Item>()
    private val fresh = ArrayList<Item>()
    private var next = 1

    /** 收下 intent 裡的檔案，回傳有沒有收到東西。 */
    fun accept(intent: Intent?): Boolean {
        val uris = when (intent?.action) {
            Intent.ACTION_VIEW -> listOfNotNull(intent.data)
            Intent.ACTION_SEND -> listOfNotNull(stream(intent))
            Intent.ACTION_SEND_MULTIPLE -> streams(intent)
            else -> emptyList()
        }.filter { it.scheme == ContentResolver.SCHEME_CONTENT }
        synchronized(this) {
            for (u in uris) {
                val item = Item(next++, nameOf(u, intent?.type), u)
                all[item.id] = item
                fresh += item
            }
        }
        return uris.isNotEmpty()
    }

    fun take(): List<Item> = synchronized(this) { fresh.toList().also { fresh.clear() } }

    fun open(id: Int): InputStream? {
        val item = synchronized(this) { all[id] } ?: return null
        return runCatching { resolver.openInputStream(item.uri) }.getOrNull()
    }

    private fun nameOf(uri: Uri, type: String?): String {
        val name = runCatching {
            resolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)?.use { if (it.moveToFirst()) it.getString(0) else null }
        }.getOrNull() ?: uri.lastPathSegment?.substringAfterLast('/') ?: "模型"
        // 有些 App 給的名稱沒有副檔名，網頁要靠它判斷格式
        return if (name.contains('.')) name else if (type == "application/zip") "$name.zip" else "$name.glb"
    }

    @Suppress("DEPRECATION")
    private fun stream(i: Intent): Uri? =
        if (Build.VERSION.SDK_INT >= 33) i.getParcelableExtra(Intent.EXTRA_STREAM, Uri::class.java) else i.getParcelableExtra(Intent.EXTRA_STREAM)

    @Suppress("DEPRECATION")
    private fun streams(i: Intent): List<Uri> =
        (if (Build.VERSION.SDK_INT >= 33) i.getParcelableArrayListExtra(Intent.EXTRA_STREAM, Uri::class.java) else i.getParcelableArrayListExtra(Intent.EXTRA_STREAM)) ?: emptyList()
}
