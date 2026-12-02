from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import re
from typing import Iterable

from mm8gmc_core import MapDef, AxisDef

TYPE_MAP={
    'UBYTE':(8,False),'SBYTE':(8,True),'UWORD':(16,False),'SWORD':(16,True),
    'ULONG':(32,False),'SLONG':(32,True),'FLOAT32_IEEE':(32,True),'FLOAT64_IEEE':(64,True),
}

@dataclass
class DefinitionImportResult:
    maps:list[MapDef]
    warnings:list[str]
    source_format:str='ASAP2/A2L'


def _strip_comments(text:str)->str:
    text=re.sub(r'/\*.*?\*/',' ',text,flags=re.S)
    text=re.sub(r'//[^\n]*',' ',text)
    return text


def _tokens(text:str)->list[str]:
    # Keep quoted descriptions/units intact, otherwise split on whitespace.
    return [m.group(0) for m in re.finditer(r'"(?:\\.|[^"\\])*"|[^\s]+',text)]


def _unquote(s:str)->str:
    if len(s)>=2 and s[0]=='"' and s[-1]=='"':
        return bytes(s[1:-1],'utf-8').decode('unicode_escape')
    return s


def _num(s:str,default:int|float=0):
    try:
        if isinstance(s,str) and s.lower().startswith('0x'): return int(s,16)
        return float(s) if ('.' in s or 'e' in s.lower()) else int(s,10)
    except Exception:return default


def _blocks(text:str,kind:str)->Iterable[str]:
    rx=re.compile(r'/begin\s+'+re.escape(kind)+r'\b(.*?)/end\s+'+re.escape(kind)+r'\b',re.I|re.S)
    return (m.group(1) for m in rx.finditer(text))


def _byte_order(block:str,default='big')->str:
    m=re.search(r'\bBYTE_ORDER\s+(MSB_FIRST|MSB_LAST|LSB_FIRST|LSB_LAST)\b',block,re.I)
    if not m:return default
    v=m.group(1).upper()
    return 'little' if 'LSB' in v else 'big'


def _parse_compu(text:str)->dict[str,tuple[str,str]]:
    out={}
    for block in _blocks(text,'COMPU_METHOD'):
        t=_tokens(block)
        if len(t)<3:continue
        name=t[0]; kind=t[2].upper(); unit=_unquote(t[4]) if len(t)>4 else ''
        eq='X'
        m=re.search(r'\bCOEFFS_LINEAR\s+([^\s]+)\s+([^\s]+)',block,re.I)
        if m:
            a=float(_num(m.group(1),1)); b=float(_num(m.group(2),0))
            eq=f'X*{a:g}' + (f'+{b:g}' if b>0 else f'{b:g}' if b<0 else '')
        elif kind in ('IDENTICAL','NO_COMPU_METHOD'):
            eq='X'
        out[name]=(eq,unit)
    return out


def _layout_datatypes(text:str)->dict[str,dict]:
    out={}
    for block in _blocks(text,'RECORD_LAYOUT'):
        t=_tokens(block)
        if not t:continue
        name=t[0]; spec={'fnc':None,'axes':{}}
        m=re.search(r'\bFNC_VALUES\b[^\n\r]*?\b(UBYTE|SBYTE|UWORD|SWORD|ULONG|SLONG|FLOAT32_IEEE|FLOAT64_IEEE)\b',block,re.I)
        if m:spec['fnc']=m.group(1).upper()
        for axis in ('X','Y','Z','4','5'):
            m=re.search(r'\bAXIS_PTS_'+axis+r'\b[^\n\r]*?\b(UBYTE|SBYTE|UWORD|SWORD|ULONG|SLONG|FLOAT32_IEEE|FLOAT64_IEEE)\b',block,re.I)
            if m:spec['axes'][axis]=m.group(1).upper()
        out[name]=spec
    return out


def _parse_axis_pts(text:str,layouts:dict,compu:dict,default_order:str)->dict[str,AxisDef]:
    out={}
    for block in _blocks(text,'AXIS_PTS'):
        head=block.split('/begin',1)[0]
        t=_tokens(head)
        if len(t)<8:continue
        # ASAP2 AXIS_PTS: name desc address inputQty recordLayout maxDiff conversion maxPts lower upper
        name=t[0]; address=int(_num(t[2],0)); layout=t[4] if len(t)>4 else ''; conv=t[6] if len(t)>6 else ''; count=int(_num(t[7],0)) if len(t)>7 else 0
        dtype=(layouts.get(layout,{}).get('axes',{}).get('X') or layouts.get(layout,{}).get('fnc') or 'UWORD').upper()
        bits,signed=TYPE_MAP.get(dtype,(16,False)); eq,unit=compu.get(conv,('X',''))
        out[name]=AxisDef(address=address or None,count=count,bits=bits,signed=signed,units=unit,equation=eq,byte_order=_byte_order(block,default_order))
    return out


def _axis_descrs(block:str,axis_pts:dict,compu:dict,default_order:str)->list[AxisDef]:
    out=[]
    for ab in _blocks(block,'AXIS_DESCR'):
        t=_tokens(ab.split('/begin',1)[0])
        # type input-quantity conversion max-axis-points lower upper
        count=int(_num(t[3],0)) if len(t)>3 else 0
        conv=t[2] if len(t)>2 else ''
        ref=re.search(r'\bAXIS_PTS_REF\s+([^\s]+)',ab,re.I)
        if ref and ref.group(1) in axis_pts:
            a=axis_pts[ref.group(1)]
            out.append(AxisDef(address=a.address,count=count or a.count,bits=a.bits,signed=a.signed,units=a.units,equation=a.equation,byte_order=a.byte_order))
        else:
            eq,unit=compu.get(conv,('X',''))
            out.append(AxisDef(address=None,count=count,units=unit,equation=eq,byte_order=_byte_order(ab,default_order)))
    return out


def load_a2l(path:str|Path)->DefinitionImportResult:
    path=Path(path); raw=path.read_text(encoding='latin-1',errors='replace'); text=_strip_comments(raw)
    default_order=_byte_order(text,'big')
    layouts=_layout_datatypes(text); compu=_parse_compu(text); axis_pts=_parse_axis_pts(text,layouts,compu,default_order)
    maps=[]; warnings=[]; seen=set()
    for idx,block in enumerate(_blocks(text,'CHARACTERISTIC'),1):
        head=block.split('/begin',1)[0]
        t=_tokens(head)
        if len(t)<5:
            warnings.append(f'CHARACTERISTIC #{idx}: header too short; skipped')
            continue
        name=t[0]; desc=_unquote(t[1]); ctype=t[2].upper(); address=int(_num(t[3],0)); layout=t[4]
        conv=t[6] if len(t)>6 else ''
        dims=[int(x) for x in re.findall(r'[-+]?\d+', (re.search(r'\bMATRIX_DIM\s+([^\n\r]+)',block,re.I).group(1) if re.search(r'\bMATRIX_DIM\s+([^\n\r]+)',block,re.I) else ''))[:3]]
        if ctype=='VALUE': rows=cols=1
        elif ctype=='CURVE': cols=(dims[0] if dims else 1); rows=1
        elif ctype in ('MAP','CUBOID','CUBE_4','CUBE_5'):
            cols=dims[0] if dims else 1; rows=dims[1] if len(dims)>1 else 1
        else:
            cols=dims[0] if dims else 1; rows=dims[1] if len(dims)>1 else 1
        dtype=layouts.get(layout,{}).get('fnc')
        unresolved=[]
        if not dtype:
            dtype='UWORD'; unresolved.append(f'record layout {layout!r} has no FNC_VALUES datatype; assumed UWORD')
        bits,signed=TYPE_MAP.get(dtype,(16,False))
        if dtype.startswith('FLOAT'):
            unresolved.append(f'{dtype} is imported as review-only raw integer geometry; floating-point editing is not implemented')
        eq,unit=compu.get(conv,('X',''))
        order=_byte_order(block,default_order)
        axes=_axis_descrs(block,axis_pts,compu,order)
        x=axes[0] if axes else AxisDef(count=cols,byte_order=order)
        y=axes[1] if len(axes)>1 else AxisDef(count=rows,byte_order=order)
        if x.count==0:x.count=cols
        if y.count==0:y.count=rows
        if address<=0: unresolved.append('missing/zero address')
        if not dims and ctype not in ('VALUE',): unresolved.append('MATRIX_DIM absent; geometry may need manual review')
        uid=f'A2L_{name}'
        base=uid; n=2
        while uid in seen: uid=f'{base}_{n}'; n+=1
        seen.add(uid)
        policy='import_review' if unresolved else 'expert_raw'
        notes=('; '.join(unresolved))
        full_desc=desc + (('\n\nImport review: '+notes) if notes else '')
        maps.append(MapDef(uid=uid,name=name,description=full_desc,category='Imported / A2L',address=address,rows=max(1,rows),cols=max(1,cols),bits=bits,signed=signed,units=unit or 'RAW',equation=eq,x=x,y=y,editable_policy=policy,confidence='A2L imported — review geometry/scaling',source=path.name,byte_order=order))
        warnings.extend(f'{name}: {u}' for u in unresolved)
    if not maps: warnings.append('No CHARACTERISTIC blocks were imported.')
    return DefinitionImportResult(maps,warnings)
