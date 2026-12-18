import numpy as np
from threading import RLock
class EchoCanceller:
    def __init__(self, taps=2048, adaptation=0.15):
        self.weights=np.zeros(taps,dtype=np.float32)
        self.history=np.zeros(taps,dtype=np.float32)
        self.adaptation=adaptation
        self.lock=RLock()
    def process(self,microphone,reference):
        mic=np.asarray(microphone,dtype=np.float32).reshape(-1)
        ref=np.asarray(reference,dtype=np.float32).reshape(-1)
        if mic.size!=ref.size:
            raise ValueError("Aligned reference and microphone frames required")
        out=np.empty_like(mic)
        with self.lock:
            for i,x in enumerate(ref):
                self.history[1:]=self.history[:-1]
                self.history[0]=x
                estimate=np.dot(self.weights,self.history)
                error=mic[i]-estimate
                out[i]=error
                self.weights+=self.adaptation*error*self.history/(1e-6+np.dot(self.history,self.history))
        return out

class PlaybackReference:
    """Buffer playback reference at recognition sample rate."""
    def __init__(self):
        from collections import deque
        self.frames=deque()
        self.lock=RLock()
        self.canceller=EchoCanceller()
    def push(self,wave,rate):
        from scipy.signal import resample_poly
        from math import gcd
        g=gcd(int(rate),16000)
        data=resample_poly(np.asarray(wave,dtype=np.float32).reshape(-1),16000//g,int(rate)//g)
        with self.lock:
            self.frames.extend(data)
    def filter(self,mic):
        with self.lock:
            ref=np.array([self.frames.popleft() if self.frames else 0.0 for _ in mic],dtype=np.float32)
        return self.canceller.process(mic,ref)
