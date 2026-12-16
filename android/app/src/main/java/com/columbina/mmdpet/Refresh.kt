package com.columbina.mmdpet

import android.view.Display
import android.view.WindowManager

/** 依幀率設定要求螢幕更新率：超過 60 時挑同解析度下不超過目標的最高更新率（90 / 120Hz 螢幕）。 */
object Refresh {
    fun apply(lp: WindowManager.LayoutParams, display: Display?, fps: Int) {
        if (display == null) return
        if (fps <= 60) {
            lp.preferredDisplayModeId = 0
            lp.preferredRefreshRate = 0f
            return
        }
        val cur = display.mode
        val best = display.supportedModes
            .filter { it.physicalWidth == cur.physicalWidth && it.physicalHeight == cur.physicalHeight }
            .filter { it.refreshRate <= fps + 1f }
            .maxByOrNull { it.refreshRate } ?: return
        lp.preferredDisplayModeId = best.modeId
        lp.preferredRefreshRate = best.refreshRate
    }
}
