package com.columbina.mmdpet

import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.os.Handler
import android.os.Looper
import android.provider.MediaStore
import android.provider.Settings
import android.util.Base64
import android.webkit.JavascriptInterface
import android.widget.Toast
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/** 提供給網頁的 window.Android 介面（App 與桌寵共用）。 */
class Bridge(private val context: Context, private val activity: MainActivity?) {
    private val main = Handler(Looper.getMainLooper())
    private val prefs = context.getSharedPreferences("pet", Context.MODE_PRIVATE)

    @JavascriptInterface
    fun loadSettings(): String = prefs.getString("settings", "") ?: ""

    @JavascriptInterface
    fun saveSettings(json: String) {
        prefs.edit().putString("settings", json).apply()
        main.post { PetService.instance?.onSettingsChanged(json) }
    }

    @JavascriptInterface
    fun listBuiltinModels(): String {
        val names = context.assets.list("models")?.filter { it.endsWith(".zip", true) } ?: emptyList()
        return JSONArray(names.sorted()).toString()
    }

    /** 可以從桌面開啟的 App（自訂台詞指定 App 用），依名稱排序：[{pkg, label}] */
    @JavascriptInterface
    fun listApps(): String {
        val pm = context.packageManager
        val intent = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
        val seen = HashSet<String>()
        val out = runCatching { pm.queryIntentActivities(intent, 0) }.getOrDefault(emptyList())
            .mapNotNull { ri ->
                val pkg = ri.activityInfo?.packageName ?: return@mapNotNull null
                if (pkg == context.packageName || !seen.add(pkg)) return@mapNotNull null
                pkg to (runCatching { ri.loadLabel(pm).toString() }.getOrNull() ?: pkg)
            }
            .sortedWith(compareBy(java.text.Collator.getInstance()) { it.second })
        val arr = JSONArray()
        for ((pkg, label) in out) arr.put(JSONObject().put("pkg", pkg).put("label", label))
        return arr.toString()
    }

    /** assets/motions 底下所有 .vmd（含子資料夾），回傳相對路徑 */
    @JavascriptInterface
    fun listBuiltinMotions(): String {
        val out = mutableListOf<String>()
        fun walk(dir: String, depth: Int) {
            val names = try { context.assets.list(dir) } catch (_: Exception) { null } ?: return
            for (n in names) {
                val p = "$dir/$n"
                if (n.endsWith(".vmd", true)) out += p.removePrefix("motions/")
                else if (depth < 3 && !n.contains('.')) walk(p, depth + 1)
            }
        }
        walk("motions", 0)
        return JSONArray(out.sorted()).toString()
    }

    @JavascriptInterface
    fun hasOverlayPermission(): Boolean = Settings.canDrawOverlays(context)

    @JavascriptInterface
    fun requestOverlayPermission() {
        main.post {
            val intent = Intent(
                Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                Uri.parse("package:" + context.packageName),
            ).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            context.startActivity(intent)
            toast("請允許「顯示在其他應用程式上層」")
        }
    }

    @JavascriptInterface
    fun startPet(): Boolean {
        if (!Settings.canDrawOverlays(context)) return false
        main.post {
            activity?.ensureNotificationPermission()
            val intent = Intent(context, PetService::class.java)
            context.startForegroundService(intent)
            if (MainActivity.foreground) toast("桌寵已啟動，回到桌面就會出現")
        }
        return true
    }

    @JavascriptInterface
    fun stopPet() {
        main.post { context.stopService(Intent(context, PetService::class.java)) }
    }

    @JavascriptInterface
    fun isPetRunning(): Boolean = PetService.instance != null

    /** App 畫面的最高幀率（要求螢幕更新率） */
    @JavascriptInterface
    fun setRefreshRate(fps: Int) {
        main.post { activity?.setRefreshRate(fps) }
    }

    /** 桌寵散步：水平移動 dx（dp） */
    @JavascriptInterface
    fun petWalk(dxDp: Float) {
        main.post { PetService.instance?.walkBy(dxDp) }
    }

    /** 桌寵散步 sec 秒（dir：1 右、-1 左、0 隨機），碰到螢幕邊緣會轉身 */
    @JavascriptInterface
    fun petWalkFor(sec: Float, dir: Int) {
        main.post { PetService.instance?.walkFor(sec, dir) }
    }

    /** 動作重置後：開啟重力時若停在半空中（例如跳到一半被長按），讓桌寵落回地面 */
    @JavascriptInterface
    fun petSettle() {
        main.post { PetService.instance?.settle() }
    }

    /** 開啟系統的輔助功能設定，讓使用者啟用「鍵盤偵測」 */
    @JavascriptInterface
    fun openImeHelper() {
        main.post {
            runCatching {
                context.startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            }
        }
    }

    /** 鍵盤偵測（輔助功能）是否已啟用 */
    @JavascriptInterface
    fun imeHelperOn(): Boolean {
        val list = Settings.Secure.getString(context.contentResolver, Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES) ?: return false
        return list.split(':').any { it.startsWith(context.packageName + "/") && it.endsWith("ImeWatchService") }
    }

    /** 桌寵的重力倍率（1 = 地球重力），由網頁依目前模型決定 */
    @JavascriptInterface
    fun setPetGravity(k: Float) {
        PetService.instance?.gravityScale = k.coerceIn(0.05f, 3f)
    }

    /**
     * 桌寵跳躍：視窗往上跳 heightDp，時間軸（秒）由網頁依動作風格傳來（與 actions.js / normal-motion.js 的跳躍曲線相同）；
     * 回傳 false 表示目前不能跳（拖曳中、移動中…），由模型自己跳
     */
    @JavascriptInterface
    fun petHop(heightDp: Float, up: Float, top: Float, fall: Float, land: Float): Boolean {
        val svc = PetService.instance ?: return false
        if (!svc.canHop()) return false
        main.post { PetService.instance?.hop(heightDp, up, top, fall, land) }
        return true
    }

    /** 桌寵散步的速度（哥倫比婭慢步的倍數；普通角色走得比較快） */
    @JavascriptInterface
    fun setPetWalkSpeed(k: Float) {
        PetService.instance?.walkSpeedK = k.coerceIn(0.2f, 5f)
    }

    @JavascriptInterface
    fun openApp() {
        main.post {
            context.startActivity(
                Intent(context, MainActivity::class.java)
                    .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_REORDER_TO_FRONT),
            )
        }
    }

    @JavascriptInterface
    fun toast(msg: String) {
        main.post { Toast.makeText(context, msg, Toast.LENGTH_LONG).show() }
    }

    /** 把 PNG 存到相簿（Pictures/MMDPet），回傳位置說明。 */
    @JavascriptInterface
    fun savePng(base64: String, name: String): String {
        val bytes = Base64.decode(base64, Base64.DEFAULT)
        val safe = name.replace(Regex("[^\\w.-]"), "_") + ".png"
        return try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                val values = ContentValues().apply {
                    put(MediaStore.Images.Media.DISPLAY_NAME, safe)
                    put(MediaStore.Images.Media.MIME_TYPE, "image/png")
                    put(MediaStore.Images.Media.RELATIVE_PATH, Environment.DIRECTORY_PICTURES + "/MMDPet")
                }
                val uri = context.contentResolver.insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, values)
                    ?: throw IllegalStateException("無法建立檔案")
                context.contentResolver.openOutputStream(uri)!!.use { it.write(bytes) }
                "相簿 / Pictures/MMDPet/$safe"
            } else {
                val dir = File(context.getExternalFilesDir(Environment.DIRECTORY_PICTURES), "MMDPet").apply { mkdirs() }
                val f = File(dir, safe)
                f.writeBytes(bytes)
                f.absolutePath
            }
        } catch (e: Exception) {
            "儲存失敗：" + e.message
        }
    }
}
