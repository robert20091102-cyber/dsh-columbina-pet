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
import android.graphics.PixelFormat
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.view.Gravity
import android.view.MotionEvent
import android.view.ViewConfiguration
import android.view.WindowManager
import android.webkit.WebChromeClient
import android.webkit.WebView
import android.widget.FrameLayout
import org.json.JSONObject
import kotlin.math.abs
import kotlin.math.hypot
import kotlin.math.roundToInt

/**
 * 桌寵：前景服務 + 懸浮窗中的透明 WebView。
 * 觸控由原生層處理：拖曳移動視窗、點擊互動、長按打開 App。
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
    }

    private val main = Handler(Looper.getMainLooper())
    private lateinit var wm: WindowManager
    private lateinit var root: TouchLayout
    private lateinit var web: WebView
    private lateinit var params: WindowManager.LayoutParams
    private val prefs by lazy { getSharedPreferences("pet", Context.MODE_PRIVATE) }
    private var scale = 1f

    private val screenReceiver = object : BroadcastReceiver() {
        override fun onReceive(c: Context, i: Intent) {
            when (i.action) {
                Intent.ACTION_SCREEN_OFF -> { send("""{"type":"pause"}"""); web.onPause() }
                Intent.ACTION_USER_PRESENT, Intent.ACTION_SCREEN_ON -> { web.onResume(); send("""{"type":"resume"}""") }
            }
        }
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        instance = this
        startAsForeground()
        wm = getSystemService(WINDOW_SERVICE) as WindowManager
        scale = readScale(prefs.getString("settings", "") ?: "")
        createWindow()
        val filter = IntentFilter().apply {
            addAction(Intent.ACTION_SCREEN_OFF)
            addAction(Intent.ACTION_SCREEN_ON)
            addAction(Intent.ACTION_USER_PRESENT)
        }
        if (Build.VERSION.SDK_INT >= 33) registerReceiver(screenReceiver, filter, RECEIVER_NOT_EXPORTED)
        else registerReceiver(screenReceiver, filter)
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP) stopSelf()
        return START_NOT_STICKY
    }

    override fun onDestroy() {
        instance = null
        runCatching { unregisterReceiver(screenReceiver) }
        runCatching { wm.removeView(root) }
        runCatching { web.destroy() }
        super.onDestroy()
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

        val dm = resources.displayMetrics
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
            x = prefs.getInt("x", dm.widthPixels - w - dp(8f).roundToInt())
            y = prefs.getInt("y", dm.heightPixels - h - dp(120f).roundToInt())
        }
        clamp()
        wm.addView(root, params)
        web.loadUrl(WebSetup.PET_URL)
    }

    private fun clamp() {
        val dm = resources.displayMetrics
        // 至少保留一半在螢幕內
        params.x = params.x.coerceIn(-params.width / 2, dm.widthPixels - params.width / 2)
        params.y = params.y.coerceIn(-params.height / 3, dm.heightPixels - params.height / 2)
    }

    private fun send(json: String) {
        web.evaluateJavascript("window.hostMessage && window.hostMessage($json)", null)
    }

    private fun readScale(json: String): Float =
        runCatching { JSONObject(json).optDouble("petScale", 1.0).toFloat() }.getOrDefault(1f).coerceIn(0.3f, 3f)

    /** App 端修改了設定：調整視窗大小並通知網頁重新讀取 */
    fun onSettingsChanged(json: String) {
        val s = readScale(json)
        if (abs(s - scale) > 0.01f) {
            val cx = params.x + params.width / 2
            val bottom = params.y + params.height
            scale = s
            params.width = dp(BASE_W_DP * s).roundToInt()
            params.height = dp(BASE_H_DP * s).roundToInt()
            params.x = cx - params.width / 2
            params.y = bottom - params.height
            clamp()
            wm.updateViewLayout(root, params)
        }
        send("""{"type":"settings"}""")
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
        private val longPress = Runnable {
            longPressed = true
            performHapticFeedback(android.view.HapticFeedbackConstants.LONG_PRESS)
            startActivity(
                Intent(this@PetService, MainActivity::class.java)
                    .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_REORDER_TO_FRONT),
            )
        }

        override fun onInterceptTouchEvent(ev: MotionEvent) = true

        @SuppressLint("ClickableViewAccessibility")
        override fun onTouchEvent(ev: MotionEvent): Boolean {
            val density = resources.displayMetrics.density
            when (ev.actionMasked) {
                MotionEvent.ACTION_DOWN -> {
                    downX = ev.rawX; downY = ev.rawY
                    startX = params.x; startY = params.y
                    dragging = false; longPressed = false
                    main.postDelayed(longPress, ViewConfiguration.getLongPressTimeout().toLong() + 150)
                }
                MotionEvent.ACTION_MOVE -> {
                    val dx = ev.rawX - downX
                    val dy = ev.rawY - downY
                    if (!dragging && !longPressed && hypot(dx, dy) > slop) {
                        dragging = true
                        main.removeCallbacks(longPress)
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
                    if (dragging) {
                        prefs.edit().putInt("x", params.x).putInt("y", params.y).apply()
                    } else if (!longPressed) {
                        send("""{"type":"tap","x":${ev.x / density},"y":${ev.y / density}}""")
                    }
                    dragging = false
                }
                MotionEvent.ACTION_CANCEL -> {
                    main.removeCallbacks(longPress)
                    dragging = false
                }
            }
            return true
        }
    }
}
