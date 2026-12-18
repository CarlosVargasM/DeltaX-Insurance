package com.deltax.translator
import android.content.Context
import android.media.AudioManager
import android.media.AudioDeviceInfo
import android.os.Build

class MeetingAudio(context: Context) {
    private val manager = context.getSystemService(Context.AUDIO_SERVICE) as AudioManager
    private var previousMode = AudioManager.MODE_NORMAL
    private var active = false
    fun start(): Boolean {
        if (Build.VERSION.SDK_INT < 31) return false
        val endpoint = manager.availableCommunicationDevices.firstOrNull {
            it.type == AudioDeviceInfo.TYPE_USB_HEADSET ||
            it.type == AudioDeviceInfo.TYPE_USB_DEVICE ||
            it.type == AudioDeviceInfo.TYPE_BLUETOOTH_SCO ||
            it.type == AudioDeviceInfo.TYPE_BLE_HEADSET ||
            it.type == AudioDeviceInfo.TYPE_WIRED_HEADSET
        } ?: return false
        previousMode = manager.mode
        manager.mode = AudioManager.MODE_IN_COMMUNICATION
        active = manager.setCommunicationDevice(endpoint)
        if (!active) manager.mode = previousMode
        return active
    }
    fun stop() {
        if (active && Build.VERSION.SDK_INT >= 31) {
            manager.clearCommunicationDevice()
            manager.mode = previousMode
        }
        active = false
    }
}
