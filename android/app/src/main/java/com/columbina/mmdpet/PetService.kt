package com.columbina.mmdpet

import android.annotation.SuppressLint
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.ServiceInfo
import android.content.res.Configuration
import android.graphics.PixelFormat
import android.os.BatteryManager
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.view.Choreographer
import android.view.Gravity
import android.view.HapticFeedbackConstants
import android.view.MotionEvent
import android.view.VelocityTracker
import android.view.ViewConfiguration
import android.view.WindowInsets
import android.view.WindowManager
import android.webkit.WebChromeClient
import android.webkit.WebView
import android.widget.FrameLayout
import org.json.JSONObject
import kotlin.math.abs
import kotlin.math.exp
import kotlin.math.hypot
import kotlin.math.roundToInt
import kotlin.math.sign

/**
 * 桌寵：前景服務 + 懸浮窗中的透明 WebView。
 * 觸控、視窗移動（拖曳、拋擲、重力、散步）由原生層處理，再把狀態傳給網頁播放對應動作。
 */
class PetService : Service() {
    companion object {
        var instance: PetService? = null
            private set
        private const val CHANNEL = "pet"
        private const val NOTIFY_ID = 7
        const val ACTION_STOP = "com.columbina.mmdpet.STOP"
        private const val BASE_W_DP = 170
        private const val BASE_H_DP = 290
        /** 地面往上抬的距離預設值（dp）；使用者可在「桌寵」頁調整 */
        private const val FLOOR_LIFT_DP = 28f
        // 跳躍曲線的時間點（秒），與 web/src/actions.js 的 JUMP 相同
        private const val TWEEN_DUR = 0.9f
    }

    private val main = Handler(Looper.getMainLooper())
    private lateinit var wm: WindowManager
    private lateinit var root: TouchLayout
    private lateinit var web: WebView
    private lateinit var params: WindowManager.LayoutParams
    private val prefs by lazy { getSharedPreferences("pet", Context.MODE_PRIVATE) }
    private var scale = 1f
    private var gravity = false
    /** 重力倍率（1 = 地球重力）；由網頁依模型決定（哥倫比婭預設 0.6）或使用者設定 */
    @Volatile var gravityScale = 1f
    private var bounce = 0.55f
    private var wallBounce = true
    private var floorBounce = false
    private var throwable = true
    private var imeMode = "above"
    /** 沒有鍵盤時，視窗底部離螢幕底部（扣掉導覽列）的距離（dp） */
    private var floorLift = FLOOR_LIFT_DP
    /** 鍵盤彈出時，視窗底部離鍵盤上緣的距離（dp；負值 = 稍微壓到鍵盤上，腳底剛好貼著鍵盤） */
    private var imeLift = 0f
    /** 高度設定改過了：回到桌面時移到新的高度 */
    private var placePending = false
    /**
     * 桌寵的邏輯位置（px，視窗左上角）：甩出去、拖曳時可以部分超出螢幕。
     * 視窗本身一律留在螢幕內（很多系統不允許懸浮窗移出螢幕，視窗會卡在邊緣，
     * 模型離螢幕邊緣還有一段距離就停住，像撞到空氣牆），超出的距離（offX / offY）交給網頁把模型往外移著畫。
     */
    private var posX = 0
    private var posY = 0
    private var offX = 0
    private var offY = 0
    /** 鍵盤上緣（螢幕座標 px），沒有鍵盤時為 -1 */
    private var imeTop = -1
    /** 因鍵盤上浮前的位置；使用者拖曳後就不再回去 */
    private var imeRestoreY: Int? = null
    private var imeProbe: android.view.View? = null
    private var helperSeen = false
    private var petFps = 30
    private var appForeground = false

    private val screenReceiver = object : BroadcastReceiver() {
        override fun onReceive(c: Context, i: Intent) {
            when (i.action) {
                Intent.ACTION_SCREEN_OFF -> { send("""{"type":"pause"}"""); web.onPause(); stopMotion() }
                Intent.ACTION_USER_PRESENT, Intent.ACTION_SCREEN_ON ->
                    if (!appForeground) { web.onResume(); send("""{"type":"resume"}""") }
            }
        }
    }

    // 電量：只在跨過門檻、插拔電源、充滿時通知網頁
    private var lastLevel = -1
    private var lastCharging: Boolean? = null
    private val batteryReceiver = object : BroadcastReceiver() {
        override fun onReceive(c: Context, i: Intent) {
            when (i.action) {
                Intent.ACTION_POWER_CONNECTED -> battery("connected", lastLevel)
                Intent.ACTION_POWER_DISCONNECTED -> battery("disconnected", lastLevel)
                Intent.ACTION_BATTERY_CHANGED -> {
                    val level = i.getIntExtra(BatteryManager.EXTRA_LEVEL, -1) * 100 /
                        i.getIntExtra(BatteryManager.EXTRA_SCALE, 100).coerceAtLeast(1)
                    val status = i.getIntExtra(BatteryManager.EXTRA_STATUS, -1)
                    val charging = status == BatteryManager.BATTERY_STATUS_CHARGING || status == BatteryManager.BATTERY_STATUS_FULL
                    if (lastLevel >= 0 && level != lastLevel) {
                        if (!charging && level < lastLevel && level in listOf(20, 15, 10, 5)) battery("low", level)
                        if (charging && level == 100) battery("full", level)
                    }
                    lastLevel = level
                    lastCharging = charging
                }
            }
        }
    }

    private fun battery(event: String, level: Int) = send("""{"type":"battery","event":"$event","level":$level}""")

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        instance = this
        startAsForeground()
        wm = getSystemService(WINDOW_SERVICE) as WindowManager
        readSettings(prefs.getString("settings", "") ?: "")
        createWindow()
        val screen = IntentFilter().apply {
            addAction(Intent.ACTION_SCREEN_OFF)
            addAction(Intent.ACTION_SCREEN_ON)
            addAction(Intent.ACTION_USER_PRESENT)
        }
        val power = IntentFilter().apply {
            addAction(Intent.ACTION_BATTERY_CHANGED)
            addAction(Intent.ACTION_POWER_CONNECTED)
            addAction(Intent.ACTION_POWER_DISCONNECTED)
        }
        // 系統廣播在 NOT_EXPORTED 下仍會送達
        if (Build.VERSION.SDK_INT >= 33) {
            registerReceiver(screenReceiver, screen, RECEIVER_NOT_EXPORTED)
            registerReceiver(batteryReceiver, power, RECEIVER_NOT_EXPORTED)
        } else {
            registerReceiver(screenReceiver, screen)
            registerReceiver(batteryReceiver, power)
        }
        if (gravity) main.postDelayed({ if (!appForeground) startFly(0f, 0f) }, 1500)
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP) stopSelf()
        return START_NOT_STICKY
    }

    override fun onDestroy() {
        instance = null
        stopMotion()
        runCatching { unregisterReceiver(screenReceiver) }
        runCatching { unregisterReceiver(batteryReceiver) }
        runCatching { wm.removeView(root) }
        imeProbe?.let { runCatching { wm.removeView(it) } }
        runCatching { web.destroy() }
        super.onDestroy()
    }

    override fun onConfigurationChanged(newConfig: Configuration) {
        super.onConfigurationChanged(newConfig)
        // 旋轉螢幕：重新限制位置，開啟重力時落回底部
        main.postDelayed({
            if (instance == null) return@postDelayed
            val (nx, ny) = clamped(posX, posY)
            posX = nx
            posY = ny
            applyPos()
            if (gravity) startFly(0f, 0f)
        }, 300)
    }

    private fun startAsForeground() {
        val nm = getSystemService(NotificationManager::class.java)
        nm.createNotificationChannel(
            NotificationChannel(CHANNEL, getString(R.string.pet_channel), NotificationManager.IMPORTANCE_MIN),
        )
        val open = PendingIntent.getActivity(
            this, 0, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE,
        )
        val stop = PendingIntent.getService(
            this, 1, Intent(this, PetService::class.java).setAction(ACTION_STOP), PendingIntent.FLAG_IMMUTABLE,
        )
        val n = Notification.Builder(this, CHANNEL)
            .setSmallIcon(R.drawable.ic_stat_pet)
            .setContentTitle(getString(R.string.pet_running))
            .setContentText(getString(R.string.pet_running_hint))
            .setContentIntent(open)
            .addAction(Notification.Action.Builder(null, getString(R.string.pet_stop), stop).build())
            .setOngoing(true)
            .build()
        if (Build.VERSION.SDK_INT >= 34) {
            startForeground(NOTIFY_ID, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE)
        } else {
            startForeground(NOTIFY_ID, n)
        }
    }

    private fun dp(v: Float) = v * resources.displayMetrics.density

    @SuppressLint("ClickableViewAccessibility")
    private fun createWindow() {
        web = WebSetup.create(this, Bridge(applicationContext, null), transparent = true)
        web.webChromeClient = WebChromeClient()
        root = TouchLayout(this)
        root.addView(web, FrameLayout.LayoutParams(FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT))

        val (sw, sh) = screenSize()
        val w = dp(BASE_W_DP * scale).roundToInt()
        val h = dp(BASE_H_DP * scale).roundToInt()
        params = WindowManager.LayoutParams(
            w, h,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS or
                WindowManager.LayoutParams.FLAG_HARDWARE_ACCELERATED,
            PixelFormat.TRANSLUCENT,
        ).apply {
            gravity = Gravity.TOP or Gravity.START
            x = prefs.getInt("x", sw - w - dp(8f).roundToInt())
            y = prefs.getInt("y", sh - h - dp(120f).roundToInt())
        }
        // 啟動時整個視窗放在螢幕內（不必平移模型）
        posX = params.x.coerceIn(0, maxOf(0, sw - w))
        posY = params.y.coerceIn(0, maxOf(0, sh - h))
        applyPos(layout = false)
        @Suppress("DEPRECATION")
        Refresh.apply(params, wm.defaultDisplay, petFps)
        appForeground = MainActivity.foreground
        if (appForeground) { root.visibility = android.view.View.GONE; web.onPause() }
        wm.addView(root, params)
        web.loadUrl(WebSetup.PET_URL)
        createImeProbe()
    }

    // ------------------------------------------------------------ 鍵盤彈出時上浮

    /**
     * 偵測鍵盤：一個 1px 寬、與螢幕同高、不可觸控的透明懸浮窗，
     * 鍵盤出現時系統會調整它的可見範圍 / 送出輸入法 insets（部分手機不支援，
     * 這時可改用選用的輔助功能 ImeWatchService，更準確）。
     */
    @SuppressLint("ClickableViewAccessibility")
    private fun createImeProbe() {
        val v = android.view.View(this)
        val lp = WindowManager.LayoutParams(
            1, WindowManager.LayoutParams.MATCH_PARENT,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE,
            PixelFormat.TRANSPARENT,
        ).apply {
            gravity = Gravity.TOP or Gravity.START
            @Suppress("DEPRECATION")
            softInputMode = WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE
        }
        val rect = android.graphics.Rect()
        fun probe(imeBottom: Int?) {
            if (helperSeen) return // 輔助功能偵測比較準，有它就以它為準
            val (_, sh) = screenSize()
            var kb = imeBottom
            if (kb == null) {
                v.getWindowVisibleDisplayFrame(rect)
                kb = sh - rect.bottom
            }
            val top = if (kb > sh * 0.15f) sh - kb else -1
            onImeChanged(top, fromHelper = false)
        }
        if (Build.VERSION.SDK_INT >= 30) {
            v.setOnApplyWindowInsetsListener { _, insets ->
                val ime = insets.getInsets(WindowInsets.Type.ime()).bottom
                probe(if (insets.isVisible(WindowInsets.Type.ime())) ime else 0)
                insets
            }
        }
        v.viewTreeObserver.addOnGlobalLayoutListener { if (Build.VERSION.SDK_INT < 30) probe(null) }
        runCatching { wm.addView(v, lp); imeProbe = v }
    }

    private val imeApply = Runnable { applyIme() }
    private var pendingIme = -1

    /** 鍵盤出現（top = 鍵盤上緣）或收起（-1）；稍微延遲合併連續的變化 */
    fun onImeChanged(top: Int, fromHelper: Boolean) {
        if (fromHelper) helperSeen = ImeWatchService.running
        pendingIme = top
        main.removeCallbacks(imeApply)
        main.postDelayed(imeApply, 120)
    }

    private fun applyIme() {
        val top = pendingIme
        if (abs(top - imeTop) < dp(6f) && (top < 0) == (imeTop < 0)) return
        imeTop = top
        if (imeMode == "off" || touching || appForeground || instance == null) return
        if (top >= 0) {
            val target = if (imeMode == "top") statusBarHeight().toFloat() else imeFloorY(top)
            val overlap = posY > target + 2
            if (imeMode == "top" || overlap) {
                if (imeRestoreY == null) imeRestoreY = posY
                if (mode != Mode.NONE) stopMotion()
                tweenTo(target)
            }
        } else {
            val back = imeRestoreY ?: return
            imeRestoreY = null
            if (mode != Mode.NONE) stopMotion()
            if (gravity) startFly(0f, 0f) else tweenTo(back.toFloat())
        }
    }

    private fun statusBarHeight(): Int {
        if (Build.VERSION.SDK_INT >= 30) {
            return wm.currentWindowMetrics.windowInsets.getInsets(WindowInsets.Type.statusBars()).top
        }
        val id = resources.getIdentifier("status_bar_height", "dimen", "android")
        return if (id > 0) resources.getDimensionPixelSize(id) else dp(24f).roundToInt()
    }

    /** 輕輕飄到 y（px） */
    private fun tweenTo(y: Float) {
        if (abs(y - posY) < 2) return
        startMotion(Mode.TWEEN)
        tweenFrom = fy
        tweenTo = y
        tweenT = 0f
        send("""{"type":"float"}""")
    }

    /** 整個螢幕大小（px），懸浮窗座標以螢幕左上角為原點 */
    private fun screenSize(): Pair<Int, Int> {
        if (Build.VERSION.SDK_INT >= 30) {
            val b = wm.currentWindowMetrics.bounds
            return b.width() to b.height()
        }
        val dm = android.util.DisplayMetrics()
        @Suppress("DEPRECATION")
        wm.defaultDisplay.getRealMetrics(dm)
        return dm.widthPixels to dm.heightPixels
    }

    /** 地面：螢幕底部扣掉導覽列，再往上留一點空間（不會貼在螢幕最底、被 Dock / 手勢列擋住） */
    private fun floorY(): Float {
        val (_, sh) = screenSize()
        val nav = if (Build.VERSION.SDK_INT >= 30) {
            wm.currentWindowMetrics.windowInsets.getInsets(WindowInsets.Type.navigationBars()).bottom
        } else {
            val id = resources.getIdentifier("navigation_bar_height", "dimen", "android")
            if (id > 0) resources.getDimensionPixelSize(id) else 0
        }
        val floor = sh - nav - params.height - dp(floorLift)
        // 鍵盤彈出時，鍵盤上緣（再往上 imeLift）就是地面
        return if (imeTop >= 0 && imeMode != "off") minOf(floor, imeFloorY(imeTop)) else floor
    }

    /** 浮在鍵盤上方時的位置：視窗底部在鍵盤上緣往上 imeLift dp */
    private fun imeFloorY(top: Int): Float =
        (top - params.height - dp(imeLift)).coerceAtLeast(statusBarHeight().toFloat())

    /** 高度設定改變後移到新的高度：開啟重力或原本就站在地面上時飄到新的地面 */
    private fun placeAtFloor(oldFloor: Float) {
        if (touching || appForeground || instance == null) return
        val target = floorY()
        if (gravity || abs(posY - oldFloor) < dp(12f) || placePending) {
            placePending = false
            if (mode != Mode.NONE) stopMotion()
            imeRestoreY = null
            tweenTo(target)
        }
    }

    /** 拖曳時的範圍：至少保留一半在螢幕內 */
    private fun clamped(x: Int, y: Int): Pair<Int, Int> {
        val (sw, sh) = screenSize()
        return x.coerceIn(-params.width / 2, sw - params.width / 2) to y.coerceIn(-params.height / 3, sh - params.height / 2)
    }

    /** 依邏輯位置擺放視窗：視窗夾在螢幕內，超出的距離通知網頁平移模型 */
    private fun applyPos(layout: Boolean = true) {
        val (sw, sh) = screenSize()
        val wx = posX.coerceIn(0, maxOf(0, sw - params.width))
        val wy = posY.coerceIn(0, maxOf(0, sh - params.height))
        val changed = wx != params.x || wy != params.y
        params.x = wx
        params.y = wy
        if (changed && layout) runCatching { wm.updateViewLayout(root, params) }
        val ox = posX - wx
        val oy = posY - wy
        if (ox != offX || oy != offY) {
            offX = ox
            offY = oy
            val d = resources.displayMetrics.density
            send("""{"type":"offset","x":${ox / d},"y":${oy / d}}""")
        }
    }

    /** 移到邏輯位置 (x, y)，並把移動量告訴網頁（頭髮、衣服的慣性） */
    private fun moveTo(x: Int, y: Int) {
        if (x == posX && y == posY) return
        val dx = x - posX
        val dy = y - posY
        posX = x
        posY = y
        applyPos()
        val d = resources.displayMetrics.density
        send("""{"type":"drag","dx":${dx / d},"dy":${dy / d}}""")
    }

    /** 切換到其他 App（由輔助功能服務通知）：交給網頁決定要不要說話、做動作 */
    fun onForegroundApp(pkg: String, label: String, category: Int, home: Boolean) {
        if (appForeground || instance == null) return
        val o = JSONObject().put("type", "appOpen").put("pkg", pkg).put("label", label).put("cat", category).put("home", home)
        send(o.toString())
    }

    private fun send(json: String) {
        if (instance == null) return
        web.evaluateJavascript("window.hostMessage && window.hostMessage($json)", null)
    }

    private fun readSettings(json: String) {
        val o = runCatching { JSONObject(json) }.getOrNull() ?: JSONObject()
        scale = o.optDouble("petScale", 1.0).toFloat().coerceIn(0.3f, 3f)
        gravity = o.optBoolean("petGravity", false)
        bounce = o.optDouble("bounce", 0.55).toFloat().coerceIn(0f, 0.95f)
        wallBounce = o.optBoolean("wallBounce", true)
        floorBounce = o.optBoolean("floorBounce", false)
        throwable = o.optBoolean("petThrow", true)
        imeMode = o.optString("imeFloat", "above").ifEmpty { "above" }
        floorLift = o.optDouble("floorLift", FLOOR_LIFT_DP.toDouble()).toFloat().coerceIn(0f, 600f)
        imeLift = o.optDouble("imeLift", 0.0).toFloat().coerceIn(-60f, 400f)
        petFps = o.optInt("petFps", 60)
        turnTime = o.optDouble("turnTime", 0.8).toFloat().coerceIn(0.1f, 3f)
    }

    /** App 在前景時隱藏並暫停桌寵，回到桌面再顯示 */
    fun setAppForeground(fg: Boolean) {
        if (fg == appForeground) return
        appForeground = fg
        if (fg) {
            stopMotion()
            send("""{"type":"pause"}""")
            web.onPause()
            root.visibility = android.view.View.GONE
        } else {
            root.visibility = android.view.View.VISIBLE
            web.onResume()
            send("""{"type":"resume"}""")
            if (placePending) main.postDelayed({ placeAtFloor(Float.NaN) }, 250)
        }
    }

    /** App 端修改了設定：調整視窗大小、重力，並通知網頁重新讀取 */
    fun onSettingsChanged(json: String) {
        val oldScale = scale
        val oldGravity = gravity
        val oldFps = petFps
        val oldFloorLift = floorLift
        val oldImeLift = imeLift
        val oldFloor = floorY()
        readSettings(json)
        if (petFps != oldFps) {
            @Suppress("DEPRECATION")
            Refresh.apply(params, wm.defaultDisplay, petFps)
            wm.updateViewLayout(root, params)
        }
        if (abs(scale - oldScale) > 0.01f) {
            val cx = posX + params.width / 2
            val bottom = posY + params.height
            params.width = dp(BASE_W_DP * scale).roundToInt()
            params.height = dp(BASE_H_DP * scale).roundToInt()
            val (nx, ny) = clamped(cx - params.width / 2, bottom - params.height)
            posX = nx
            posY = ny
            applyPos(layout = false)
            wm.updateViewLayout(root, params)
        }
        if (gravity && !oldGravity && !appForeground) startFly(0f, 0f)
        if (abs(floorLift - oldFloorLift) > 0.5f) {
            // 調整「離螢幕底部的高度」：在 App 裡調整時桌寵是隱藏的，回到桌面再移過去
            if (appForeground) placePending = true else placeAtFloor(oldFloor)
        } else if (abs(imeLift - oldImeLift) > 0.5f && imeTop >= 0 && imeMode == "above" && !appForeground) {
            tweenTo(imeFloorY(imeTop))
        }
        send("""{"type":"settings"}""")
    }

    // ------------------------------------------------------------ 視窗運動：拋擲 / 重力 / 散步

    private enum class Mode { NONE, FLY, WALK, HOP, TWEEN }

    private var mode = Mode.NONE
    private var fx = 0f
    private var fy = 0f
    private var vx = 0f
    private var vy = 0f
    private var walkTarget = 0f
    /** 依時間散步（秒）：剩下的時間；走到螢幕邊緣會轉身繼續走。< 0 = 依距離散步（walkBy） */
    private var walkLeft = -1f
    /** 散步速度倍數（網頁依動作風格設定：哥倫比婭 1，普通角色較快） */
    var walkSpeedK = 1f
    // 跳躍的時間軸（秒）：與網頁的跳躍動作一致，依動作風格不同
    private var hopUp = 0.1f
    private var hopTop = 0.7f
    private var hopFall = 0.9f
    private var hopLand = 1.65f
    private var walkDir = 1
    /** 散步時間到：減速停下 */
    private var walkStopping = false
    /** 散步轉身所需秒數（設定「轉身時間」）：起步加速、停下減速都用這麼久 */
    private var turnTime = 0.8f
    private var hopT = 0f
    private var tweenFrom = 0f
    private var tweenTo = 0f
    private var tweenT = 0f
    private var hopBaseY = 0f
    private var hopHeight = 0f
    private var lastFrame = 0L
    private var touching = false
    private val frameCallback = Choreographer.FrameCallback { now -> step(now) }

    private fun startMotion(m: Mode) {
        mode = m
        fx = posX.toFloat()
        fy = posY.toFloat()
        lastFrame = 0L
        Choreographer.getInstance().removeFrameCallback(frameCallback)
        Choreographer.getInstance().postFrameCallback(frameCallback)
    }

    private fun stopMotion() {
        if (mode == Mode.WALK) send("""{"type":"walkEnd"}""")
        mode = Mode.NONE
        Choreographer.getInstance().removeFrameCallback(frameCallback)
    }

    /** 放開後依速度（px/s）飛出去；開啟重力時會落到螢幕底部 */
    fun startFly(velX: Float, velY: Float) {
        if (touching) return
        stopMotion()
        vx = if (throwable) velX else 0f
        vy = if (throwable) velY else 0f
        if (!gravity && hypot(vx, vy) < dp(50f)) return
        if (gravity && abs(posY - floorY()) < 2 && hypot(vx, vy) < dp(50f)) return
        startMotion(Mode.FLY)
        send("""{"type":"fly"}""")
    }

    /** 散步：水平移動 dx（dp） */
    fun walkBy(dxDp: Float) {
        if (touching || appForeground || mode != Mode.NONE || dxDp == 0f) return
        val (sw, _) = screenSize()
        walkTarget = (posX + dp(dxDp)).coerceIn(0f, (sw - params.width).toFloat())
        if (abs(walkTarget - posX) < dp(10f)) return
        walkDir = sign(walkTarget - posX).toInt()
        walkLeft = -1f
        startMotion(Mode.WALK)
        vx = 0f
        walkStopping = false
        send("""{"type":"walk","dir":$walkDir}""")
    }

    /** 散步 sec 秒（dir：1 往右、-1 往左、0 隨機）；碰到螢幕邊緣就轉身往回走 */
    fun walkFor(sec: Float, dir: Int) {
        if (touching || appForeground || mode != Mode.NONE || sec <= 0f) return
        val (sw, _) = screenSize()
        val hi = (sw - params.width).toFloat()
        var d = if (dir != 0) sign(dir.toFloat()).toInt() else if (Math.random() < 0.5) -1 else 1
        // 已經在邊緣、又面向牆壁時先轉身
        if (d > 0 && posX >= hi - dp(10f)) d = -1 else if (d < 0 && posX <= dp(10f)) d = 1
        walkDir = d
        walkLeft = sec.coerceAtMost(600f)
        startMotion(Mode.WALK)
        vx = 0f
        walkStopping = false
        send("""{"type":"walk","dir":$walkDir}""")
    }

    /** 重置動作：停下視窗目前的移動；開啟重力且不在地面上時落回地面 */
    fun settle() {
        if (touching) return
        if (mode != Mode.NONE) stopMotion()
        if (gravity && posY < floorY() - 2) startFly(0f, 0f)
    }

    /** 跳躍動作時能不能由視窗本身往上跳（JS 執行緒呼叫） */
    fun canHop(): Boolean = !touching && !appForeground && mode == Mode.NONE

    /** 視窗往上跳 heightDp，曲線與網頁的跳躍曲線相同（up / top / fall / land 為時間點，秒） */
    fun hop(heightDp: Float, up: Float, top: Float, fall: Float, land: Float) {
        if (!canHop() || heightDp <= 0f) return
        if (up >= 0f && top > up && fall >= top && land > fall) { hopUp = up; hopTop = top; hopFall = fall; hopLand = land }
        hopT = 0f
        hopHeight = dp(heightDp)
        startMotion(Mode.HOP)
        hopBaseY = fy
    }

    private fun walkRamp() = turnTime.coerceIn(0.25f, 2.5f)

    private fun smooth(x: Float): Float {
        val t = x.coerceIn(0f, 1f)
        return t * t * (3 - 2 * t)
    }

    private fun hopCurve(t: Float): Float = when {
        t < hopUp -> 0f
        t < hopTop -> smooth((t - hopUp) / (hopTop - hopUp))
        t < hopFall -> 1f
        t < hopLand -> 1f - smooth((t - hopFall) / (hopLand - hopFall))
        else -> 0f
    }

    private fun step(now: Long) {
        if (mode == Mode.NONE) return
        val dt = if (lastFrame == 0L) 1f / 60 else ((now - lastFrame) / 1e9f).coerceIn(0f, 0.05f)
        lastFrame = now
        val (sw, sh) = screenSize()
        val w = params.width.toFloat()
        val h = params.height.toFloat()
        var finished: String? = null
        when (mode) {
            Mode.FLY -> {
                if (gravity) {
                    // 地球重力換算成螢幕座標：假設角色身高約 1.6 公尺（視窗高度約為身高的 1.1 倍）
                    val g = 9.81f * (h / 1.1f) / 1.6f * gravityScale
                    vy += g * dt
                    vx *= exp(-dt * 0.8f)
                } else {
                    val f = exp(-dt * 3f)
                    vx *= f; vy *= f
                }
                fx += vx * dt
                fy += vy * dt
                // 牆壁 / 天花板：依反彈程度彈回（關閉牆壁反彈時貼牆停下）
                val wb = if (wallBounce) bounce else 0f
                val minX = -w * 0.25f
                val maxX = sw - w * 0.75f
                if (fx < minX) { fx = minX; vx = -vx * wb }
                if (fx > maxX) { fx = maxX; vx = -vx * wb }
                if (fy < -h * 0.25f) { fy = -h * 0.25f; vy = -vy * wb }
                if (gravity) {
                    val floor = floorY()
                    if (fy >= floor) {
                        fy = floor
                        // 撞到地面夠快就彈起來（落地反彈預設關閉；反彈程度 0 = 不彈）
                        if (floorBounce && bounce > 0f && vy * bounce > dp(120f)) { vy = -vy * bounce; vx *= 0.75f } else finished = "land"
                    }
                } else {
                    val maxY = sh - h * 0.5f
                    if (fy > maxY) { fy = maxY; vy = -vy * wb }
                    if (hypot(vx, vy) < dp(40f)) finished = "flyEnd"
                }
            }
            Mode.WALK -> {
                // 哥倫比婭：約 1.22 秒一步、每步約 0.28 身高（與 actions.js 的走路關鍵格一致），隨桌寵大小縮放；
                // 普通角色的步伐較快（walkSpeedK，見 normal-motion.js）。
                // 起步慢慢加速、到螢幕邊緣（或目的地、時間到）前慢慢減速，停下來轉身後再加速：
                // 不會一邊轉身一邊全速衝出去，頭髮和衣服也不會被突然的速度變化甩動
                val full = dp(58f * scale * walkSpeedK)
                val acc = full / walkRamp()
                val stopAt = if (walkLeft >= 0f) {
                    val hi = (screenSize().first - params.width).toFloat()
                    if (walkDir > 0) maxOf(0f, hi) else minOf(0f, hi)
                } else walkTarget
                val dist = if (walkDir > 0) stopAt - fx else fx - stopAt
                val brake = walkStopping || dist <= vx * vx / (2 * acc) + 0.5f
                val want = if (brake) 0f else walkDir * full
                vx = if (vx < want) minOf(want, vx + acc * dt) else maxOf(want, vx - acc * dt)
                fx += vx * dt
                if ((walkDir > 0 && fx > stopAt) || (walkDir < 0 && fx < stopAt)) { fx = stopAt; vx = 0f }
                if (walkLeft >= 0f) {
                    walkLeft -= dt
                    if (walkLeft <= 0f) walkStopping = true
                }
                if (brake && abs(vx) < 1f) {
                    vx = 0f
                    if (walkStopping || walkLeft < 0f) finished = "walkEnd"
                    else {
                        // 走到螢幕邊緣：停下來轉身往回走
                        walkDir = -walkDir
                        send("""{"type":"walkTurn","dir":$walkDir}""")
                    }
                }
                if (gravity) fy = floorY()
            }
            Mode.TWEEN -> {
                tweenT += dt / TWEEN_DUR
                fy = tweenFrom + (tweenTo - tweenFrom) * smooth(tweenT)
                if (tweenT >= 1f) { fy = tweenTo; finished = "floatEnd" }
            }
            Mode.HOP -> {
                hopT += dt
                fy = hopBaseY - hopHeight * hopCurve(hopT)
                if (hopT >= hopLand) {
                    fy = hopBaseY
                    finished = "hopEnd"
                }
            }
            Mode.NONE -> {}
        }
        moveTo(fx.roundToInt(), fy.roundToInt())
        if (finished != null) {
            mode = Mode.NONE
            prefs.edit().putInt("x", posX).putInt("y", posY).apply()
            send("""{"type":"$finished"}""")
        } else {
            Choreographer.getInstance().postFrameCallback(frameCallback)
        }
    }

    // ------------------------------------------------------------ 觸控

    private inner class TouchLayout(ctx: Context) : FrameLayout(ctx) {
        private val slop = ViewConfiguration.get(ctx).scaledTouchSlop
        private var downX = 0f
        private var downY = 0f
        private var startX = 0
        private var startY = 0
        private var dragging = false
        private var longPressed = false
        private var tracker: VelocityTracker? = null
        private val longPress = Runnable {
            longPressed = true
            performHapticFeedback(HapticFeedbackConstants.LONG_PRESS)
            send("""{"type":"longpress"}""")
        }

        override fun onInterceptTouchEvent(ev: MotionEvent) = true

        @SuppressLint("ClickableViewAccessibility")
        override fun onTouchEvent(ev: MotionEvent): Boolean {
            val density = resources.displayMetrics.density
            when (ev.actionMasked) {
                MotionEvent.ACTION_DOWN -> {
                    touching = true
                    stopMotion() // 飛行中可以接住
                    downX = ev.rawX; downY = ev.rawY
                    startX = posX; startY = posY
                    dragging = false; longPressed = false
                    tracker?.recycle()
                    tracker = VelocityTracker.obtain().apply { addMovement(ev) }
                    main.postDelayed(longPress, ViewConfiguration.getLongPressTimeout().toLong() + 100)
                }
                MotionEvent.ACTION_MOVE -> {
                    tracker?.addMovement(ev)
                    val dx = ev.rawX - downX
                    val dy = ev.rawY - downY
                    if (!dragging && !longPressed && hypot(dx, dy) > slop) {
                        dragging = true
                        imeRestoreY = null // 使用者自己放到新位置，鍵盤收起後不再回去
                        main.removeCallbacks(longPress)
                        send("""{"type":"dragStart"}""")
                    }
                    if (dragging) {
                        val (nx, ny) = clamped(startX + dx.roundToInt(), startY + dy.roundToInt())
                        moveTo(nx, ny)
                    }
                }
                MotionEvent.ACTION_UP -> {
                    main.removeCallbacks(longPress)
                    touching = false
                    tracker?.addMovement(ev)
                    if (dragging) {
                        send("""{"type":"dragEnd"}""")
                        prefs.edit().putInt("x", posX).putInt("y", posY).apply()
                        val t = tracker
                        t?.computeCurrentVelocity(1000, dp(6000f))
                        val velX = t?.xVelocity ?: 0f
                        val velY = t?.yVelocity ?: 0f
                        // 用力甩才會飛出去；開啟重力時放開就會往下掉
                        if (gravity || hypot(velX, velY) > dp(900f)) startFly(velX, velY)
                    } else if (!longPressed) {
                        send("""{"type":"tap","x":${ev.x / density},"y":${ev.y / density}}""")
                    }
                    dragging = false
                    tracker?.recycle(); tracker = null
                }
                MotionEvent.ACTION_CANCEL -> {
                    main.removeCallbacks(longPress)
                    touching = false
                    if (dragging) send("""{"type":"dragEnd"}""")
                    dragging = false
                    tracker?.recycle(); tracker = null
                }
            }
            return true
        }
    }
}
