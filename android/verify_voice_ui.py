import subprocess, time, re, json, xml.etree.ElementTree as ET
from pathlib import Path

def adb(*args):
    return subprocess.check_output(["adb",*args],text=True)

def nodes():
    adb("shell","uiautomator","dump","/sdcard/test.xml")
    return list(ET.fromstring(adb("shell","cat","/sdcard/test.xml")).iter("node"))

def click(n):
    a,b,c,d=map(int,re.findall(r"\d+",n.get("bounds")))
    adb("shell","input","tap",str((a+c)//2),str((b+d)//2))

def tap(label, exact=False):
    for n in nodes():
        value=n.get("text","").lower()
        if (value == label.lower() if exact else label.lower() in value):
            click(n)
            return
    raise AssertionError("Control missing: "+label)

def wait_text(words, timeout=180):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        s=" ".join(n.get("text","") for n in nodes()).lower()
        if all(w in s for w in words): return
        time.sleep(3)
    raise AssertionError("Expected "+str(words)+"; last UI: "+s)

def choose(direction):
    tap("→")
    for attempt in range(24):
        ns=nodes()
        for n in ns:
            if n.get("text","") == direction:
                click(n)
                return
        popup=next((n for n in ns if n.get("scrollable")=="true" and "ListView" in n.get("class","")),None)
        if popup is None: break
        a,b,c,d=map(int,re.findall(r"\d+",popup.get("bounds")))
        x=(a+c)//2
        low, high = b+(d-b)//4, b+(d-b)*3//4
        start, end = (low,high) if attempt < 8 else (high,low)
        adb("shell","input","swipe",str(x),str(start),str(x),str(end),"350")
    adb("shell","input","keyevent","4")
    raise AssertionError("Direction missing: "+direction)

report=[]
try:
    tap("Comenzar")
    names=["Español", "English", "Runasimi", "Náhuat", "Kreyòl ayisyen"]
    pairs=[(a,b) for a in range(5) for b in range(5) if a!=b and (a<2 or b<2)]
    # Verify all declared non-core directions are honestly blocked.
    for a,b in pairs:
        if a<2 and b<2: continue
        direction=names[a]+" → "+names[b]
        row={"direction":direction,"asr":"not_run","translation":"not_run","tts":"not_run"}
        report.append(row)
        choose(direction)
        tap("Iniciar",exact=True)
        wait_text(["traducción no disponible por el momento"],30)
        row["result"]="unavailable"
    for source,target,fixture,expected in [("Español","English","/tmp/es.wav",["good","water"]),("English","Español","/tmp/en.wav",["buenos","agua"])]:
        row={"direction":source+" → "+target,"asr":"not_run","translation":"not_run","tts":"not_verified"}
        report.append(row)
        tap("Discurso")
        choose(row["direction"])
        tap("Iniciar",exact=True)
        wait_text(["escuchando"])
        subprocess.run(["paplay",fixture],check=True)
        wait_text(expected,60)
        row.update(asr="pass",translation="pass",result="partial")
        tap("Detener",exact=True)
finally:
    Path("android-functional-results.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=True,indent=2))
