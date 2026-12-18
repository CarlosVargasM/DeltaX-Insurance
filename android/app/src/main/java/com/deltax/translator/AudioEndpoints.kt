package com.deltax.translator
import android.media.AudioManager
import android.media.AudioDeviceInfo
import android.media.AudioRecord
import android.media.AudioTrack

class AudioEndpoints(private val manager: AudioManager) {
    fun inputs(): List<AudioDeviceInfo> = manager.getDevices(AudioManager.GET_DEVICES_INPUTS).toList()
    fun outputs(): List<AudioDeviceInfo> = manager.getDevices(AudioManager.GET_DEVICES_OUTPUTS).toList()
    fun selectInput(record: AudioRecord, id: Int): Boolean =
        inputs().firstOrNull { it.id == id }?.let { record.setPreferredDevice(it) } ?: false
    fun selectOutput(track: AudioTrack, id: Int): Boolean =
        outputs().firstOrNull { it.id == id }?.let { track.setPreferredDevice(it) } ?: false
}
