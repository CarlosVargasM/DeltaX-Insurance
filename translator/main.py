import tkinter as tk
from tkinter import ttk
from threading import Thread
from application import Application
from routing import endpoints

root = tk.Tk()
root.title("DeltaX Translator")
root.geometry("440x760")
root.configure(bg="#F8F8EE")
style = ttk.Style(root)
style.theme_use("clam")
style.configure(".", background="#F8F8EE", foreground="#25392C", font=("Segoe UI", 12))
style.configure("TButton", background="#31583B", foreground="#ffffff", bordercolor="#A9B8A5", padding=10)
style.map("TButton", background=[("active","#426B46")])
style.configure("TCombobox", fieldbackground="#F1F2E8", foreground="#25392C", arrowcolor="#25392C")
style.map("TCombobox", fieldbackground=[("readonly","#F1F2E8")], foreground=[("readonly","#25392C")])
root.option_add("*TCombobox*Listbox.background", "#F1F2E8")
root.option_add("*TCombobox*Listbox.foreground", "#25392C")
tk.Label(root,text="DeltaX Translator",bg="#F8F8EE",fg="#25392C",font=("Segoe UI",22,"bold")).pack(pady=12)
mode = tk.StringVar(value="Discurso")
mode_status = tk.StringVar(value="Discurso y Conversación: integración pendiente")
for name in ("Discurso", "Conversación", "Reunión"):
    ttk.Button(root,text=name,command=lambda n=name: (mode.set(n),mode_status.set(n + (": configurar audio" if n == "Reunión" else ": integración pendiente")))).pack(fill="x",padx=24,pady=3)
ttk.Label(root,textvariable=mode_status).pack()
devices = endpoints()
inputs = {f'{d["id"]}: {d["name"]}':d["id"] for d in devices if d["input"]}
outputs = {f'{d["id"]}: {d["name"]}':d["id"] for d in devices if d["output"]}
fields = []
for label, options in [("Micrófono", inputs), ("Audio reunión", inputs), ("Micrófono virtual de reunión", outputs), ("Auriculares / Bluetooth / USB", outputs)]:
    ttk.Label(root,text=label).pack()
    field = ttk.Combobox(root,values=list(options),state="readonly",width=38)
    field.pack()
    fields.append(field)
tttk.Label(root,text="Voz").pack()
speaker = ttk.Combobox(root,values=["Ryan","Alba","Qwen Ryan","Scottish Gentleman"],state="readonly")
speaker.pack()
speaker.set("Ryan")
status = tk.StringVar(value="Preparado")
ttk.Label(root,textvariable=status).pack()
log = tk.Text(root,height=9,bg="#F1F2E8",fg="#25392C",insertbackground="#25392C",highlightbackground="#426B46",highlightthickness=1,font=("Segoe UI",12))
log.pack(fill="both",expand=True)
app = None
def report(text):
    root.after(0,lambda: status.set(str(text)))
def receive(original,translated):
    root.after(0,lambda: log.insert("end",translated+"\n"))
def start():
    global app
    if mode.get() != "Reunión":
        report("Modo pendiente de integración")
        return
    try:
        args = (inputs[fields[0].get()],inputs[fields[1].get()],outputs[fields[2].get()],speaker.get())
        playback = outputs[fields[3].get()]
    except KeyError:
        report("Selecciona los dispositivos de audio")
        return
    start_button.config(state="disabled")
    def worker():
        global app
        try:
            report("Cargando motores locales")
            app = Application(*args,receive,report,playback_device=playback)
            app.start()
            report("Traducción activa")
        except Exception as exc:
            report(exc)
            root.after(0,lambda:start_button.config(state="normal"))
    Thread(target=worker,daemon=True).start()
def stop():
    if app:
        def worker():
            app.stop()
            report("Detenido")
            root.after(0,lambda:start_button.config(state="normal"))
        Thread(target=worker,daemon=True).start()
start_button = ttk.Button(root,text="Iniciar",command=start)
start_button.pack(side="left")
ttk.Button(root,text="Detener",command=stop).pack(side="left")
root.mainloop()
