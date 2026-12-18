import subprocess, time, re, xml.etree.ElementTree as ET
def adb(*args):
    return subprocess.check_output(["adb",*args],text=True)
def nodes():
    adb("shell","uiautomator","dump","/sdcard/test.xml")
    return list(ET.fromstring(adb("shell","cat","/sdcard/test.xml")).iter("node"))
def tap(label):
    for n in nodes():
        if label.lower() in n.get("text","").lower():
            a,b,c,d=map(int,re.findall(r"\d+",n.get("bounds")))
            adb("shell","input","tap",str((a+c)//2),str((b+d)//2))
            return
    raise AssertionError("Control missing: "+label)
def wait_text(words, timeout=180):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        s=" ".join(n.get("text","") for n in nodes()).lower()
        if all(w in s for w in words): return
        time.sleep(3)
    raise AssertionError("Expected "+str(words)+"; last UI: "+s)
tap("Comenzar")
for source,fixture,expected in [("Español", "/tmp/es.wav",["good","water"]),("English", "/tmp/en.wav",["buenos","agua"])]:
    tap("Discurso")
    tap("→")
    tap(source+" →")
    tap("Iniciar")
    wait_text(["escuchando"])
    subprocess.run(["paplay",fixture],check=True)
    wait_text(expected,60)
    tap("Detener")
print("Both UI text translations observed; audible TTS not verified")
