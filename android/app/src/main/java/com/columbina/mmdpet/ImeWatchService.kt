package com.columbina.mmdpet

import android.accessibilityservice.AccessibilityService
import android.graphics.Rect
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityWindowInfo

/**
 * 選用的鍵盤偵測：一般 App 無法得知其他 App 的鍵盤是否彈出，
 * 這個輔助功能服務只查看「輸入法視窗」是否存在與它的位置，通知桌寵浮到鍵盤上方。
 * 不讀取任何視窗內容或文字。
 */
class ImeWatchService : AccessibilityService() {
    companion object {
        @Volatile var running = false
            private set
    }

    private val rect = Rect()
    private var lastTop = Int.MIN_VALUE

    override fun onServiceConnected() {
        running = true
        check()
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        check()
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
        PetService.instance?.onImeChanged(-1, fromHelper = true)
        super.onDestroy()
    }
}
