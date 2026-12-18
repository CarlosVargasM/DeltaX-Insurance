import tkinter as tk
from tkinter import ttk
from threading import Thread
from application import Application
from routing import endpoints
from meeting_setup import meeting_profile

root = tk.Tk()
root.title("DeltaX Translator")
root.geometry("440x760")
root.minsize(360,600)
root.configure(bg="#FBFAF1")
style = ttk.Style(root)
style.theme_use("clam")
style.configure(".", background="#FBFAF1", foreground="#243729", font=("Segoe UI", 12))
style.configure("TButton", background="#31583B", foreground="#ffffff", bordercolor="#A9B8A5", padding=10)
style.map("TButton", background=[("active","#426B46")])
style.configure("TCombobox", fieldbackground="#F1F2E8", foreground="#243729", arrowcolor="#243729")
style.map("TCombobox", fieldbackground=[("readonly","#F1F2E8")], foreground=[("readonly","#243729")])
root.option_add("*TCombobox*Listbox.background", "#F1F2E8")
root.option_add("*TCombobox*Listbox.foreground", "#243729")
tk.Label(root,text="DeltaX Translator",bg="#FBFAF1",fg="#243729",font=("Segoe UI",22,"bold")).pack(pady=12)
mode = tk.StringVar(value="Discurso")
mode_status = tk.StringVar(value="Selecciona un modo")
for name in ("Discurso", "Conversación", "Reunión"):
    ttk.Button(root,text=name,command=lambda n=name: (mode.set(n),mode_status.set(dictionary.get(n,n) if ui_language.get()=="EN" else n))).pack(fill="x",padx=24,pady=3)
ttk.Label(root,textvariable=mode_status).pack()
devices = endpoints()
inputs = {f'{d["id"]}: {d["name"]}':d["id"] for d in devices if d["input"]}
outputs = {f'{d["id"]}: {d["name"]}':d["id"] for d in devices if d["output"]}
fields = []
field_labels = []
for label, options in [("Micrófono", inputs), ("Audio reunión", inputs), ("Micrófono virtual de reunión", outputs), ("Auriculares / Bluetooth / USB", outputs)]:
    caption = ttk.Label(root,text=label)
    caption.pack()
    field_labels.append(caption)
    field = ttk.Combobox(root,values=list(options),state="readonly",width=38)
    field.pack()
    fields.append(field)
    if options: field.current(0)
voice_label = ttk.Label(root,text="Voz")
voice_label.pack()
speaker = ttk.Combobox(root,values=["Ryan","Alba","Qwen Ryan","Scottish Gentleman"],state="readonly")
speaker.pack()
speaker.set("Ryan")
target = ttk.Combobox(root,values=["English","Español"],state="readonly")
target.set("English")
target.pack()
meeting_hint = tk.StringVar(value='')
meeting_label = ttk.Label(root,textvariable=meeting_hint,wraplength=390)
def refresh_mode(*_):
    meeting = mode.get() == "Reunión"
    for i in (1,2):
        if meeting:
            field_labels[i].pack(before=field_labels[3])
            fields[i].pack(before=field_labels[3])
        else:
            field_labels[i].pack_forget()
            fields[i].pack_forget()
    if meeting:
        profile = meeting_profile(devices)
        if profile:
            for field, device_id in zip(fields,profile['ids']):
                field.set(next(k for k in (inputs if field in fields[:2] else outputs) if k.startswith(str(device_id)+':')))
            meeting_hint.set('Meet / Zoom / Teams: Mic: '+profile['mic']+' | Speaker: '+profile['speaker'])
        else:
            meeting_hint.set('Meet / Zoom / Teams: two separate virtual audio cables required.')
        meeting_label.pack(before=status_label)
    else: meeting_label.pack_forget()
    if mode.get() == "Discurso": target.pack(before=status_label)
    else: target.pack_forget()
status = tk.StringVar(value="Preparado")
status_label = ttk.Label(root,textvariable=status)
status_label.pack()
mode.trace_add("write",refresh_mode)
refresh_mode()
log = tk.Text(root,height=9,bg="#F1F2E8",fg="#243729",insertbackground="#243729",highlightbackground="#426B46",highlightthickness=1,font=("Segoe UI",12))
log.pack(fill="both",expand=True)
app = None
def report(text):
    root.after(0,lambda: status.set(dictionary.get(str(text),str(text)) if ui_language.get()=="EN" else str(text)))
def receive(original,translated):
    root.after(0,lambda: log.insert("end",translated+"\n"))
def start():
    global app
    selected_mode = {"Reunión":"meeting","Discurso":"speech","Conversación":"conversation"}[mode.get()]
    target_language = "en" if target.get() == "English" else "es"
    try:
        args = (inputs[fields[0].get()],inputs[fields[1].get()] if selected_mode == "meeting" else None,outputs[fields[2].get()] if selected_mode == "meeting" else None,speaker.get())
        playback = outputs[fields[3].get()]
    except KeyError:
        report("Selecciona los dispositivos de audio")
        return
    if selected_mode == 'meeting' and not meeting_profile(devices):
        report('Two separate virtual audio cables required')
        return
    start_button.config(state="disabled")
    def worker():
        global app
        try:
            report("Cargando motores locales")
            app = Application(*args,receive,report,playback_device=playback,mode=selected_mode,target_language=target_language)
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
start_button.pack(side="left",fill="x",expand=True,padx=12,pady=12)
ttk.Button(root,text="Detener",command=stop).pack(side="left",fill="x",expand=True,padx=12,pady=12)
# Interface language is independent of translation direction.
ui_language = tk.StringVar(value="ES")
dictionary = {"Discurso":"Speech","Conversación":"Conversation","Reunión":"Meeting","Micrófono":"Microphone","Audio reunión":"Meeting audio","Micrófono virtual de reunión":"Virtual meeting microphone","Auriculares / Bluetooth / USB":"Headphones / Bluetooth / USB","Voz":"Voice","Iniciar":"Start","Detener":"Stop","Preparado":"Ready","Discurso y Conversación: integración pendiente":"Select a mode","Modo pendiente de integración":"Mode integration pending","Selecciona los dispositivos de audio":"Select audio devices","Cargando motores locales":"Loading local engines","Traducción activa":"Translation active","Detenido":"Stopped"}
labels = [(widget,widget.cget("text")) for widget in root.winfo_children() if isinstance(widget,(ttk.Label,ttk.Button)) and not (isinstance(widget,ttk.Label) and widget.cget("textvariable"))]
def change_language(lang):
    ui_language.set(lang)
    for widget, original in labels:
        widget.configure(text=dictionary.get(original,original) if lang=="EN" else original)
    for variable in (status,mode_status):
        current=variable.get()
        reverse={v:k for k,v in dictionary.items()}
        original=reverse.get(current,current)
        variable.set(dictionary.get(original,original) if lang=="EN" else original)
bar=ttk.Frame(root)
bar.pack(before=root.winfo_children()[0],fill="x",padx=24)
for lang in ("EN","ES"):
    ttk.Button(bar,text=lang,command=lambda l=lang:change_language(l)).pack(side="right")
welcome = tk.Frame(root,bg="#FBFAF1")
welcome.place(relx=0,rely=0,relwidth=1,relheight=1)
tk.Label(welcome,text="DeltaX",font=("Georgia",42,"bold"),bg="#FBFAF1",fg="#243729").pack(pady=(65,8))
tk.Label(welcome,text="Agtech · Carbon Credits · Green Finance",bg="#FBFAF1",fg="#243729").pack()
headline=tk.Label(welcome,text="HABLA.\nCOMUNICA.\nCONECTA.",font=("Georgia",30),bg="#FBFAF1",fg="#243729")
headline.pack(pady=50)
begin=ttk.Button(welcome,text="Comenzar",command=welcome.destroy)
begin.pack(fill="x",padx=32)
def welcome_language(lang):
    change_language(lang)
    headline.config(text="SPEAK.\nCOMMUNICATE.\nCONNECT." if lang=="EN" else "HABLA.\nCOMUNICA.\nCONECTA.")
    begin.config(text="Begin" if lang=="EN" else "Comenzar")
welcome_bar=ttk.Frame(welcome)
welcome_bar.place(relx=1,x=-12,y=12,anchor="ne")
for lang in ("ES","EN"):
    ttk.Button(welcome_bar,text=lang,command=lambda l=lang:welcome_language(l)).pack(side="left")
root.mainloop()
