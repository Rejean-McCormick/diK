"""Read-only local R4 consultation preview. No publication, editing or network."""
import webbrowser
from pathlib import Path
import json,os,sys,tkinter as tk
from tkinter import ttk,messagebox,filedialog
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from dik import capitalisation_r4 as f
DEFAULT=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'Kristal'/'diK'/'federation-r4'/('r4-'+f.LEXEME_SHA[:16]+'-'+f.R2_SHA[:16])

def main():
    app=tk.Tk();app.title('diK — Consultation des ressources linguistiques R4');app.geometry('980x710');app.minsize(650,420)
    box=ttk.Frame(app,padding=16);box.pack(fill='both',expand=True)
    wormhole_row = ttk.Frame(box)
    wormhole_row.pack(fill='x')
    def open_wormhole(event=None):
        url = "http://127.0.0.1:47653/"
        try:
            opened = webbrowser.open_new_tab(url)
        except (OSError, webbrowser.Error):
            opened = False
        if not opened:
            messagebox.showerror("Wormhole", "Aucun navigateur ne s’est ouvert. Ouvrez cette adresse manuellement.\n" + url, parent=wormhole_row)
        return "break"

    wormhole = ttk.Button(
        wormhole_row, text="Ouvrir Wormhole", cursor="hand2", takefocus=True,
        command=open_wormhole, padding=(6, 3),
    )
    # The bundled kOA symbol works even when the application starts from a shortcut.
    symbol = (
        "iVBORw0KGgoAAAANSUhEUgAAAC4AAAAUCAYAAADyWA/8AAACzElEQVR42s2Vz29UVRTHP+f2DVjeKB"
        "0C2GjKtKhhgfwHEDYQ48YFhEQ3NISZYdoGEkBDAsGEGNKFhQKhM51OgSUrt7pz2YVxJRsSjSLFVI2G"
        "TtB5tDPvfllMUeOP0Jl5JZ7kJu/lvu/7fu55552DJFa7Bo7li9li/mA7mmetVwqFzdli7mK7OkcbIa"
        "c5UHl7Pv8yCUXQ4y9JpNrVtQU+X6p+Jfg0DjSTBPTAaGEvcDBlwcSaggN4gnNg+7KjuUPdQL9x4sR6"
        "J00LK39TLv+85uDz5fIPmF1FVnp9ZGRrp+CNRnQe2BY0NNGJ3nUi6l2Kx4G4SfNKJ/rto0d3CN6XWe"
        "nbavWn5wZ+98aNR8guCt4bLOYPtKO1CxdcjM0C3sV2udMv5joVbpFNg76WMTWQy21arW7bj/N5ZLsF"
        "pXuVysJzB/+yUmkgOwv0u9TqMjc0dqQfbByoB00+7ubndt2I71dmPwHmgOHB0cLbz5wDvmcSyHRT24"
        "mAS5JHJ1cuq0Mnj/T9Z4mMFN4S9i7w2zr1dJXtrsFb7XH2C8Ft4FW/FIz/66A5darX0BSAYLKTvp04"
        "OIBvcgaoI45li/n9/zCJHn0IvIZYNEtNJuGZCPiDavWBwRXAMM1sHRtL/1kiuTeB0wAyJr4vlR7+b8"
        "AB6m7dOLAANtgbL3/0tGcbNg2kgF82LPtrSfmZpKTeRXakkAfNAN6c7ZH3u2iBY9IH96ZnJ5LySizj"
        "APd/XbwJ3AGcPJ+BXV/ZWog3vDSVpFfXGe8/fDhMh2HYsOU0uAziODD8t8c+l/wZC3oifBzB+ocuiq"
        "Lvbt163DH40NjRrG/aTjmFYBlJoTMXyvs05vqQQhmhwYvARiAt/rjvA6ybUQAsAnUgAmqt7mQRRg1U"
        "x4jwqpnZ7xiPBTVJc0HcZBjjHdTyNwxJYLa0IvwrWQ2oGWscJgdkgAwCzNDTY7YYX3gCgF2RFDNsRC"
        "4AAAAASUVORK5CYII="
    )
    try:
        wormhole.mark = tk.PhotoImage(master=wormhole, data=symbol)
    except tk.TclError:
        wormhole.configure(text="kOA · Ouvrir Wormhole")
    else:
        wormhole.configure(image=wormhole.mark, compound="left")
    wormhole.pack(side='left', padx=(0, 12))
    wormhole.bind("<Return>", open_wormhole)
    ttk.Label(wormhole_row,text='diK · Consultation linguistique',font=('Segoe UI',18,'bold')).pack(side='left')
    ttk.Label(box,text='Observations candidates · Lecture seule · Aucune publication autorisée').pack(anchor='w',pady=(2,12))
    index=tk.StringVar(value=str(DEFAULT));mode=tk.StringVar(value='qid');term=tk.StringVar(value='Q89');lang=tk.StringVar(value='fr');state=tk.StringVar(value='Prêt')
    row=ttk.Frame(box);row.pack(fill='x',pady=4);ttk.Label(row,text='Génération').pack(side='left');ttk.Entry(row,textvariable=index).pack(side='left',fill='x',expand=True,padx=6)
    def choose():
        v=filedialog.askdirectory(initialdir=str(DEFAULT.parent) if DEFAULT.parent.exists() else str(Path.home()))
        if v:index.set(v)
    ttk.Button(row,text='Parcourir',command=choose).pack(side='right')
    row=ttk.Frame(box);row.pack(fill='x',pady=8)
    for label,key in [('Concept Q','qid'),('Concept CILI','ili'),('Lexème L/S/F','lexeme'),('Mot ou forme','term')]:ttk.Radiobutton(row,text=label,value=key,variable=mode).pack(side='left',padx=(0,12))
    row=ttk.Frame(box);row.pack(fill='x',pady=4);entry=ttk.Entry(row,textvariable=term);entry.pack(side='left',expand=True,fill='x');ttk.Label(row,text=' Langue ').pack(side='left');ttk.Entry(row,textvariable=lang,width=10).pack(side='left')
    panel=ttk.Frame(box);panel.pack(fill='both',expand=True,pady=10);view=tk.Text(panel,wrap='word',font=('Consolas',10),state='disabled');scroll=ttk.Scrollbar(panel,command=view.yview);view.configure(yscrollcommand=scroll.set);scroll.pack(side='right',fill='y');view.pack(side='left',fill='both',expand=True)
    pool=ThreadPoolExecutor(max_workers=1)
    def show(text):view.configure(state='normal');view.delete('1.0','end');view.insert('1.0',text);view.configure(state='disabled')
    def readable(result):
        chunks=['STATUT : '+result['status'],'Aucune équivalence approuvée. Aucun résultat n’est une traduction validée.']
        for name,obj in result.items():
            if isinstance(obj,dict) and 'rows' in obj:
                chunks.append('\n'+name.upper()+(' (résultats limités)' if obj['truncated'] else ''))
                if not obj['rows']:chunks.append('  Aucune observation dans cet index.')
                for record in obj['rows']:
                    for k in ('statement','evidence','context'):
                        if k in record and isinstance(record[k],str):
                            try:record[k]=json.loads(record[k])
                            except ValueError:pass
                    chunks.append(json.dumps(record,ensure_ascii=False,indent=2))
            elif name in ('lexeme','native_record'):chunks.append('\n'+name.upper()+'\n'+json.dumps(obj,ensure_ascii=False,indent=2))
        return '\n'.join(chunks)
    def poll(future):
        if not future.done():app.after(120,lambda:poll(future));return
        try:show(readable(future.result()));state.set('Consultation terminée · empreinte globale non recalculée')
        except Exception as e:show(type(e).__name__+': '+str(e));state.set('Consultation impossible')
        button.configure(state='normal')
    def go(*_):
        if str(button['state'])=='disabled':return
        button.configure(state='disabled');state.set('Consultation locale…');show('Recherche dans la génération sélectionnée…')
        kwargs={mode.get():term.get().strip(),'lang':lang.get().strip(),'limit':20,'native':mode.get()=='lexeme'};future=pool.submit(f.query,Path(index.get()),**kwargs);poll(future)
    button=ttk.Button(row,text='Consulter',command=go);button.pack(side='left',padx=6);entry.bind('<Return>',go);ttk.Label(box,textvariable=state).pack(anchor='w')
    def close():pool.shutdown(wait=False,cancel_futures=True);app.destroy()
    app.protocol('WM_DELETE_WINDOW',close);app.mainloop()
if __name__=='__main__':main()
