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
        // 跳躍曲線的時間點（秒），與 web/src/actions.js 的 JUMP 相同
        private const val HOP_UP = 0.1f
        private const val HOP_TOP = 0.7f
        private const val HOP_FALL = 0.9f
        private const val HOP_LAND = 1.65f
    }

    private val main = Handler(Looper.getMainLooper())
    private lateinit var wm: WindowManager
    private lateinit var root: TouchLayout
    private lateinit var web: WebView
    private lateinit var params: WindowManager.LayoutParams
    private val prefs by lazy { getSharedPreferences("pet", Context.MODE_PRIVATE) }
    private var scale = 1f
    private var gravity = false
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
        runCatching { web.destroy() }
        super.onDestroy()
    }

    override fun onConfigurationChanged(newConfig: Configuration) {
        super.onConfigurationChanged(newConfig)
        // 旋轉螢幕：重新限制位置，開啟重力時落回底部
        main.postDelayed({
            if (instance == null) return@postDelayed
            clamp()
            runCatching { wm.updateViewLayout(root, params) }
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
        clamp()
        @Suppress("DEPRECATION")
        Refresh.apply(params, wm.defaultDisplay, petFps)
        appForeground = MainActivity.foreground
        if (appForeground) { root.visibility = android.view.View.GONE; web.onPause() }
        wm.addView(root, params)
        web.loadUrl(WebSetup.PET_URL)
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

    /** 地面：螢幕底部扣掉導覽列 */
    private fun floorY(): Float {
        val (_, sh) = screenSize()
        val nav = if (Build.VERSION.SDK_INT >= 30) {
            wm.currentWindowMetrics.windowInsets.getInsets(WindowInsets.Type.navigationBars()).bottom
        } else {
            val id = resources.getIdentifier("navigation_bar_height", "dimen", "android")
            if (id > 0) resources.getDimensionPixelSize(id) else 0
        }
        return (sh - nav - params.height).toFloat()
    }

    private fun clamp() {
        val (sw, sh) = screenSize()
        // 至少保留一半在螢幕內
        params.x = params.x.coerceIn(-params.width / 2, sw - params.width / 2)
        params.y = params.y.coerceIn(-params.height / 3, sh - params.height / 2)
    }

    private fun send(json: String) {
        if (instance == null) return
        web.evaluateJavascript("window.hostMessage && window.hostMessage($json)", null)
    }

    private fun readSettings(json: String) {
        val o = runCatching { JSONObject(json) }.getOrNull() ?: JSONObject()
        scale = o.optDouble("petScale", 1.0).toFloat().coerceIn(0.3f, 3f)
        gravity = o.optBoolean("petGravity", false)
        petFps = o.optInt("petFps", 30)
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
        }
    }

    /** App 端修改了設定：調整視窗大小、重力，並通知網頁重新讀取 */
    fun onSettingsChanged(json: String) {
        val oldScale = scale
        val oldGravity = gravity
        val oldFps = petFps
        readSettings(json)
        if (petFps != oldFps) {
            @Suppress("DEPRECATION")
            Refresh.apply(params, wm.defaultDisplay, petFps)
            wm.updateViewLayout(root, params)
        }
        if (abs(scale - oldScale) > 0.01f) {
            val cx = params.x + params.width / 2
            val bottom = params.y + params.height
            params.width = dp(BASE_W_DP * scale).roundToInt()
            params.height = dp(BASE_H_DP * scale).roundToInt()
            params.x = cx - params.width / 2
            params.y = bottom - params.height
            clamp()
            wm.updateViewLayout(root, params)
        }
        if (gravity && !oldGravity && !appForeground) startFly(0f, 0f)
        send("""{"type":"settings"}""")
    }

    // ------------------------------------------------------------ 視窗運動：拋擲 / 重力 / 散步

    private enum class Mode { NONE, FLY, WALK, HOP }

    private var mode = Mode.NONE
    private var fx = 0f
    private var fy = 0f
    private var vx = 0f
    private var vy = 0f
    private var walkTarget = 0f
    private var walkDir = 1
    private var hopT = 0f
    private var hopBaseY = 0f
    private var hopHeight = 0f
    private var lastFrame = 0L
    private var touching = false
    private val frameCallback = Choreographer.FrameCallback { now -> step(now) }

    private fun startMotion(m: Mode) {
        mode = m
        fx = params.x.toFloat()
        fy = params.y.toFloat()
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
        vx = velX
        vy = velY
        if (!gravity && hypot(vx, vy) < dp(50f)) return
        if (gravity && abs(params.y - floorY()) < 2 && hypot(vx, vy) < dp(50f)) return
        startMotion(Mode.FLY)
        send("""{"type":"fly"}""")
    }

    /** 散步：水平移動 dx（dp） */
    fun walkBy(dxDp: Float) {
        if (touching || appForeground || mode != Mode.NONE || dxDp == 0f) return
        val (sw, _) = screenSize()
        walkTarget = (params.x + dp(dxDp)).coerceIn(0f, (sw - params.width).toFloat())
        if (abs(walkTarget - params.x) < dp(10f)) return
        walkDir = sign(walkTarget - params.x).toInt()
        startMotion(Mode.WALK)
        send("""{"type":"walk","dir":$walkDir}""")
    }

    /** 跳躍動作時能不能由視窗本身往上跳（JS 執行緒呼叫） */
    fun canHop(): Boolean = !touching && !appForeground && mode == Mode.NONE

    /** 視窗往上跳 heightDp，曲線與 actions.js 的 jumpCurve 相同 */
    fun hop(heightDp: Float) {
        if (!canHop() || heightDp <= 0f) return
        hopT = 0f
        hopHeight = dp(heightDp)
        startMotion(Mode.HOP)
        hopBaseY = fy
    }

    private fun smooth(x: Float): Float {
        val t = x.coerceIn(0f, 1f)
        return t * t * (3 - 2 * t)
    }

    private fun hopCurve(t: Float): Float = when {
        t < HOP_UP -> 0f
        t < HOP_TOP -> smooth((t - HOP_UP) / (HOP_TOP - HOP_UP))
        t < HOP_FALL -> 1f
        t < HOP_LAND -> 1f - smooth((t - HOP_FALL) / (HOP_LAND - HOP_FALL))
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
                    vy += dp(2600f) * dt
                    vx *= exp(-dt * 0.8f)
                } else {
                    val f = exp(-dt * 3f)
                    vx *= f; vy *= f
                }
                fx += vx * dt
                fy += vy * dt
                // 牆壁反彈
                val minX = -w * 0.25f
                val maxX = sw - w * 0.75f
                if (fx < minX) { fx = minX; vx = -vx * 0.5f }
                if (fx > maxX) { fx = maxX; vx = -vx * 0.5f }
                if (fy < -h * 0.25f) { fy = -h * 0.25f; vy = -vy * 0.5f }
                if (gravity) {
                    val floor = floorY()
                    if (fy >= floor) {
                        fy = floor
                        if (vy > dp(700f)) { vy = -vy * 0.32f; vx *= 0.7f } else finished = "land"
                    }
                } else {
                    val maxY = sh - h * 0.5f
                    if (fy > maxY) { fy = maxY; vy = -vy * 0.5f }
                    if (hypot(vx, vy) < dp(40f)) finished = "flyEnd"
                }
            }
            Mode.WALK -> {
                // 步伐約 1.22 秒一步、每步約 0.28 身高（與 actions.js 的走路關鍵格一致），隨桌寵大小縮放
                fx += dp(58f * scale) * dt * walkDir
                if ((walkDir > 0 && fx >= walkTarget) || (walkDir < 0 && fx <= walkTarget)) {
                    fx = walkTarget
                    finished = "walkEnd"
                }
                if (gravity) fy = floorY()
            }
            Mode.HOP -> {
                hopT += dt
                fy = hopBaseY - hopHeight * hopCurve(hopT)
                if (hopT >= HOP_LAND) {
                    fy = hopBaseY
                    finished = "hopEnd"
                }
            }
            Mode.NONE -> {}
        }
        val ox = params.x
        val oy = params.y
        params.x = fx.roundToInt()
        params.y = fy.roundToInt()
        if (params.x != ox || params.y != oy) {
            runCatching { wm.updateViewLayout(root, params) }
            val d = resources.displayMetrics.density
            send("""{"type":"drag","dx":${(params.x - ox) / d},"dy":${(params.y - oy) / d}}""")
        }
        if (finished != null) {
            mode = Mode.NONE
            prefs.edit().putInt("x", params.x).putInt("y", params.y).apply()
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
                    startX = params.x; startY = params.y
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
                        main.removeCallbacks(longPress)
                        send("""{"type":"dragStart"}""")
                    }
                    if (dragging) {
                        val ox = params.x
                        val oy = params.y
                        params.x = startX + dx.roundToInt()
                        params.y = startY + dy.roundToInt()
                        clamp()
                        if (params.x != ox || params.y != oy) {
                            wm.updateViewLayout(this, params)
                            send("""{"type":"drag","dx":${(params.x - ox) / density},"dy":${(params.y - oy) / density}}""")
                        }
                    }
                }
                MotionEvent.ACTION_UP -> {
                    main.removeCallbacks(longPress)
                    touching = false
                    tracker?.addMovement(ev)
                    if (dragging) {
                        send("""{"type":"dragEnd"}""")
                        prefs.edit().putInt("x", params.x).putInt("y", params.y).apply()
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
