import tkinter as tk
from tkinter import ttk
from threading import Thread
from application import Application
from routing import endpoints

root = tk.Tk()
root.title("DeltaX Translator")
root.geometry("760x480")
root.configure(bg="#101820")
style = ttk.Style(root)
style.theme_use("clam")
style.configure(".", background="#101820", foreground="#e4eef3", font=("Segoe UI", 12))
style.configure("TButton", background="#263b4b", foreground="#ffffff", bordercolor="#81b0bc", padding=10)
style.map("TButton", background=[("active","#426078")])
style.configure("TCombobox", fieldbackground="#17232d", foreground="#e4eef3", arrowcolor="#e4eef3")
style.map("TCombobox", fieldbackground=[("readonly","#17232d")], foreground=[("readonly","#e4eef3")])
root.option_add("*TCombobox*Listbox.background", "#17232d")
root.option_add("*TCombobox*Listbox.foreground", "#e4eef3")
tk.Label(root,text="DeltaX Translator",bg="#101820",fg="#ffb44c",font=("Segoe UI",22,"bold")).pack(pady=12)
devices = endpoints()
inputs = {f'{d["id"]}: {d["name"]}':d["id"] for d in devices if d["input"]}
outputs = {f'{d["id"]}: {d["name"]}':d["id"] for d in devices if d["output"]}
fields = []
for label, options in [("Micrófono", inputs), ("Audio reunión", inputs), ("Micrófono virtual de reunión", outputs), ("Auriculares / Bluetooth / USB", outputs)]:
    ttk.Label(root,text=label).pack()
    field = ttk.Combobox(root,values=list(options),state="readonly",width=75)
    field.pack()
    fields.append(field)
tttk.Label(root,text="Voz").pack()
speaker = ttk.Combobox(root,values=["Ryan","Alba","Qwen Ryan","Scottish Gentleman"],state="readonly")
speaker.pack()
speaker.set("Ryan")
status = tk.StringVar(value="Preparado")
ttk.Label(root,textvariable=status).pack()
log = tk.Text(root,height=9,bg="#17232d",fg="#e4eef3",insertbackground="#e4eef3",highlightbackground="#426078",highlightthickness=1,font=("Segoe UI",12))
log.pack(fill="both",expand=True)
app = None
def report(text):
    root.after(0,lambda: status.set(str(text)))
def receive(original,translated):
    root.after(0,lambda: log.insert("end",translated+"\n"))
def start():
    global app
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
