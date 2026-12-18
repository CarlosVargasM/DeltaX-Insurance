"""Route translated speech to an installed virtual audio cable."""
import threading
import numpy as np
import sounddevice as sd

def endpoints():
    hosts = sd.query_hostapis()
    return [{"id": i, "name": d["name"], "host": hosts[d["hostapi"]]["name"],
             "input": d["max_input_channels"], "output": d["max_output_channels"],
             "rate": int(d["default_samplerate"])}
            for i, d in enumerate(sd.query_devices())]

class Routing:
    def __init__(self, microphone, meeting_capture, virtual_output, playback_device=None):
        self.microphone = microphone
        self.meeting_capture = meeting_capture
        self.virtual_output = virtual_output
        self.playback_device = playback_device
        if playback_device is not None and playback_device == virtual_output:
            raise ValueError('Select distinct physical playback and virtual microphone outputs')
        self.lock = threading.Lock()
        if microphone == meeting_capture:
            raise ValueError("Separate physical microphone and incoming meeting audio")
        for device in (microphone, meeting_capture):
            sd.check_input_settings(device=device, channels=1, samplerate=int(sd.query_devices(device, "input")["default_samplerate"]), dtype="float32")
        self.info = sd.query_devices(virtual_output, "output")
        self.rate = int(self.info["default_samplerate"])
        self.channels = min(2, int(self.info["max_output_channels"]))
        sd.check_output_settings(device=virtual_output, channels=self.channels,
                                 samplerate=self.rate, dtype="float32")

    def receive(self, wave, rate):
        info = sd.query_devices(self.playback_device, "output")
        target = int(info["default_samplerate"])
        channels = min(2, int(info["max_output_channels"]))
        audio = np.asarray(wave, dtype=np.float32).reshape(-1)
        if int(rate) != target:
            from scipy.signal import resample_poly
            from math import gcd
            g = gcd(int(rate), target)
            audio = resample_poly(audio, target//g, int(rate)//g)
        with sd.OutputStream(device=self.playback_device, samplerate=target,
                             channels=channels, dtype="float32") as stream:
            stream.write(np.repeat(np.clip(audio,-1,1)[:,None],channels,axis=1).astype(np.float32))

    def send(self, wave, rate):
        wave = np.asarray(wave, dtype=np.float32).reshape(-1)
        if not len(wave):
            return
        if rate != self.rate:
            from scipy.signal import resample_poly
            from math import gcd
            divisor = gcd(int(rate), self.rate)
            wave = resample_poly(wave, self.rate // divisor, int(rate) // divisor)
        audio = np.repeat(np.clip(wave, -1, 1)[:, None], self.channels, axis=1)
        with self.lock:
            with sd.OutputStream(device=self.virtual_output, samplerate=self.rate,
                                 channels=self.channels, dtype="float32") as stream:
                stream.write(audio.astype(np.float32))

# Windows requires an installed virtual audio cable/driver. Select its playback
# endpoint here and its paired recording endpoint as the meeting microphone.
# Incoming meeting audio needs a separate capture endpoint; never loop the
# translated output into incoming recognition. This module does not install a driver.
