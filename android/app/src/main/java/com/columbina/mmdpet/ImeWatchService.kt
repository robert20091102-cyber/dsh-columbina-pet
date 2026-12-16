package com.columbina.mmdpet

import android.accessibilityservice.AccessibilityService
import android.content.ComponentName
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Rect
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityWindowInfo

/**
 * 選用的鍵盤偵測：一般 App 無法得知其他 App 的鍵盤是否彈出，
 * 這個輔助功能服務只查看「輸入法視窗」是否存在與它的位置，通知桌寵浮到鍵盤上方。
 * 另外只看「切換到哪個 App」（套件名稱），讓桌寵對開啟的 App 做出反應。
 * 不讀取任何視窗內容或文字；本 App 沒有網路權限，這些資訊不會離開手機。
 */
class ImeWatchService : AccessibilityService() {
    companion object {
        @Volatile var running = false
            private set
    }

    private val rect = Rect()
    private var lastTop = Int.MIN_VALUE

    // 前景 App：切換後停留一下才通知（略過一閃而過的畫面），同一個 App 只通知一次
    private val handler = Handler(Looper.getMainLooper())
    private var pendingPkg: String? = null
    private var lastPkg: String? = null
    private var homePkg: String? = null
    private val deliver = Runnable { deliverApp() }

    override fun onServiceConnected() {
        running = true
        check()
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        check()
        if (event?.eventType == AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED) onWindowState(event)
    }

    private fun onWindowState(e: AccessibilityEvent) {
        val pkg = e.packageName?.toString() ?: return
        val cls = e.className?.toString() ?: return
        if (pkg == packageName) {
            // 回到本 App：之後再開同一個 App 也會有反應
            lastPkg = pkg; pendingPkg = null; handler.removeCallbacks(deliver)
            return
        }
        if (pkg == "com.android.systemui" || pkg == "android" || pkg == imePackage()) return
        // 只看真的切換到某個 App 的畫面（Activity），略過對話框、通知等
        val isActivity = runCatching { packageManager.getActivityInfo(ComponentName(pkg, cls), 0); true }.getOrDefault(false)
        if (!isActivity) return
        pendingPkg = pkg
        handler.removeCallbacks(deliver)
        handler.postDelayed(deliver, 800)
    }

    private fun deliverApp() {
        val pkg = pendingPkg ?: return
        pendingPkg = null
        if (pkg == lastPkg) return
        lastPkg = pkg
        val pm = packageManager
        val info = runCatching { pm.getApplicationInfo(pkg, 0) }.getOrNull()
        val label = info?.let { runCatching { pm.getApplicationLabel(it).toString() }.getOrNull() } ?: ""
        val category = info?.category ?: -1
        PetService.instance?.onForegroundApp(pkg, label, category, pkg == homePackage())
    }

    private fun imePackage(): String? =
        Settings.Secure.getString(contentResolver, Settings.Secure.DEFAULT_INPUT_METHOD)?.substringBefore('/')

    private fun homePackage(): String? {
        if (homePkg == null) {
            val i = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME)
            homePkg = runCatching { packageManager.resolveActivity(i, PackageManager.MATCH_DEFAULT_ONLY)?.activityInfo?.packageName }.getOrNull()
        }
        return homePkg
    }

    private fun check() {
        val list = runCatching { windows }.getOrNull() ?: return
        var top = -1
        for (w in list) {
            if (w.type == AccessibilityWindowInfo.TYPE_INPUT_METHOD) {
                w.getBoundsInScreen(rect)
                if (rect.height() > 0) top = if (top < 0) rect.top else minOf(top, rect.top)
            }
        }
        if (top == lastTop) return
        lastTop = top
        PetService.instance?.onImeChanged(top, fromHelper = true)
    }

    override fun onInterrupt() {}

    override fun onDestroy() {
        running = false
        handler.removeCallbacks(deliver)
        PetService.instance?.onImeChanged(-1, fromHelper = true)
        super.onDestroy()
    }
}
