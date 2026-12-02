from __future__ import annotations
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from pathlib import Path
from dataclasses import asdict
import json, math, sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mm8gmc_core import *
from project_model import ProjectModel
from definition_importer import load_a2l
from map_scanner import find_parallel_blocks, find_axis_candidates, find_map_candidates, find_similar_blocks, linear_selection_geometry

APP_TITLE='MarelliCal Classic v1.8.2 — Expert Workflow'


def clamp_raw(v:int,bits:int,signed:bool)->int:
    lo=-(1<<(bits-1)) if signed else 0
    hi=(1<<(bits-1))-1 if signed else (1<<bits)-1
    return max(lo,min(hi,int(v)))


def map_to_dict(m:MapDef)->dict:
    return {'uid':m.uid,'name':m.name,'description':m.description,'category':m.category,'address':m.address,'rows':m.rows,'cols':m.cols,'bits':m.bits,'signed':m.signed,'byte_order':m.byte_order,'editable_policy':m.editable_policy,'units':m.units,'equation':m.equation,'byte_order':m.byte_order,
            'x':asdict(m.x),'y':asdict(m.y),'editable_policy':m.editable_policy,'confidence':m.confidence,'source':m.source}

def axis_from_dict(d:dict)->AxisDef:
    return AxisDef(**{k:d.get(k,v) for k,v in asdict(AxisDef()).items()})

def map_from_dict(d:dict)->MapDef:
    kw={k:d[k] for k in ('uid','name','description','category','address','rows','cols','bits','signed','units','equation','byte_order','editable_policy','confidence','source') if k in d}
    kw['x']=axis_from_dict(d.get('x',{})); kw['y']=axis_from_dict(d.get('y',{})); return MapDef(**kw)

class MapMatrix(ttk.Frame):
    def __init__(self,parent,on_edit=None):
        super().__init__(parent); self.on_edit=on_edit; self.canvas=tk.Canvas(self,bg='#fbfbfb',highlightthickness=0); self.xbar=ttk.Scrollbar(self,orient='horizontal',command=self.canvas.xview); self.ybar=ttk.Scrollbar(self,orient='vertical',command=self.canvas.yview); self.canvas.configure(xscrollcommand=self.xbar.set,yscrollcommand=self.ybar.set)
        self.canvas.grid(row=0,column=0,sticky='nsew'); self.ybar.grid(row=0,column=1,sticky='ns'); self.xbar.grid(row=1,column=0,sticky='ew'); self.rowconfigure(0,weight=1); self.columnconfigure(0,weight=1)
        self.canvas.bind('<Button-1>',self._click); self.canvas.bind('<Double-1>',self._double); self.canvas.bind('<MouseWheel>',lambda e:self.canvas.yview_scroll(-1 if e.delta>0 else 1,'units'))
        self.m=None; self.data=None; self.eng=True; self.transpose=False; self.cells=[]; self.selected=set(); self.anchor=None
    def render(self,data,m,engineering=True,transpose=False,compare_data=None):
        self.data=data; self.m=m; self.eng=engineering; self.transpose=transpose; self.selected.clear(); self.anchor=None; self.canvas.delete('all'); self.cells=[]; self.diff_indices=set()
        if data is not None and m is not None and compare_data is not None:
            try:self.diff_indices={i for i,(a,b) in enumerate(zip(read_map(data,m),read_map(compare_data,m))) if a!=b}
            except Exception:self.diff_indices=set()
        if data is None or m is None:return
        vals=read_map(data,m); xraw=read_axis(data,m.x); yraw=read_axis(data,m.y)
        x=[engineer(v,m.x.equation) if isinstance(v,(int,float)) else v for v in xraw]; y=[engineer(v,m.y.equation) if isinstance(v,(int,float)) else v for v in yraw]
        dr=m.cols if transpose else m.rows; dc=m.rows if transpose else m.cols
        cw=84; ch=27; hw=100; hh=32
        self.canvas.create_rectangle(0,0,hw,hh,fill='#dfe5ea',outline='#aab4bd'); self.canvas.create_text(hw/2,hh/2,text=m.units or 'value',font=('Segoe UI',8,'bold'))
        for c in range(dc):
            label=(y[c] if transpose and c<len(y) else x[c] if not transpose and c<len(x) else c)
            xx=hw+c*cw; self.canvas.create_rectangle(xx,0,xx+cw,hh,fill='#e8edf1',outline='#b8c1c8'); self.canvas.create_text(xx+cw/2,hh/2,text=self._fmt(label),font=('Segoe UI',8))
        for r in range(dr):
            label=(x[r] if transpose and r<len(x) else y[r] if not transpose and r<len(y) else r)
            yy=hh+r*ch; self.canvas.create_rectangle(0,yy,hw,yy+ch,fill='#e8edf1',outline='#b8c1c8'); self.canvas.create_text(hw-5,yy+ch/2,text=self._fmt(label),anchor='e',font=('Segoe UI',8))
            for c in range(dc):
                idx=(c*m.cols+r) if transpose else (r*m.cols+c); raw=vals[idx]; v=engineer(raw,m.equation) if engineering else raw
                xx=hw+c*cw; color=('#fff0c9' if idx in self.diff_indices else ('#ffffff' if (r+c)%2==0 else '#f5f7f8')); rid=self.canvas.create_rectangle(xx,yy,xx+cw,yy+ch,fill=color,outline='#d0d5d9',tags=(f'cell_{idx}',)); tid=self.canvas.create_text(xx+cw-5,yy+ch/2,text=self._fmt(v),anchor='e',font=('Consolas',9),tags=(f'cell_{idx}',)); self.cells.append((idx,r,c,rid,tid,xx,yy,xx+cw,yy+ch))
        self.canvas.configure(scrollregion=(0,0,hw+dc*cw+2,hh+dr*ch+2))
    def _fmt(self,v):
        if isinstance(v,float):return f'{v:.4f}'.rstrip('0').rstrip('.')
        return str(v)
    def _at(self,e):
        x=self.canvas.canvasx(e.x); y=self.canvas.canvasy(e.y)
        for cell in self.cells:
            if cell[5]<=x<cell[7] and cell[6]<=y<cell[8]:return cell
        return None
    def _click(self,e):
        cell=self._at(e)
        if not cell:return
        idx,r,c=cell[:3]
        if e.state & 0x0001 and self.anchor is not None:
            ar,ac=self.anchor; self.selected.clear()
            for cc in self.cells:
                if min(ar,r)<=cc[1]<=max(ar,r) and min(ac,c)<=cc[2]<=max(ac,c):self.selected.add(cc[0])
        else:self.selected={idx}; self.anchor=(r,c)
        self._paint()
    def _double(self,e):
        c=self._at(e)
        if c and self.on_edit:self.on_edit(c[0])
    def _paint(self):
        for idx,r,c,rid,tid,*_ in self.cells:self.canvas.itemconfigure(rid,fill='#cfe8ff' if idx in self.selected else ('#fff0c9' if idx in getattr(self,'diff_indices',set()) else ('#ffffff' if (r+c)%2==0 else '#f5f7f8')))
    def selected_indices(self):return sorted(self.selected)
    def set_selected(self,indices):
        self.selected=set(int(i) for i in indices); self._paint()

class PlotCanvas(ttk.Frame):
    def __init__(self,parent,mode='2d'):
        super().__init__(parent); self.mode=mode; self.canvas=tk.Canvas(self,bg='white',highlightthickness=0); self.canvas.pack(fill='both',expand=True); self.canvas.bind('<Configure>',lambda e:self.redraw()); self.data=None; self.m=None; self.compare_data=None
    def set_map(self,data,m,compare_data=None):self.data=data; self.m=m; self.compare_data=compare_data; self.redraw()
    def redraw(self):
        c=self.canvas; c.delete('all'); w=max(c.winfo_width(),400); h=max(c.winfo_height(),300)
        if self.data is None or self.m is None:return
        m=self.m; vals=[float(engineer(v,m.equation)) for v in read_map(self.data,m)]; c.create_text(10,10,text=m.name,anchor='nw',font=('Segoe UI',10,'bold'),fill='#263238')
        if not vals:return
        mn=min(vals); mx=max(vals); span=mx-mn or 1.0
        if self.mode=='2d':
            left,top,right,bottom=55,38,w-20,h-35; c.create_line(left,bottom,right,bottom,fill='#5c6670'); c.create_line(left,top,left,bottom,fill='#5c6670')
            rows=max(1,m.rows); cols=max(1,m.cols); palette=['#0067b1','#cc3d3d','#3f8f45','#9455a5','#d27c17','#00838f']
            for r in range(rows):
                pts=[]
                for col in range(cols):
                    i=r*cols+col
                    if i>=len(vals):break
                    x=left+(right-left)*(col/(max(1,cols-1))); y=bottom-(bottom-top)*((vals[i]-mn)/span); pts.extend((x,y))
                if len(pts)>=4:c.create_line(*pts,fill=palette[r%len(palette)],width=1.4)
            if self.compare_data is not None:
                try:
                    other=read_map(self.compare_data,m); raw_now=read_map(self.data,m)
                    for i,(v,ov) in enumerate(zip(vals,other)):
                        if raw_now[i]==ov:continue
                        rr=i//cols; cc=i%cols; x=left+(right-left)*(cc/max(1,cols-1)); y=bottom-(bottom-top)*((v-mn)/span); c.create_oval(x-3,y-3,x+3,y+3,fill='#d11',outline='')
                except Exception:pass
            c.create_text(left-5,top,text=f'{mx:.3g}',anchor='e',font=('Consolas',8)); c.create_text(left-5,bottom,text=f'{mn:.3g}',anchor='e',font=('Consolas',8))
        else:
            rows,cols=m.rows,m.cols
            if rows<2 or cols<2:
                c.create_text(w/2,h/2,text='3D view requires a 2D map',fill='#777'); return
            cx=w*.52; base=h*.72; sx=min(26,(w-120)/(cols+rows*.55)); sy=sx*.42; sz=(h*.45)/span
            def p(r,col,z):return (cx+(col-r*.55)*sx,base-(col+r)*sy*.28-(z-mn)*sz)
            for r in range(rows):
                pts=[]
                for col in range(cols):x,y=p(r,col,vals[r*cols+col]); pts.extend((x,y))
                c.create_line(*pts,fill='#2f6f9f')
            for col in range(cols):
                pts=[]
                for r in range(rows):x,y=p(r,col,vals[r*cols+col]); pts.extend((x,y))
                c.create_line(*pts,fill='#7d9db3')
            if self.compare_data is not None:
                try:
                    raw_now=read_map(self.data,m); raw_other=read_map(self.compare_data,m)
                    for i,(rv,ov) in enumerate(zip(raw_now,raw_other)):
                        if rv==ov:continue
                        rr=i//cols; cc=i%cols; x,y=p(rr,cc,vals[i]); c.create_oval(x-3,y-3,x+3,y+3,fill='#d11',outline='')
                except Exception:pass


class RawFinderCanvas(ttk.Frame):
    def __init__(self,parent,app):
        super().__init__(parent); self.app=app; self.canvas=tk.Canvas(self,bg='#ffffff',highlightthickness=0); self.canvas.pack(fill='both',expand=True)
        self.canvas.bind('<Configure>',lambda e:self.redraw()); self.canvas.bind('<Button-1>',self._press); self.canvas.bind('<B1-Motion>',self._drag); self.canvas.bind('<ButtonRelease-1>',self._release); self.canvas.bind('<Button-3>',self._context)
        self.page_start=0; self.bits=16; self.step=2; self.width=16; self.rows=22; self.left=92; self.right=500; self.top=22; self.band=20; self.selection_start=None; self.selection_end=None
    def clear_selection(self):
        self.selection_start=self.selection_end=None; self.redraw(); self.app.finder_selection_changed(None)
    def selection(self):
        if self.selection_start is None or self.selection_end is None:return None
        g=linear_selection_geometry(self.selection_start,self.selection_end,self.width)
        g.update({'address':self.page_start+g['start_index']*self.step,'bits':self.bits,'signed':bool(self.app.signed_var.get()),'byte_order':'big' if self.app.endian_var.get()=='BE' else 'little'})
        return g
    def _index_at(self,e):
        x=self.canvas.canvasx(e.x); y=self.canvas.canvasy(e.y)
        if x<self.left or x>self.right or y<self.top:return None
        r=int((y-self.top)//self.band); cellw=(self.right-self.left)/max(1,self.width); c=int((x-self.left)//max(cellw,1e-6))
        if r<0 or r>=self.rows or c<0 or c>=self.width:return None
        i=r*self.width+min(c,self.width-1)
        off=self.page_start+i*self.step
        if not self.app.data or off+self.step>len(self.app.data):return None
        return i
    def _press(self,e):
        i=self._index_at(e)
        if i is None:return
        self.selection_start=self.selection_end=i; self.redraw(); self.app.finder_selection_changed(self.selection())
    def _drag(self,e):
        i=self._index_at(e)
        if i is None or self.selection_start is None:return
        self.selection_end=i; self.redraw(); self.app.finder_selection_changed(self.selection())
    def _release(self,e):
        if self.selection_start is not None:self.app.finder_selection_changed(self.selection())
    def _context(self,e):
        i=self._index_at(e)
        if i is not None and self.selection_start is None:self.selection_start=self.selection_end=i
        menu=tk.Menu(self,tearoff=0); menu.add_command(label='Create map from selection',command=self.app.create_map_from_finder_selection); menu.add_command(label='Assign selection as current map X axis',command=lambda:self.app.assign_finder_axis('x')); menu.add_command(label='Assign selection as current map Y axis',command=lambda:self.app.assign_finder_axis('y')); menu.add_command(label='Bookmark selection start',command=lambda:self.app.add_bookmark((self.selection() or {}).get('address',self.app._current_addr()))); menu.add_separator(); menu.add_command(label='Clear selection',command=self.clear_selection); menu.tk_popup(e.x_root,e.y_root)
    def _draw_selection(self):
        c=self.canvas; c.delete('finder_selection')
        if self.selection_start is None or self.selection_end is None:return
        lo=min(self.selection_start,self.selection_end); hi=max(self.selection_start,self.selection_end); cellw=(self.right-self.left)/max(1,self.width)
        for r in range(self.rows):
            r0=r*self.width; r1=r0+self.width-1; a=max(lo,r0); b=min(hi,r1)
            if a>b:continue
            ca=a-r0; cb=b-r0
            x0=self.left+ca*cellw; x1=self.left+(cb+1)*cellw; y0=self.top+r*self.band; y1=y0+self.band
            c.create_rectangle(x0,y0,x1,y1,fill='#cfe8ff',outline='#4d9bd6',stipple='gray50',tags='finder_selection')
    def redraw(self):
        c=self.canvas; c.delete('all'); data=self.app.data
        if data is None:return
        old_sig=(self.page_start,self.bits,self.step,self.width)
        self.bits=int(self.app.bits_var.get()); self.step=self.bits//8; signed=self.app.signed_var.get(); endian='big' if self.app.endian_var.get()=='BE' else 'little'; self.width=max(4,int(self.app.finder_width_var.get() or 16)); self.rows=22
        a=max(0,min(self.app._current_addr(),len(data)-self.step)); a-=a%self.step; self.page_start=a
        if old_sig!=(self.page_start,self.bits,self.step,self.width) and self.selection_start is not None:
            self.selection_start=self.selection_end=None; self.app.finder_selection_changed(None)
        total=self.width*self.rows; vals=[]
        for i in range(total):
            off=a+i*self.step
            if off+self.step>len(data):break
            vals.append(int.from_bytes(data[off:off+self.step],endian,signed=signed))
        if not vals:return
        mn=min(vals); mx=max(vals); span=mx-mn or 1; W=max(c.winfo_width(),500); H=max(c.winfo_height(),350); self.left=92; self.right=W-18; self.top=22; self.band=max(18,(H-self.top-18)/self.rows)
        c.create_text(8,5,text=f'Raw 2D Finder • {self.bits}-bit {"S" if signed else "U"} {endian.upper()} • width {self.width}',anchor='nw',font=('Segoe UI',9,'bold'),fill='#263238')
        for r in range(self.rows):
            base=self.top+r*self.band; segment=vals[r*self.width:(r+1)*self.width]
            if not segment:break
            addr=a+r*self.width*self.step; c.create_text(self.left-7,base+self.band/2,text=f'{addr:06X}',anchor='e',font=('Consolas',8),fill='#555'); c.create_line(self.left,base+self.band,self.right,base+self.band,fill='#e5e8ea')
            pts=[]
            for col,v in enumerate(segment):
                x=self.left+(self.right-self.left)*(col/max(1,self.width-1)); y=base+self.band-3-(self.band-6)*((v-mn)/span); pts.extend((x,y))
            if len(pts)>=4:c.create_line(*pts,fill='#0067b1',width=1.25)
        self._draw_selection(); c.create_text(self.right,5,text=f'page min {mn}  max {mx}',anchor='ne',font=('Consolas',8),fill='#666')

class DetachedMapWindow(tk.Toplevel):
    def __init__(self,app,m):
        super().__init__(app); self.app=app; self.m=m; self.title(f'{m.uid} — {m.name}'); self.geometry('980x650'); self.protocol('WM_DELETE_WINDOW',self.close)
        bar=ttk.Frame(self,padding=3); bar.pack(fill='x'); ttk.Label(bar,text=f'{m.uid}  0x{m.address:X}  {m.rows}×{m.cols}  {"S" if m.signed else "U"}{m.bits} {m.byte_order.upper()}',font=('Segoe UI',9,'bold')).pack(side='left')
        ttk.Button(bar,text='Focus in main',command=lambda:app.show_map(m)).pack(side='right',padx=2); ttk.Button(bar,text='Properties',command=lambda:(app.show_map(m),app.map_properties())).pack(side='right',padx=2)
        nb=ttk.Notebook(self); nb.pack(fill='both',expand=True); t1=ttk.Frame(nb); t2=ttk.Frame(nb); t3=ttk.Frame(nb); nb.add(t1,text='Table'); nb.add(t2,text='2D'); nb.add(t3,text='3D')
        self.matrix=MapMatrix(t1,on_edit=lambda idx:(app.show_map(m),app.edit_map_cell(idx))); self.matrix.pack(fill='both',expand=True); self.p2=PlotCanvas(t2,'2d'); self.p2.pack(fill='both',expand=True); self.p3=PlotCanvas(t3,'3d'); self.p3.pack(fill='both',expand=True); self.refresh()
    def refresh(self):
        if not self.winfo_exists() or self.app.data is None:return
        self.matrix.render(self.app.data,self.m,self.app.eng_var.get()=='Engineering',False); self.p2.set_map(self.app.data,self.m); self.p3.set_map(self.app.data,self.m)
    def close(self):
        try:self.app.detached_windows.remove(self)
        except ValueError:pass
        self.destroy()

class CompareWorkspace(tk.Toplevel):
    """Side-by-side map/version comparison with selective copy/revert."""
    def __init__(self,app,m=None):
        super().__init__(app); self.app=app; self.geometry('1320x820'); self.title('MarelliCal Compare Workspace'); self.protocol('WM_DELETE_WINDOW',self.destroy)
        self.source_var=tk.StringVar(value='Ori'); self.map_var=tk.StringVar(); self.summary_var=tk.StringVar(value='')
        bar=ttk.Frame(self,padding=4); bar.pack(fill='x')
        ttk.Label(bar,text='Source').pack(side='left'); self.source_combo=ttk.Combobox(bar,textvariable=self.source_var,width=18,state='readonly'); self.source_combo.pack(side='left',padx=3); self.source_combo.bind('<<ComboboxSelected>>',lambda e:self.refresh())
        ttk.Label(bar,text='Map').pack(side='left',padx=(10,2)); self.map_combo=ttk.Combobox(bar,textvariable=self.map_var,width=58,state='readonly'); self.map_combo.pack(side='left',padx=3,fill='x',expand=True); self.map_combo.bind('<<ComboboxSelected>>',lambda e:self.refresh())
        ttk.Button(bar,text='Select all changed',command=self.select_changed).pack(side='left',padx=2); ttk.Button(bar,text='Copy source → current',command=self.copy_selected).pack(side='left',padx=2); ttk.Button(bar,text='Revert selected → Ori',command=self.revert_selected).pack(side='left',padx=2)
        ttk.Label(self,textvariable=self.summary_var,padding=(6,2)).pack(fill='x')
        self.nb=ttk.Notebook(self); self.nb.pack(fill='both',expand=True)
        self.table_tab=ttk.Frame(self.nb); self.p2_tab=ttk.Frame(self.nb); self.p3_tab=ttk.Frame(self.nb); self.nb.add(self.table_tab,text='Side-by-side Table'); self.nb.add(self.p2_tab,text='Side-by-side 2D'); self.nb.add(self.p3_tab,text='Side-by-side 3D')
        self.left_table=MapMatrix(self.table_tab); self.right_table=MapMatrix(self.table_tab)
        pan=ttk.Panedwindow(self.table_tab,orient='horizontal'); pan.pack(fill='both',expand=True); lf=ttk.LabelFrame(pan,text='Source'); rf=ttk.LabelFrame(pan,text='Current working version'); pan.add(lf,weight=1); pan.add(rf,weight=1); self.left_table=MapMatrix(lf); self.left_table.pack(fill='both',expand=True); self.right_table=MapMatrix(rf); self.right_table.pack(fill='both',expand=True)
        pan2=ttk.Panedwindow(self.p2_tab,orient='horizontal'); pan2.pack(fill='both',expand=True); l2=ttk.LabelFrame(pan2,text='Source'); r2=ttk.LabelFrame(pan2,text='Current'); pan2.add(l2,weight=1); pan2.add(r2,weight=1); self.left2=PlotCanvas(l2,'2d'); self.right2=PlotCanvas(r2,'2d'); self.left2.pack(fill='both',expand=True); self.right2.pack(fill='both',expand=True)
        pan3=ttk.Panedwindow(self.p3_tab,orient='horizontal'); pan3.pack(fill='both',expand=True); l3=ttk.LabelFrame(pan3,text='Source'); r3=ttk.LabelFrame(pan3,text='Current'); pan3.add(l3,weight=1); pan3.add(r3,weight=1); self.left3=PlotCanvas(l3,'3d'); self.right3=PlotCanvas(r3,'3d'); self.left3.pack(fill='both',expand=True); self.right3.pack(fill='both',expand=True)
        self.reload_options(m)
    def reload_options(self,m=None):
        p=self.app.project
        if not p:return
        sources=['Ori']+[x for x in p.versions.keys() if x!=p.current_version]
        if self.app.compare is not None and len(self.app.compare)==len(p.working):sources.append('Compare BIN')
        self.source_combo['values']=sources
        if self.source_var.get() not in sources:self.source_var.set(sources[0])
        self.map_lookup={f'{x.uid} — {x.name}':x for x in self.app.maps}; self.map_combo['values']=list(self.map_lookup)
        target=m or self.app.current_map or (self.app.maps[0] if self.app.maps else None)
        if target:
            key=next((k for k,v in self.map_lookup.items() if v.uid==target.uid),None)
            if key:self.map_var.set(key)
        self.refresh()
    def map(self):return self.map_lookup.get(self.map_var.get())
    def source_data(self):
        if self.source_var.get()=='Compare BIN':return bytearray(self.app.compare)
        return self.app.project.version_data(self.source_var.get())
    def refresh(self):
        if not self.app.project:return
        m=self.map();
        if not m:return
        try:src=self.source_data()
        except Exception as e:self.summary_var.set(str(e));return
        cur=self.app.data; changed=[i for i,(a,b) in enumerate(zip(read_map(cur,m),read_map(src,m))) if a!=b]
        self.left_table.render(src,m,self.app.eng_var.get()=='Engineering',False,compare_data=cur); self.right_table.render(cur,m,self.app.eng_var.get()=='Engineering',False,compare_data=src)
        self.left2.set_map(src,m,compare_data=cur); self.right2.set_map(cur,m,compare_data=src); self.left3.set_map(src,m,compare_data=cur); self.right3.set_map(cur,m,compare_data=src)
        self.summary_var.set(f'{m.uid} • {self.source_var.get()} vs {self.app.project.current_version} • {len(changed)}/{m.count} changed cells • yellow/red markers = differences')
    def select_changed(self):
        m=self.map();
        if not m:return
        src=self.source_data(); cur=self.app.data; idx=[i for i,(a,b) in enumerate(zip(read_map(cur,m),read_map(src,m))) if a!=b]; self.right_table.set_selected(idx); self.left_table.set_selected(idx)
    def _selected(self):
        idx=self.right_table.selected_indices()
        if not idx:messagebox.showinfo('Compare Workspace','Select cells in the Current table, or use Select all changed.',parent=self)
        return idx
    def copy_selected(self):
        m=self.map(); idx=self._selected()
        if not m or not idx:return
        srcvals=read_map(self.source_data(),m); self.app.apply_map_values_for(m,{i:srcvals[i] for i in idx},f'{m.uid} copy {self.source_var.get()} → current ({len(idx)} cells)'); self.refresh()
    def revert_selected(self):
        m=self.map(); idx=self._selected()
        if not m or not idx:return
        vals=read_map(self.app.original,m); self.app.apply_map_values_for(m,{i:vals[i] for i in idx},f'{m.uid} revert selected to Ori ({len(idx)} cells)'); self.refresh()

class ClassicApp(tk.Tk):
    def __init__(self):
        super().__init__(); self.title(APP_TITLE); self.geometry('1540x940'); self.minsize(1120,700)
        self.project=None; self.compare=None; self.maps=native_rev15_catalog(); self.native_maps={m.uid:m for m in self.maps}; self.current_map=None; self.tree_kind={}; self.map_iids={}; self.candidates=[]; self.map_candidates=[]; self.transpose=False; self.detached_windows=[]; self.compare_windows=[]
        self.bits_var=tk.StringVar(value='16'); self.signed_var=tk.BooleanVar(value=False); self.radix_var=tk.StringVar(value='DEC'); self.endian_var=tk.StringVar(value='BE'); self.eng_var=tk.StringVar(value='Engineering'); self.addr_var=tk.StringVar(value='0x1F0000'); self.finder_width_var=tk.StringVar(value='16'); self.version_var=tk.StringVar(value='Working'); self.search_var=tk.StringVar(); self.finder_sel_var=tk.StringVar(value='No raw selection')
        self._style(); self._menu(); self._ui(); self._bindings(); self._rebuild_tree(); self._status('Open a 2 MiB MM8GMC BIN or a MarelliCal project.')
    @property
    def data(self):return self.project.working if self.project else None
    @property
    def original(self):return self.project.original if self.project else None
    def _style(self):
        st=ttk.Style(self); 
        try:st.theme_use('vista')
        except:pass
        st.configure('Tool.TButton',padding=(6,3)); st.configure('Status.TLabel',relief='sunken',padding=(5,2)); st.configure('Treeview',rowheight=22)
    def _menu(self):
        m=tk.Menu(self); self.config(menu=m)
        f=tk.Menu(m,tearoff=0); m.add_cascade(label='File',menu=f); f.add_command(label='New project from BIN…',accelerator='Ctrl+O',command=self.open_bin); f.add_command(label='Open project…',accelerator='Ctrl+Shift+O',command=self.open_project); f.add_command(label='Open compare BIN…',command=self.open_compare); f.add_command(label='Import XDF…',command=self.load_xdf); f.add_command(label='Import ASAP2/A2L definitions…',command=self.load_a2l_definitions); f.add_separator(); f.add_command(label='Save project',accelerator='Ctrl+S',command=self.save_project); f.add_command(label='Save project as…',command=lambda:self.save_project(True)); f.add_command(label='Export current BIN…',accelerator='Ctrl+E',command=self.export_bin); f.add_separator(); f.add_command(label='Exit',command=self.destroy)
        e=tk.Menu(m,tearoff=0); m.add_cascade(label='Edit',menu=e); e.add_command(label='Undo',accelerator='Ctrl+Z',command=self.undo); e.add_command(label='Redo',accelerator='Ctrl+Y',command=self.redo); e.add_separator(); e.add_command(label='Set selected raw…',command=lambda:self.bulk_edit('set')); e.add_command(label='Add raw…',command=lambda:self.bulk_edit('add')); e.add_command(label='Change by percent…',command=lambda:self.bulk_edit('percent')); e.add_command(label='Multiply…',command=lambda:self.bulk_edit('multiply'))
        v=tk.Menu(m,tearoff=0); m.add_cascade(label='View',menu=v); 
        for label,idx in [('Data / Hexdump',0),('2D Finder',1),('Map table',2),('2D Map',3),('3D Map',4),('Differences',5)]:v.add_command(label=label,command=lambda i=idx:self.nb.select(i))
        v.add_separator(); v.add_command(label='Transpose map display',command=self.toggle_transpose)
        p=tk.Menu(m,tearoff=0); m.add_cascade(label='Project',menu=p); p.add_command(label='Properties…',command=self.project_properties); p.add_command(label='New version…',command=self.new_version); p.add_command(label='Save version snapshot',command=self.save_version); p.add_command(label='Delete current version',command=self.delete_version); p.add_separator(); p.add_command(label='Add bookmark at current address…',command=self.add_bookmark)
        mp=tk.Menu(m,tearoff=0); m.add_cascade(label='Map',menu=mp); mp.add_command(label='Properties…',command=self.map_properties); mp.add_command(label='Create map at current address…',command=self.create_map); mp.add_command(label='Create map from 2D Finder selection…',command=self.create_map_from_finder_selection); mp.add_command(label='Assign Finder selection as X axis',command=lambda:self.assign_finder_axis('x')); mp.add_command(label='Assign Finder selection as Y axis',command=lambda:self.assign_finder_axis('y')); mp.add_command(label='Open detached map window',command=self.detach_current_map); mp.add_separator(); mp.add_command(label='Find exact / similar parallel maps',command=self.find_parallel); mp.add_command(label='Find monotonic axis candidates',command=self.scan_axes); mp.add_command(label='Scan likely map patterns',command=self.scan_maps); mp.add_command(label='Open comparison workspace',command=self.open_compare_workspace); mp.add_command(label='Transpose display',command=self.toggle_transpose)
        t=tk.Menu(m,tearoff=0); m.add_cascade(label='Tools',menu=t); t.add_command(label='Verify checksum',command=self.verify_checksum); t.add_command(label='Correct checksum',command=self.correct_checksum); t.add_command(label='Mask Rear O2 + Catalyst DTCs',command=self.mask_dtc); t.add_separator(); t.add_command(label='Compare current vs Ori',command=self.refresh_differences); t.add_command(label='Open side-by-side comparison workspace',command=self.open_compare_workspace); t.add_command(label='Scan likely map patterns',command=self.scan_maps); t.add_command(label='Reload native REV15 54-map catalog',command=self.reload_native)
        h=tk.Menu(m,tearoff=0); m.add_cascade(label='Help',menu=h); h.add_command(label='Expert Desktop workflow',command=self.show_workflow); h.add_command(label='About',command=lambda:messagebox.showinfo('About',APP_TITLE+'\nMM8GMC native REV15 / 54-map workspace'))
    def _toolbar_button(self,parent,text,cmd):ttk.Button(parent,text=text,style='Tool.TButton',command=cmd).pack(side='left',padx=1)
    def _ui(self):
        tb=ttk.Frame(self,padding=(4,3)); tb.pack(fill='x');
        for txt,cmd in [('Open',self.open_bin),('Project',self.open_project),('Save',self.save_project),('Export',self.export_bin),('Undo',self.undo),('Redo',self.redo)]:self._toolbar_button(tb,txt,cmd)
        ttk.Separator(tb,orient='vertical').pack(side='left',fill='y',padx=5)
        for txt,i in [('Hex',0),('Finder',1),('Text',2),('2D',3),('3D',4),('Diff',5)]:self._toolbar_button(tb,txt,lambda j=i:self.nb.select(j))
        ttk.Separator(tb,orient='vertical').pack(side='left',fill='y',padx=5)
        ttk.Label(tb,text='Data').pack(side='left'); cb=ttk.Combobox(tb,textvariable=self.bits_var,values=('8','16','32'),width=4,state='readonly'); cb.pack(side='left'); cb.bind('<<ComboboxSelected>>',lambda e:self.refresh_data_view())
        ttk.Checkbutton(tb,text='Signed',variable=self.signed_var,command=self.refresh_data_view).pack(side='left')
        for var,vals,w in [(self.radix_var,('DEC','HEX'),5),(self.endian_var,('BE','LE'),4)]:
            c=ttk.Combobox(tb,textvariable=var,values=vals,width=w,state='readonly'); c.pack(side='left'); c.bind('<<ComboboxSelected>>',lambda e:self.refresh_data_view())
        ttk.Label(tb,text='Address').pack(side='left',padx=(8,2)); ttk.Entry(tb,textvariable=self.addr_var,width=12).pack(side='left'); self._toolbar_button(tb,'Go',self.goto_address)
        ttk.Label(tb,text='Version').pack(side='left',padx=(10,2)); self.version_combo=ttk.Combobox(tb,textvariable=self.version_var,width=15,state='readonly'); self.version_combo.pack(side='left'); self.version_combo.bind('<<ComboboxSelected>>',self.switch_version)
        self.target_lbl=ttk.Label(tb,text='No BIN'); self.target_lbl.pack(side='right',padx=6)

        main=ttk.Panedwindow(self,orient='horizontal'); main.pack(fill='both',expand=True,padx=3,pady=2); left=ttk.Frame(main,width=360); center=ttk.Frame(main); right=ttk.Frame(main,width=315); main.add(left,weight=1); main.add(center,weight=5); main.add(right,weight=1)
        ttk.Label(left,text='Project',font=('Segoe UI',10,'bold')).pack(anchor='w',padx=5,pady=(5,2)); search=ttk.Entry(left,textvariable=self.search_var); search.pack(fill='x',padx=5); search.bind('<KeyRelease>',lambda e:self._rebuild_tree())
        self.tree=ttk.Treeview(left,columns=('addr','size','delta'),show='tree headings'); self.tree.heading('#0',text='Object'); self.tree.heading('addr',text='Address'); self.tree.heading('size',text='Size'); self.tree.heading('delta',text='Δ'); self.tree.column('#0',width=235); self.tree.column('addr',width=82); self.tree.column('size',width=58); self.tree.column('delta',width=28,anchor='center'); self.tree.pack(fill='both',expand=True,padx=5,pady=4); self.tree.bind('<<TreeviewSelect>>',self.tree_select); self.tree.bind('<Double-1>',self.tree_double); self.tree.bind('<Button-3>',self.tree_context)

        self.nb=ttk.Notebook(center); self.nb.pack(fill='both',expand=True)
        self.data_tab=ttk.Frame(self.nb); self.finder_tab=ttk.Frame(self.nb); self.map_tab=ttk.Frame(self.nb); self.plot2_tab=ttk.Frame(self.nb); self.plot3_tab=ttk.Frame(self.nb); self.diff_tab=ttk.Frame(self.nb)
        for frame,title in [(self.data_tab,'Data / Hexdump'),(self.finder_tab,'2D Finder'),(self.map_tab,'Map / Text'),(self.plot2_tab,'2D Map'),(self.plot3_tab,'3D Map'),(self.diff_tab,'Differences')]:self.nb.add(frame,text=title)
        dbar=ttk.Frame(self.data_tab); dbar.pack(fill='x'); ttk.Button(dbar,text='Edit value @ address',command=self.edit_data_value).pack(side='left',padx=2,pady=2); ttk.Button(dbar,text='Bookmark',command=self.add_bookmark).pack(side='left'); ttk.Button(dbar,text='Create map here',command=self.create_map).pack(side='left'); ttk.Button(dbar,text='Scan axes',command=self.scan_axes).pack(side='left')
        self.data_text=tk.Text(self.data_tab,font=('Consolas',10),wrap='none',undo=False); dx=ttk.Scrollbar(self.data_tab,orient='horizontal',command=self.data_text.xview); dy=ttk.Scrollbar(self.data_tab,orient='vertical',command=self.data_text.yview); self.data_text.configure(xscrollcommand=dx.set,yscrollcommand=dy.set); self.data_text.pack(fill='both',expand=True); dx.pack(fill='x');
        fbar=ttk.Frame(self.finder_tab); fbar.pack(fill='x'); ttk.Label(fbar,text='Row width').pack(side='left',padx=(4,2)); fw=ttk.Spinbox(fbar,from_=4,to=64,textvariable=self.finder_width_var,width=5,command=lambda:self.raw_finder.redraw()); fw.pack(side='left'); fw.bind('<Return>',lambda e:self.raw_finder.redraw()); ttk.Button(fbar,text='Width −',command=lambda:self.change_finder_width(-1)).pack(side='left',padx=2); ttk.Button(fbar,text='Width +',command=lambda:self.change_finder_width(1)).pack(side='left'); ttk.Button(fbar,text='← Page',command=lambda:self.move_finder_page(-1)).pack(side='left',padx=(10,2)); ttk.Button(fbar,text='Page →',command=lambda:self.move_finder_page(1)).pack(side='left'); ttk.Button(fbar,text='Create map here',command=self.create_map).pack(side='left',padx=(10,2)); ttk.Button(fbar,text='Create map from selection',command=self.create_map_from_finder_selection).pack(side='left',padx=2); ttk.Button(fbar,text='Set X axis',command=lambda:self.assign_finder_axis('x')).pack(side='left',padx=2); ttk.Button(fbar,text='Set Y axis',command=lambda:self.assign_finder_axis('y')).pack(side='left',padx=2); ttk.Label(fbar,textvariable=self.finder_sel_var).pack(side='right',padx=8); self.raw_finder=RawFinderCanvas(self.finder_tab,self); self.raw_finder.pack(fill='both',expand=True)
        mbar=ttk.Frame(self.map_tab); mbar.pack(fill='x');
        for txt,cmd in [('Set',lambda:self.bulk_edit('set')),('+Raw',lambda:self.bulk_edit('add')),('%',lambda:self.bulk_edit('percent')),('×',lambda:self.bulk_edit('multiply')),('Properties',self.map_properties),('Detach',self.detach_current_map),('Parallel/Similar',self.find_parallel),('Compare',self.open_compare_workspace),('Transpose',self.toggle_transpose)]:ttk.Button(mbar,text=txt,command=cmd).pack(side='left',padx=1,pady=2)
        ttk.Label(mbar,text='Display').pack(side='left',padx=(10,2)); eng=ttk.Combobox(mbar,textvariable=self.eng_var,values=('Engineering','Raw'),state='readonly',width=12); eng.pack(side='left'); eng.bind('<<ComboboxSelected>>',lambda e:self.refresh_map())
        self.matrix=MapMatrix(self.map_tab,on_edit=self.edit_map_cell); self.matrix.pack(fill='both',expand=True)
        self.plot2=PlotCanvas(self.plot2_tab,'2d'); self.plot2.pack(fill='both',expand=True); self.plot3=PlotCanvas(self.plot3_tab,'3d'); self.plot3.pack(fill='both',expand=True)
        self.diff_tree=ttk.Treeview(self.diff_tab,columns=('cells','bytes','address'),show='tree headings'); self.diff_tree.heading('#0',text='Map / raw range'); self.diff_tree.heading('cells',text='Changed cells'); self.diff_tree.heading('bytes',text='Changed bytes'); self.diff_tree.heading('address',text='Address'); self.diff_tree.column('#0',width=520); self.diff_tree.pack(fill='both',expand=True); self.diff_tree.bind('<Double-1>',self.diff_double)

        ttk.Label(right,text='Properties / Inspector',font=('Segoe UI',10,'bold')).pack(anchor='w',padx=5,pady=(5,2)); self.props=tk.Text(right,width=44,wrap='word',font=('Segoe UI',9)); self.props.pack(fill='both',expand=True,padx=5,pady=4)
        self.status_var=tk.StringVar(); self.addr_status=tk.StringVar(value='Addr —'); self.sel_status=tk.StringVar(value='Selection —'); sb=ttk.Frame(self); sb.pack(fill='x',side='bottom'); ttk.Label(sb,textvariable=self.status_var,style='Status.TLabel',anchor='w').pack(side='left',fill='x',expand=True); ttk.Label(sb,textvariable=self.addr_status,style='Status.TLabel').pack(side='left'); ttk.Label(sb,textvariable=self.sel_status,style='Status.TLabel').pack(side='left')
    def _bindings(self):
        self.bind('<Control-o>',lambda e:self.open_bin()); self.bind('<Control-O>',lambda e:self.open_project()); self.bind('<Control-s>',lambda e:self.save_project()); self.bind('<Control-e>',lambda e:self.export_bin()); self.bind('<Control-z>',lambda e:self.undo()); self.bind('<Control-y>',lambda e:self.redo()); self.bind('<F5>',lambda e:self.refresh_all()); self.bind('<Control-m>',lambda e:self.create_map_from_finder_selection() if self.nb.select()==str(self.finder_tab) else self.create_map()); self.bind('<KeyPress-w>',lambda e:self._finder_key_width(1)); self.bind('<KeyPress-W>',lambda e:self._finder_key_width(-1))
    def _status(self,s):self.status_var.set(s)
    def _current_addr(self):
        try:return int(self.addr_var.get(),0)
        except:return 0
    def _update_target(self):
        if not self.project:self.target_lbl.config(text='No BIN'); return
        ok=strict_target(self.data); ck=checksum_status(self.data)[0]; self.target_lbl.config(text=f'{"MM8GMC MATCH" if ok else "TARGET MISMATCH"} | CK {"OK" if ck else "BAD"} | {self.project.current_version}')
    def _version_values(self):return ['Ori']+list(self.project.versions.keys()) if self.project else ['Working']
    def _update_version_combo(self):
        vals=self._version_values(); self.version_combo['values']=vals; self.version_var.set(self.project.current_version if self.project else 'Working')
    def open_bin(self):
        p=filedialog.askopenfilename(filetypes=[('BIN/ROM','*.bin *.Bin *.rom'),('All files','*.*')]);
        if not p:return
        b=Path(p).read_bytes(); self.project=ProjectModel(b,source_path=Path(p),name=Path(p).stem); self.maps=native_rev15_catalog(); self.compare=None; self.candidates=[]; self.map_candidates=[]; self.current_map=None; self._apply_project_customizations(); self._update_version_combo(); self.addr_var.set('0x1F0000'); self.refresh_all(); self._status(f'Project created from {Path(p).name} • native maps {len(self.maps)}')
    def open_project(self):
        p=filedialog.askopenfilename(filetypes=[('MarelliCal project','*.mcalproj'),('JSON','*.json'),('All','*.*')]);
        if not p:return
        try:self.project=ProjectModel.load(Path(p))
        except FileNotFoundError:
            src=filedialog.askopenfilename(title='Locate the original BIN for this project',filetypes=[('BIN','*.bin *.Bin'),('All','*.*')]);
            if not src:return
            try:self.project=ProjectModel.load(Path(p),Path(src))
            except Exception as e:messagebox.showerror('Project',str(e));return
        except Exception as e:messagebox.showerror('Project',str(e));return
        self.maps=native_rev15_catalog(); self._apply_project_customizations(); self._update_version_combo(); self.refresh_all(); self._status(f'Opened project {Path(p).name}')
    def _apply_project_customizations(self):
        if not self.project:return
        for d in self.project.custom_maps:
            try:self.maps.append(map_from_dict(d))
            except:pass
        by={m.uid:m for m in self.maps}
        for uid,o in self.project.property_overrides.items():
            m=by.get(uid)
            if not m:continue
            for k,v in o.items():
                if k in ('x','y') and isinstance(v,dict): setattr(m,k,axis_from_dict(v))
                elif hasattr(m,k):setattr(m,k,v)
    def save_project(self,as_new=False):
        if not self.project:return
        p=self.project.project_path
        if as_new or not p:
            fn=filedialog.asksaveasfilename(defaultextension='.mcalproj',filetypes=[('MarelliCal project','*.mcalproj')],initialfile=self.project.name+'.mcalproj');
            if not fn:return
            p=Path(fn)
        try:self.project.save(p); self._status(f'Project saved: {p.name}')
        except Exception as e:messagebox.showerror('Save project',str(e))
    def export_bin(self):
        if not self.project:return
        out=bytes(self.data)
        if strict_target(out) and not checksum_status(out)[0]:
            ans=messagebox.askyesnocancel('Checksum before export', 'The current MM8GMC checksum is invalid.\n\nYes = correct checksum in the working version before export\nNo = export unchanged (expert/raw)\nCancel = stop export')
            if ans is None:return
            if ans:
                try:
                    corrected=correct_checksum(out); self.project.replace_working('Correct checksum before export',corrected); out=bytes(self.data); self.refresh_all()
                except Exception as e:messagebox.showerror('Checksum',str(e));return
        fn=filedialog.asksaveasfilename(defaultextension='.bin',filetypes=[('BIN','*.bin'),('All','*.*')],initialfile=f'{self.project.name}_{self.project.current_version}.bin');
        if fn:Path(fn).write_bytes(out); self._status(f'Exported {Path(fn).name}')
    def open_compare(self):
        p=filedialog.askopenfilename(filetypes=[('BIN','*.bin *.Bin'),('All','*.*')]);
        if p:self.compare=Path(p).read_bytes(); self.refresh_differences(); self.nb.select(self.diff_tab); self._status(f'Compare file: {Path(p).name}')
    def load_xdf(self):
        p=filedialog.askopenfilename(filetypes=[('XDF','*.xdf'),('XML','*.xml'),('All','*.*')]);
        if not p:return
        try:self.maps=load_xdf(p); self._rebuild_tree(); self._status(f'Loaded XDF {Path(p).name}: {len(self.maps)} maps')
        except Exception as e:messagebox.showerror('XDF',str(e))
    def load_a2l_definitions(self):
        if not self.project:
            messagebox.showinfo('A2L import','Open a BIN/project first so imported addresses can be range-checked.'); return
        p=filedialog.askopenfilename(filetypes=[('ASAP2/A2L','*.a2l *.A2L'),('Text definitions','*.txt *.asc'),('All','*.*')])
        if not p:return
        try:res=load_a2l(p)
        except Exception as e:messagebox.showerror('A2L import',str(e));return
        existing={m.uid for m in self.maps}; accepted=[]; rejected=[]
        for m in res.maps:
            if m.address<0 or m.address+m.byte_len>len(self.data):
                rejected.append(f'{m.name}: range 0x{m.address:X}+{m.byte_len} exceeds image'); continue
            base=m.uid; n=2
            while m.uid in existing:m.uid=f'{base}_{n}';n+=1
            existing.add(m.uid); self.maps.append(m); self.project.custom_maps.append(map_to_dict(m)); accepted.append(m)
        self._rebuild_tree(); warnings=list(res.warnings)+rejected
        detail='\n'.join(warnings[:12]); more=f'\n… {len(warnings)-12} more' if len(warnings)>12 else ''
        msg=f'Imported {len(accepted)} CHARACTERISTIC definitions from {Path(p).name}.\n\nImported objects are review-required when datatype/geometry could not be fully resolved.'
        if warnings: msg+=f'\n\nWarnings:\n{detail}{more}'
        messagebox.showinfo('A2L import',msg); self._status(f'A2L import: {len(accepted)} maps added, {len(warnings)} review warning(s)')

    def reload_native(self):self.maps=native_rev15_catalog(); self._apply_project_customizations(); self._rebuild_tree(); self._status(f'Native REV15 catalog: {len(self.maps)} maps')
    def refresh_all(self):self._update_target(); self._rebuild_tree(); self.refresh_data_view(); self.refresh_map(); self.refresh_differences()
    def _rebuild_tree(self):
        self.tree.delete(*self.tree.get_children()); self.tree_kind={}; self.map_iids={}; q=self.search_var.get().strip().lower()
        root=self.tree.insert('', 'end', text=self.project.name if self.project else 'No project',open=True); self.tree_kind[root]=('project',None)
        versions=self.tree.insert(root,'end',text='Versions',open=True); self.tree_kind[versions]=('folder',None)
        if self.project:
            for name in self._version_values():
                mark='● ' if name==self.project.current_version else ''; iid=self.tree.insert(versions,'end',text=mark+name); self.tree_kind[iid]=('version',name)
        mapsroot=self.tree.insert(root,'end',text=f'Maps ({len(self.maps)})',open=True); self.tree_kind[mapsroot]=('folder',None); cats={}
        for m in self.maps:
            if q and q not in (m.uid+' '+m.name+' '+m.category+' '+m.units).lower():continue
            if m.category not in cats:cats[m.category]=self.tree.insert(mapsroot,'end',text=m.category,open=True); self.tree_kind[cats[m.category]]=('folder',None)
            delta=''
            if self.project and m.address+m.byte_len<=len(self.data):delta='*' if self.data[m.address:m.address+m.byte_len]!=self.original[m.address:m.address+m.byte_len] else ''
            iid=self.tree.insert(cats[m.category],'end',text=f'{m.uid}  {m.name}',values=(f'0x{m.address:X}',f'{m.rows}×{m.cols}',delta)); self.tree_kind[iid]=('map',m); self.map_iids[m.uid]=iid
        candroot=self.tree.insert(root,'end',text=f'Potential / Axis candidates ({len(self.candidates)})',open=False); self.tree_kind[candroot]=('folder',None)
        for x in self.candidates[:250]:
            iid=self.tree.insert(candroot,'end',text=f'Axis {x.direction} • {x.count} words • {x.minimum}..{x.maximum}',values=(f'0x{x.address:X}',f'{x.count}×1','')); self.tree_kind[iid]=('candidate',x)
        mapcandroot=self.tree.insert(root,'end',text=f'Potential / Map candidates ({len(self.map_candidates)})',open=False); self.tree_kind[mapcandroot]=('folder',None)
        for x in self.map_candidates[:200]:
            iid=self.tree.insert(mapcandroot,'end',text=f'Likely {x.rows}×{x.cols} • score {x.score:.1f}',values=(f'0x{x.address:X}',f'{x.rows}×{x.cols}','?')); self.tree_kind[iid]=('mapcandidate',x)
        bmroot=self.tree.insert(root,'end',text=f'Bookmarks ({len(self.project.bookmarks) if self.project else 0})',open=False); self.tree_kind[bmroot]=('folder',None)
        if self.project:
            for name,a in self.project.bookmarks.items():
                iid=self.tree.insert(bmroot,'end',text=name,values=(f'0x{a:X}','','')); self.tree_kind[iid]=('bookmark',(name,a))
    def tree_select(self,e=None):
        s=self.tree.selection();
        if not s:return
        kind,obj=self.tree_kind.get(s[0],(None,None))
        if kind=='map':self.show_map(obj)
        elif kind=='candidate':self._inspect_candidate(obj)
        elif kind=='mapcandidate':self._inspect_map_candidate(obj)
        elif kind=='bookmark':self.props.delete('1.0','end'); self.props.insert('end',f'Bookmark\n{obj[0]}\n0x{obj[1]:X}')
        elif kind=='version':self.props.delete('1.0','end'); self.props.insert('end',f'Version: {obj}\nDouble-click to switch.')
    def tree_double(self,e=None):
        s=self.tree.selection();
        if not s:return
        kind,obj=self.tree_kind.get(s[0],(None,None))
        if kind=='map':self.show_map(obj);self.nb.select(self.map_tab)
        elif kind=='version':self.version_var.set(obj);self.switch_version()
        elif kind=='candidate':self.goto(obj.address)
        elif kind=='mapcandidate':self.goto(obj.address)
        elif kind=='bookmark':self.goto(obj[1])
    def tree_context(self,e):
        iid=self.tree.identify_row(e.y); 
        if not iid:return
        self.tree.selection_set(iid); kind,obj=self.tree_kind.get(iid,(None,None)); menu=tk.Menu(self,tearoff=0)
        if kind=='map':menu.add_command(label='Open map',command=lambda:self.show_map(obj)); menu.add_command(label='Open detached window',command=lambda:(self.show_map(obj),self.detach_current_map())); menu.add_command(label='Properties…',command=self.map_properties); menu.add_command(label='Find parallel maps',command=self.find_parallel); menu.add_command(label='Bookmark map address',command=lambda:self.add_bookmark(obj.address,obj.name))
        elif kind=='candidate':menu.add_command(label='Go to address',command=lambda:self.goto(obj.address)); menu.add_command(label='Create map here…',command=lambda:self.create_map(obj.address,obj.count,1))
        elif kind=='mapcandidate':menu.add_command(label='Go to address',command=lambda:self.goto(obj.address)); menu.add_command(label='Create candidate map…',command=lambda:self.create_map(obj.address,obj.cols,obj.rows,bits=obj.bits,signed=obj.signed,byte_order='big',source_note='Structural map scanner candidate'))
        elif kind=='bookmark':menu.add_command(label='Go to address',command=lambda:self.goto(obj[1])); menu.add_command(label='Delete bookmark',command=lambda:self.delete_bookmark(obj[0]))
        if menu.index('end') is not None:menu.tk_popup(e.x_root,e.y_root)
    def show_map(self,m):
        self.current_map=m; self.addr_var.set(f'0x{m.address:X}'); self._inspect_map(m); self.refresh_map(); self.refresh_data_view(); self.plot2.set_map(self.data,m); self.plot3.set_map(self.data,m); self.addr_status.set(f'Addr 0x{m.address:X}'); self.nb.select(self.map_tab)
    def _inspect_map(self,m):
        self.props.delete('1.0','end'); self.props.insert('end',f'{m.uid}  {m.name}\n\nCategory: {m.category}\nAddress: 0x{m.address:X}\nGeometry: {m.rows} × {m.cols}\nType: {"S" if m.signed else "U"}{m.bits} {m.byte_order.upper()}\nUnits: {m.units}\nEquation: {m.equation}\nPolicy: {m.editable_policy}\nConfidence: {m.confidence}\nSource: {m.source}\n\nX axis: {m.x.units} @ {"labels" if m.x.address is None else hex(m.x.address)}\nY axis: {m.y.units} @ {"labels" if m.y.address is None else hex(m.y.address)}\n\n{m.description}')
    def _inspect_candidate(self,x):self.props.delete('1.0','end'); self.props.insert('end',f'Monotonic axis candidate\n\nAddress: 0x{x.address:X}\nCount: {x.count}\nDirection: {x.direction}\nRange: {x.minimum} .. {x.maximum}\nScore: {x.score:.2f}\n\nCandidate detection is structural only; it does not assign ECU semantics.')
    def refresh_map(self):
        if not self.project or not self.current_map:return
        self.matrix.render(self.data,self.current_map,self.eng_var.get()=='Engineering',self.transpose); self.plot2.set_map(self.data,self.current_map); self.plot3.set_map(self.data,self.current_map); [w.refresh() for w in list(self.detached_windows) if w.winfo_exists()]; [w.refresh() for w in list(self.compare_windows) if w.winfo_exists()]
    def goto(self,a):self.addr_var.set(f'0x{int(a):X}');self.refresh_data_view();self.nb.select(self.data_tab)
    def goto_address(self):self.goto(self._current_addr())
    def refresh_data_view(self):
        if not self.project:return
        data=self.data; bits=int(self.bits_var.get()); step=bits//8; signed=self.signed_var.get(); endian='big' if self.endian_var.get()=='BE' else 'little'; radix=self.radix_var.get(); a=max(0,min(self._current_addr(),len(data)-1)); a-=a%step; rows=48; per=16//step; start=a-(a%(per*step)); lines=[]
        for r in range(rows):
            off=start+r*per*step
            if off>=len(data):break
            vals=[]
            for i in range(per):
                p=off+i*step
                if p+step>len(data):break
                v=int.from_bytes(data[p:p+step],endian,signed=signed)
                if radix=='HEX':
                    mask=(1<<bits)-1; vals.append(f'{v&mask:0{bits//4}X}')
                else: vals.append(f'{v:>{11 if bits==32 else 7}}')
            ascii_txt=''.join(chr(x) if 32<=x<127 else '.' for x in data[off:min(off+16,len(data))])
            lines.append(f'{off:08X}  '+' '.join(vals).ljust(70)+f' |{ascii_txt}|')
        self.data_text.delete('1.0','end'); self.data_text.insert('end','\n'.join(lines)); self.addr_status.set(f'Addr 0x{a:X} • {bits}-bit {"S" if signed else "U"} {endian.upper()} {radix}')
        if hasattr(self,'raw_finder'): self.raw_finder.redraw()
    def _finder_key_width(self,delta):
        if hasattr(self,'nb') and self.nb.select()==str(self.finder_tab): self.change_finder_width(delta)
    def change_finder_width(self,delta):
        try:w=int(self.finder_width_var.get())
        except:w=16
        self.finder_width_var.set(str(max(4,min(64,w+delta)))); self.raw_finder.redraw()
    def move_finder_page(self,direction):
        bits=int(self.bits_var.get()); step=bits//8
        try:w=int(self.finder_width_var.get())
        except:w=16
        self.goto(max(0,self._current_addr()+direction*w*22*step)); self.nb.select(self.finder_tab)
    def finder_selection_changed(self,sel):
        if not sel:self.finder_sel_var.set('No raw selection');self.sel_status.set('Selection —');return
        end=sel['address']+(sel['count']*(sel['bits']//8))-1
        shape=f"{sel['rows']}×{sel['cols']}" if sel.get('clean_rect') else f"1×{sel['count']} fallback"
        self.finder_sel_var.set(f"0x{sel['address']:X}..0x{end:X} • {shape} • {sel['count']} values")
        self.addr_status.set(self.finder_sel_var.get()); self.sel_status.set(f"{sel['count']} values selected")
    def create_map_from_finder_selection(self):
        if not self.project:return
        sel=self.raw_finder.selection() if hasattr(self,'raw_finder') else None
        if not sel:messagebox.showinfo('2D Finder','Drag across the raw 2D Finder first, then create a map from that selection.');return
        if not sel.get('clean_rect'):
            messagebox.showinfo('Selection geometry','This continuous byte span does not align to complete Finder rows. MarelliCal will prefill it as a 1×N contiguous map rather than inventing a row stride. You can change geometry manually after validating the structure.')
        self.create_map(sel['address'],sel['cols'],sel['rows'],bits=sel['bits'],signed=sel['signed'],byte_order=sel['byte_order'],source_note='2D Finder selection')
    def _store_map_override(self,m):
        if not self.project:return
        self.project.property_overrides[m.uid]={'name':m.name,'category':m.category,'address':m.address,'rows':m.rows,'cols':m.cols,'bits':m.bits,'signed':m.signed,'byte_order':m.byte_order,'editable_policy':m.editable_policy,'units':m.units,'equation':m.equation,'description':m.description,'x':asdict(m.x),'y':asdict(m.y)}
    def assign_finder_axis(self,which):
        if not self.project or not self.current_map:
            messagebox.showinfo('Assign axis','Open/select a map first, then drag-select its axis values in 2D Finder.');return
        sel=self.raw_finder.selection() if hasattr(self,'raw_finder') else None
        if not sel:
            messagebox.showinfo('Assign axis','Drag-select the raw axis values in 2D Finder first.');return
        m=self.current_map; expected=m.cols if which=='x' else m.rows
        if sel['count']!=expected:
            messagebox.showwarning('Axis length mismatch',f'{which.upper()} axis for {m.uid} requires exactly {expected} values, but the Finder selection contains {sel["count"]}.\n\nSelect the exact axis span; MarelliCal will not invent/truncate axis geometry.');return
        a=m.x if which=='x' else m.y
        a.address=sel['address']; a.count=expected; a.bits=sel['bits']; a.signed=sel['signed']; a.byte_order=sel['byte_order']; a.labels=[]
        if not a.units:a.units='RAW axis'
        if not a.equation:a.equation='X'
        self._store_map_override(m); self._inspect_map(m); self.refresh_map(); self._rebuild_tree(); self._status(f'{m.uid} {which.upper()} axis assigned to 0x{a.address:X} ({expected} values, {"S" if a.signed else "U"}{a.bits} {a.byte_order.upper()})')
    def detach_current_map(self):
        if not self.project or not self.current_map:return
        w=DetachedMapWindow(self,self.current_map); self.detached_windows.append(w); self._status(f'Detached {self.current_map.uid} into a separate map window')

    def edit_data_value(self):
        if not self.project:return
        bits=int(self.bits_var.get()); step=bits//8; a=self._current_addr(); signed=self.signed_var.get(); endian='big' if self.endian_var.get()=='BE' else 'little'
        if a+step>len(self.data):return
        old=int.from_bytes(self.data[a:a+step],endian,signed=signed); v=simpledialog.askinteger('Edit data value',f'Address 0x{a:X}\n{bits}-bit {"signed" if signed else "unsigned"} {endian}\nOld: {old}\nNew raw integer:')
        if v is None:return
        v=clamp_raw(v,bits,signed); raw=int(v).to_bytes(step,endian,signed=signed); self.project.patch_bytes(f'Edit data 0x{a:X}',[(a+i,b) for i,b in enumerate(raw)]); self.after_edit()
    def edit_map_cell(self,index):
        if not self.project or not self.current_map:return
        m=self.current_map; old=read_map(self.data,m)[index]
        if m.editable_policy=='import_review':
            messagebox.showwarning('Definition review required','This imported definition is review-required. Validate address, geometry, data type, byte order and axes in Map Properties, then change Edit policy to expert_raw before writing.'); return
        if 'warn' in m.editable_policy and not messagebox.askyesno('Research / protected map','This definition carries an evidence warning. Continue with expert raw edit?'):return
        v=simpledialog.askinteger('Edit map cell',f'{m.name}\nCell {index}\nOld raw: {old}\nEngineering: {engineer(old,m.equation)}\nNew raw integer:')
        if v is None:return
        self.apply_map_values({index:clamp_raw(v,m.bits,m.signed)},f'{m.uid} cell {index}')
    def apply_map_values_for(self,m,values:dict[int,int],label:str):
        if not self.project or not m:return
        if m.editable_policy=='import_review':messagebox.showwarning('Definition review required','Review this imported definition before writing.');return
        if 'warn' in m.editable_policy and not messagebox.askyesno('Research / protected map','This definition carries an evidence warning. Continue with expert raw edit?'):return
        step=m.bits//8; writes=[]
        for i,v in values.items():
            if not 0<=int(i)<m.count:continue
            raw=int(v).to_bytes(step,m.byte_order,signed=m.signed); a=m.address+int(i)*step; writes.extend((a+j,b) for j,b in enumerate(raw))
        self.project.patch_bytes(label,writes); self.after_edit()
    def apply_map_values(self,values:dict[int,int],label:str):
        self.apply_map_values_for(self.current_map,values,label)
    def bulk_edit(self,mode):
        if not self.project or not self.current_map:return
        if self.current_map.editable_policy=='import_review': messagebox.showwarning('Definition review required','Review this imported definition in Map Properties and set Edit policy to expert_raw before writing.'); return
        idx=self.matrix.selected_indices()
        if not idx:messagebox.showinfo('Map edit','Select one or more cells first. Shift-click extends a rectangular selection.');return
        prompt={'set':'Set selected cells to raw value:','add':'Add raw amount:','percent':'Change selected cells by percent:','multiply':'Multiply selected cells by:'}[mode]
        val=simpledialog.askfloat('Map edit',prompt)
        if val is None:return
        m=self.current_map; cur=read_map(self.data,m); out={}
        for i in idx:
            old=cur[i]
            new=val if mode=='set' else old+val if mode=='add' else old*(1+val/100) if mode=='percent' else old*val
            out[i]=clamp_raw(round(new),m.bits,m.signed)
        self.apply_map_values(out,f'{m.uid} {mode} {val:g} ({len(idx)} cells)')
    def after_edit(self):self._update_target();self._rebuild_tree();self.refresh_map();self.refresh_data_view();self.refresh_differences();[w.refresh() for w in list(self.compare_windows) if w.winfo_exists()];self._status('Working copy modified • checksum may require correction')
    def undo(self):
        if not self.project:return
        lab=self.project.undo();
        if lab:self.after_edit();self._status('Undo: '+lab)
    def redo(self):
        if not self.project:return
        lab=self.project.redo();
        if lab:self.after_edit();self._status('Redo: '+lab)
    def verify_checksum(self):
        if not self.project:return
        ok,s,c,e=checksum_status(self.data); self._update_target(); messagebox.showinfo('MM8GMC checksum',f'{"VALID" if ok else "INVALID"}\nStored: 0x{s:04X}\nComplement: 0x{c:04X}\nExpected: 0x{e:04X}')
    def correct_checksum(self):
        if not self.project:return
        try:new=correct_checksum(self.data)
        except Exception as e:messagebox.showerror('Checksum',str(e));return
        self.project.replace_working('Correct MM8GMC checksum',new); self.after_edit(); self._status('Checksum corrected in current version')
    def mask_dtc(self):
        if not self.project:return
        if not messagebox.askyesno('Race/off-road DTC mask','Mask P0420 and the resolved downstream O2 registrations?\n\nFor non-emissions-compliant race/off-road use only.'):return
        try:new=mask_dtcs(self.data,['P0420','P0137','P0138','P0139','P0140','P0141'])
        except Exception as e:messagebox.showerror('DTC mask',str(e));return
        self.project.replace_working('Rear O2 + catalyst DTC mask',new);self.after_edit()
    def refresh_differences(self):
        self.diff_tree.delete(*self.diff_tree.get_children())
        if not self.project:return
        valid_compare=self.compare is not None and len(self.compare)==len(self.data)
        other=self.compare if valid_compare else self.original; label='Compare BIN' if valid_compare else 'Ori'; root=self.diff_tree.insert('', 'end', text=f'Current vs {label}',open=True)
        total=0
        for m in self.maps:
            if m.address+m.byte_len>len(self.data):continue
            a=read_map(self.data,m); b=read_map(other,m); changed=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
            if changed:
                byte_changes=sum(1 for i in range(m.byte_len) if self.data[m.address+i]!=other[m.address+i]); total+=byte_changes
                iid=self.diff_tree.insert(root,'end',text=f'{m.uid} {m.name}',values=(len(changed),byte_changes,f'0x{m.address:X}')); self.tree_kind[iid]=('diffmap',m)
        raw=compare_bytes(self.data,other); rr=self.diff_tree.insert(root,'end',text='Raw changed runs',values=('',raw['changed_bytes'],''),open=False)
        for a,z in raw['runs'][:500]:self.diff_tree.insert(rr,'end',text=f'0x{a:06X} .. 0x{z:06X}',values=('',z-a+1,f'0x{a:X}'))
    def diff_double(self,e=None):
        s=self.diff_tree.selection();
        if not s:return
        txt=self.diff_tree.item(s[0],'text')
        if txt.startswith('0x'):
            try:self.goto(int(txt.split()[0],16))
            except:pass
        else:
            uid=txt.split()[0]; m=next((x for x in self.maps if x.uid==uid),None)
            if m:self.show_map(m)
    def find_parallel(self):
        if not self.project or not self.current_map:return
        m=self.current_map; self._status(f'Searching exact and structurally similar {m.rows}×{m.cols} blocks…'); self.update_idletasks()
        exact=find_parallel_blocks(self.data,m.address,m.byte_len,100)
        try:similar=find_similar_blocks(self.data,m.address,m.count,m.bits,m.signed,m.byte_order,0x1C0000,0x200000,.90,60)
        except Exception as e:similar=[]; self._status(f'Similarity search error: {e}')
        win=tk.Toplevel(self);win.title('Parallel / Similar Maps');win.geometry('820x570'); nb=ttk.Notebook(win);nb.pack(fill='both',expand=True,padx=6,pady=6); exf=ttk.Frame(nb); simf=ttk.Frame(nb);nb.add(exf,text=f'Exact ({len(exact)})');nb.add(simf,text=f'Similar ({len(similar)})')
        ttk.Label(exf,text=f'{m.uid} {m.name}\nExact {m.byte_len}-byte raw block matches elsewhere in the file.').pack(anchor='w',padx=8,pady=6); exlb=tk.Listbox(exf,font=('Consolas',10));exlb.pack(fill='both',expand=True,padx=8,pady=4)
        for a in exact:exlb.insert('end',f'0x{a:06X}')
        if not exact:exlb.insert('end','No exact parallel blocks found.')
        ttk.Label(simf,text='Structural similarity uses same-length raw values, correlation and an affine fit. It does NOT prove identical ECU function.').pack(anchor='w',padx=8,pady=6); tree=ttk.Treeview(simf,columns=('corr','scale','offset','rmse','score'),show='tree headings');tree.heading('#0',text='Address');
        for c,w in [('corr',80),('scale',80),('offset',90),('rmse',90),('score',80)]:tree.heading(c,text=c.title());tree.column(c,width=w,anchor='e')
        tree.pack(fill='both',expand=True,padx=8,pady=4)
        for x in similar:tree.insert('', 'end', text=f'0x{x.address:06X}',values=(f'{x.correlation:.4f}',f'{x.scale:.4g}',f'{x.offset:.4g}',f'{x.rmse:.4g}',f'{x.score:.1f}'))
        def go_exact(e=None):
            ss=exlb.curselection();
            if ss and exact:self.goto(exact[ss[0]]);win.destroy()
        def go_sim(e=None):
            ss=tree.selection();
            if not ss:return
            try:a=int(tree.item(ss[0],'text'),16);self.goto(a);win.destroy()
            except:pass
        exlb.bind('<Double-1>',go_exact);tree.bind('<Double-1>',go_sim); self._status(f'Parallel search complete: {len(exact)} exact, {len(similar)} structurally similar candidates')
    def scan_maps(self):
        if not self.project:return
        self._status('Scanning calibration region for ranked map-pattern candidates…'); self.update_idletasks()
        try:self.map_candidates=find_map_candidates(self.data,0x1C0000,0x200000,max_results=200)
        except Exception as e:messagebox.showerror('Map scanner',str(e));return
        self._rebuild_tree(); self._status(f'Map-pattern scan complete: {len(self.map_candidates)} structural candidates. No ECU semantics assigned.')
    def open_compare_workspace(self):
        if not self.project:return
        w=CompareWorkspace(self,self.current_map); self.compare_windows.append(w); self._status('Opened side-by-side version comparison workspace')
    def scan_axes(self):
        if not self.project:return
        self._status('Scanning calibration area for monotonic axis candidates…');self.update_idletasks();self.candidates=find_axis_candidates(self.data,0x1C0000,0x200000,min_count=6,max_count=32,max_results=250);self._rebuild_tree();self._status(f'Axis candidate scan complete: {len(self.candidates)} structural candidates. No semantics assigned.')
    def create_map(self,address=None,cols=None,rows=None,bits=None,signed=None,byte_order=None,source_note='Classic manual'):
        if not self.project:return
        address=self._current_addr() if address is None else address; top=tk.Toplevel(self);top.title('Create map definition');top.geometry('440x590'); fields={}
        defaults={'UID':f'USR_{len([m for m in self.maps if m.uid.startswith("USR_")])+1:03d}','Name':'User map','Category':'User / Manual','Address':f'0x{address:X}','Rows':str(rows or 1),'Columns':str(cols or 16),'Bits':str(bits or 16),'Signed':'1' if signed else '0','Byte order':('little' if str(byte_order).lower().startswith('l') else 'big'),'Units':'RAW','Equation':'X','X axis address':'','X axis units':'','X axis equation':'X','Y axis address':'','Y axis units':'','Y axis equation':'X'}
        for r,(k,v) in enumerate(defaults.items()):ttk.Label(top,text=k).grid(row=r,column=0,sticky='e',padx=5,pady=3);var=tk.StringVar(value=v);fields[k]=var;ttk.Entry(top,textvariable=var,width=30).grid(row=r,column=1,sticky='ew',padx=5,pady=3)
        top.columnconfigure(1,weight=1)
        def ok():
            try:
                order='little' if fields['Byte order'].get().strip().lower().startswith('l') else 'big'; m=MapDef(uid=fields['UID'].get().strip(),name=fields['Name'].get().strip(),category=fields['Category'].get().strip(),address=int(fields['Address'].get(),0),rows=int(fields['Rows'].get()),cols=int(fields['Columns'].get()),bits=int(fields['Bits'].get()),signed=fields['Signed'].get().strip().lower() in ('1','true','yes','s'),byte_order=order,units=fields['Units'].get(),equation=fields['Equation'].get(),x=AxisDef(address=int(fields['X axis address'].get(),0) if fields['X axis address'].get().strip() else None,count=int(fields['Columns'].get()),units=fields['X axis units'].get(),equation=fields['X axis equation'].get(),byte_order=order),y=AxisDef(address=int(fields['Y axis address'].get(),0) if fields['Y axis address'].get().strip() else None,count=int(fields['Rows'].get()),units=fields['Y axis units'].get(),equation=fields['Y axis equation'].get(),byte_order=order),editable_policy='expert_raw',confidence='USER_DEFINED',source=source_note)
                if m.address<0 or m.address+m.byte_len>len(self.data):raise ValueError('map exceeds image')
                self.maps.append(m);self.project.custom_maps.append(map_to_dict(m));self._rebuild_tree();self.show_map(m);top.destroy()
            except Exception as e:messagebox.showerror('Create map',str(e),parent=top)
        ttk.Button(top,text='Create',command=ok).grid(row=len(defaults),column=1,sticky='e',padx=6,pady=10)
    def map_properties(self):
        m=self.current_map
        if not m:return
        top=tk.Toplevel(self);top.title('Map properties');top.geometry('580x760'); fields={}; defaults={'Name':m.name,'Category':m.category,'Address':f'0x{m.address:X}','Rows':m.rows,'Columns':m.cols,'Bits':m.bits,'Signed':'1' if m.signed else '0','Byte order':m.byte_order,'Edit policy':m.editable_policy,'Units':m.units,'Equation':m.equation,'X axis address':'' if m.x.address is None else f'0x{m.x.address:X}','X axis units':m.x.units,'X axis equation':m.x.equation,'Y axis address':'' if m.y.address is None else f'0x{m.y.address:X}','Y axis units':m.y.units,'Y axis equation':m.y.equation,'Description':m.description}
        for r,(k,v) in enumerate(defaults.items()):ttk.Label(top,text=k).grid(row=r,column=0,sticky='ne',padx=5,pady=3);var=tk.StringVar(value=str(v));fields[k]=var;w=ttk.Entry(top,textvariable=var,width=45);w.grid(row=r,column=1,sticky='ew',padx=5,pady=3)
        top.columnconfigure(1,weight=1)
        def save():
            try:
                old_uid=m.uid;m.name=fields['Name'].get();m.category=fields['Category'].get();m.address=int(fields['Address'].get(),0);m.rows=int(fields['Rows'].get());m.cols=int(fields['Columns'].get());m.bits=int(fields['Bits'].get());m.signed=fields['Signed'].get().lower() in ('1','true','yes','s');m.byte_order='little' if fields['Byte order'].get().strip().lower().startswith('l') else 'big';m.editable_policy=fields['Edit policy'].get().strip() or m.editable_policy;m.units=fields['Units'].get();m.equation=fields['Equation'].get();m.description=fields['Description'].get()
                m.x.address=int(fields['X axis address'].get(),0) if fields['X axis address'].get().strip() else None; m.x.count=m.cols; m.x.units=fields['X axis units'].get(); m.x.equation=fields['X axis equation'].get(); m.x.byte_order=m.byte_order
                m.y.address=int(fields['Y axis address'].get(),0) if fields['Y axis address'].get().strip() else None; m.y.count=m.rows; m.y.units=fields['Y axis units'].get(); m.y.equation=fields['Y axis equation'].get(); m.y.byte_order=m.byte_order
                if m.address+m.byte_len>len(self.data):raise ValueError('map exceeds image')
                self._store_map_override(m); self._rebuild_tree();self.show_map(m);top.destroy()
            except Exception as e:messagebox.showerror('Properties',str(e),parent=top)
        ttk.Button(top,text='Apply project-local properties',command=save).grid(row=len(defaults),column=1,sticky='e',padx=6,pady=10)
    def toggle_transpose(self):self.transpose=not self.transpose;self.refresh_map();self._status('Map display transposed' if self.transpose else 'Map display normal')
    def add_bookmark(self,address=None,name=None):
        if not self.project:return
        a=self._current_addr() if address is None else int(address); n=name or simpledialog.askstring('Bookmark','Bookmark name:',initialvalue=f'0x{a:X}')
        if n:self.project.bookmarks[n]=a;self._rebuild_tree()
    def delete_bookmark(self,name):
        if self.project:self.project.bookmarks.pop(name,None);self._rebuild_tree()
    def project_properties(self):
        if not self.project:return
        top=tk.Toplevel(self);top.title('Project properties');top.geometry('500x380'); vals={'Project name':self.project.name,'Vehicle':self.project.vehicle,'ECU':self.project.ecu,'Notes':self.project.notes}; vars={}
        for r,(k,v) in enumerate(vals.items()):ttk.Label(top,text=k).grid(row=r,column=0,sticky='ne',padx=6,pady=5);var=tk.StringVar(value=v);vars[k]=var;ttk.Entry(top,textvariable=var,width=48).grid(row=r,column=1,sticky='ew',padx=6,pady=5)
        top.columnconfigure(1,weight=1)
        def save():self.project.name=vars['Project name'].get();self.project.vehicle=vars['Vehicle'].get();self.project.ecu=vars['ECU'].get();self.project.notes=vars['Notes'].get();self._rebuild_tree();top.destroy()
        ttk.Button(top,text='Save',command=save).grid(row=len(vals),column=1,sticky='e',padx=6,pady=10)
    def new_version(self):
        if not self.project:return
        n=simpledialog.askstring('New version','Version name:',initialvalue='Tune_1')
        if not n:return
        try:self.project.create_version(n,True);self._update_version_combo();self.refresh_all();self._status('Created version '+n)
        except Exception as e:messagebox.showerror('Version',str(e))
    def save_version(self):
        if not self.project or self.project.current_version=='Ori':return
        self.project.save_snapshot();self._update_version_combo();self._status('Saved version snapshot: '+self.project.current_version)
    def switch_version(self,e=None):
        if not self.project:return
        n=self.version_var.get()
        try:self.project.switch_version(n);self._update_version_combo();self.refresh_all();self._status('Switched to version '+n)
        except Exception as e:messagebox.showerror('Version',str(e))
    def delete_version(self):
        if not self.project:return
        n=self.project.current_version
        try:self.project.delete_version(n);self._update_version_combo();self.refresh_all()
        except Exception as e:messagebox.showerror('Version',str(e))
    def show_workflow(self):
        messagebox.showinfo('Expert Workflow','WinOLS-inspired workflow:\n\n1. Open BIN/project and keep Ori immutable.\n2. Choose 8/16/32-bit, signedness, decimal/hex and endian.\n3. Use 2D Finder to align raw structures. Drag-select a data block and create a map, or select exactly the current map row/column count and assign it directly as X/Y axis.\n4. Run Axis Scan or Map Pattern Scan to rank structural candidates; candidate search never assigns engine semantics.\n5. Use Parallel/Similar to find byte-identical or shape-correlated calibration relatives.\n6. Define/review map geometry, axes, units and scaling; imported review-required objects remain locked.\n7. Use Compare Workspace for Ori/saved-version/external-BIN side-by-side Table/2D/3D comparison. Yellow/red markers show changes; selectively copy source cells or revert cells to Ori.\n8. Save versions, verify/correct checksum, then export.\n\nThe shared MM8GMC evidence/write-policy rules remain authoritative.')

if __name__=='__main__':ClassicApp().mainloop()
