"""Read-only local R4 consultation preview. No publication, editing or network."""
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
    ttk.Label(box,text='diK · Consultation linguistique',font=('Segoe UI',18,'bold')).pack(anchor='w')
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
