from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
import hashlib, re, xml.etree.ElementTree as ET
from typing import Optional
from mm8gmc_generated import TARGET, CHECKSUM, REV15_DEFINITIONS, REV15_NATIVE_CATALOG, DTC_RULES

@dataclass
class AxisDef:
    address: Optional[int]=None
    count: int=0
    bits: int=16
    signed: bool=False
    units: str=''
    labels: list[float]=field(default_factory=list)
    equation: str='X'
    byte_order: str='big'

@dataclass
class MapDef:
    uid: str
    name: str
    description: str=''
    category: str='Uncategorized'
    address: int=0
    rows: int=1
    cols: int=1
    bits: int=16
    signed: bool=False
    units: str='RAW'
    equation: str='X'
    byte_order: str='big'
    x: AxisDef=field(default_factory=AxisDef)
    y: AxisDef=field(default_factory=AxisDef)
    editable_policy: str='expert_raw'
    confidence: str='XDF'
    source: str='XDF'

    @property
    def count(self): return self.rows*self.cols
    @property
    def byte_len(self): return self.count*(self.bits//8)

def _hx(x): return int(x,16) if isinstance(x,str) else int(x)

SIGNED_XDF_Z_OVERRIDES={"0x5004","0x5005","0x5006","0x5007","0x5008","0x5009","0x500A","0x500B","0x5010","0x5011","0x5012","0x5017","0x5026","0x502D","0x5036"}


def strict_target(data: bytes|bytearray) -> bool:
    if len(data)!=int(TARGET['image_size']): return False
    for sig in TARGET['signatures']:
        off=_hx(sig['offset'])
        expected=bytes.fromhex(sig['hex']) if 'hex' in sig else sig['ascii'].encode('ascii')
        if data[off:off+len(expected)]!=expected: return False
    return True

def sha256(data: bytes|bytearray)->str: return hashlib.sha256(data).hexdigest()

def checksum_expected(data: bytes|bytearray)->int:
    a=_hx(CHECKSUM['word_address']); c=_hx(CHECKSUM['complement_address'])
    if len(data)!=int(TARGET['image_size']): raise ValueError('wrong image size')
    # The two checksum words always contribute 0x01FE as byte sum when stored
    # as word + one's complement.  This is the validated project invariant.
    return (sum(data[:a])+sum(data[c+2:])+0x01FE)&0xFFFF

def checksum_status(data: bytes|bytearray)->tuple[bool,int,int,int]:
    a=_hx(CHECKSUM['word_address']); c=_hx(CHECKSUM['complement_address'])
    if len(data)!=int(TARGET['image_size']): return False,0,0,0
    stored=int.from_bytes(data[a:a+2],'big'); comp=int.from_bytes(data[c:c+2],'big')
    expected=checksum_expected(data)
    return stored==expected and comp==(expected^0xFFFF),stored,comp,expected

def correct_checksum(data: bytes|bytearray)->bytearray:
    if not strict_target(data): raise ValueError('strict target check failed')
    out=bytearray(data); a=_hx(CHECKSUM['word_address']); c=_hx(CHECKSUM['complement_address'])
    w=checksum_expected(out)
    out[a:a+2]=w.to_bytes(2,'big'); out[c:c+2]=(w^0xFFFF).to_bytes(2,'big')
    if not checksum_status(out)[0]: raise RuntimeError('checksum correction did not verify')
    return out

def dtc_state(data: bytes|bytearray, rule:dict)->str:
    off=_hx(rule['address']); exp=bytes.fromhex(rule['expected_hex']); masked=bytes.fromhex(rule['masked_hex'])
    cur=bytes(data[off:off+len(exp)])
    if cur==exp: return 'active'
    if cur==masked: return 'masked'
    return 'mismatch'

def mask_dtcs(data:bytes|bytearray,codes:list[str])->bytearray:
    if not strict_target(data): raise ValueError('strict target check failed')
    out=bytearray(data); bycode={x['code']:x for x in DTC_RULES}
    for code in codes:
        r=bycode[code]; state=dtc_state(out,r)
        if state not in ('active','masked'): raise ValueError(f'{code} record mismatch; refusing write')
        off=_hx(r['address']); m=bytes.fromhex(r['masked_hex']); out[off:off+len(m)]=m
    return out

def _axis_from_native(a:dict)->AxisDef:
    return AxisDef(address=_hx(a['address']) if a.get('address') else None,count=int(a.get('count',0)),bits=int(a.get('bits',16)),signed=bool(a.get('signed')),units=a.get('units',''),labels=[float(x) if _is_number(x) else x for x in a.get('labels',[])],equation=a.get('equation','X'),byte_order=a.get('byte_order','big'))

def _is_number(x):
    try: float(x); return True
    except Exception: return False

def native_rev15_catalog()->list[MapDef]:
    out=[]
    legacy={d['id']:d for d in REV15_DEFINITIONS}
    for d in REV15_NATIVE_CATALOG:
        ld=legacy.get(d['id'],{})
        out.append(MapDef(uid=d['id'],name=d['name'],description=ld.get('notes',''),category=d.get('category','REV15'),address=_hx(d['data_address']),rows=int(d.get('rows',1)),cols=int(d.get('cols',1)),bits=int(d.get('bits',16)),signed=bool(d.get('signed')),units=d.get('units','RAW'),equation=d.get('equation','X'),x=_axis_from_native(d.get('x',{})),y=_axis_from_native(d.get('y',{})),editable_policy=d.get('classic_policy','expert_raw'),confidence=d.get('confidence',''),source='Shared core REV15 native',byte_order=d.get('byte_order','big')))
    return out

def builtin_rev15_delta()->list[MapDef]:
    return [m for m in native_rev15_catalog() if int(m.uid,16)>=0x5032]

def _parse_int(v,default=0):
    try: return int(v,0)
    except Exception: return default

def _axis_from_xml(node:Optional[ET.Element])->AxisDef:
    if node is None: return AxisDef()
    ed=node.find('EMBEDDEDDATA'); labels=[]
    for lab in node.findall('LABEL'):
        try: labels.append(float(lab.attrib.get('value','0')))
        except: pass
    math=node.find('MATH'); eq=math.attrib.get('equation','X') if math is not None else 'X'
    units=node.findtext('units') or ''
    if ed is None: return AxisDef(count=_parse_int(node.findtext('indexcount'),len(labels)),units=units,labels=labels,equation=eq)
    flags=_parse_int(ed.attrib.get('mmedtypeflags','0'))
    return AxisDef(address=_parse_int(ed.attrib.get('mmedaddress','0')) or None,count=_parse_int(node.findtext('indexcount'),len(labels)),bits=_parse_int(ed.attrib.get('mmedelementsizebits','16'),16),signed=bool(flags&1),units=units,labels=labels,equation=eq,byte_order='big')

def load_xdf(path:str|Path)->list[MapDef]:
    root=ET.parse(path).getroot(); cats={}
    hdr=root.find('XDFHEADER')
    if hdr is not None:
        for c in hdr.findall('CATEGORY'):
            try: cats[int(c.attrib.get('index','0'),0)+1]=c.attrib.get('name','')
            except: pass
    maps=[]
    for t in root.findall('XDFTABLE'):
        uid=t.attrib.get('uniqueid',''); name=t.findtext('title') or uid; desc=t.findtext('description') or ''
        cm=t.find('CATEGORYMEM')
        try: cat=cats.get(int(cm.attrib.get('category','0'),0),'Uncategorized') if cm is not None else 'Uncategorized'
        except: cat='Uncategorized'
        axes={a.attrib.get('id'):a for a in t.findall('XDFAXIS')}
        z=axes.get('z'); ed=z.find('EMBEDDEDDATA') if z is not None else None
        # REV15 stoich 0x5025 is deliberately encoded as an X-axis-only scalar.
        if (ed is None or 'mmedaddress' not in ed.attrib) and uid=='0x5025':
            z=axes.get('x'); ed=z.find('EMBEDDEDDATA') if z is not None else None
            rows=cols=1
        elif ed is not None and 'mmedaddress' in ed.attrib:
            rows=_parse_int(ed.attrib.get('mmedrowcount','1'),1); cols=_parse_int(ed.attrib.get('mmedcolcount','1'),1)
        else:
            continue
        bits=_parse_int(ed.attrib.get('mmedelementsizebits','16'),16); flags=_parse_int(ed.attrib.get('mmedtypeflags','0'))
        signed=bool(flags&1) or uid in SIGNED_XDF_Z_OVERRIDES
        eq=(z.find('MATH').attrib.get('equation','X') if z is not None and z.find('MATH') is not None else 'X')
        maps.append(MapDef(uid=uid,name=name,description=desc,category=cat,address=_parse_int(ed.attrib['mmedaddress']),rows=rows,cols=cols,bits=bits,signed=signed,units=(z.findtext('units') or '') if z is not None else '',equation=eq,x=_axis_from_xml(axes.get('x')),y=_axis_from_xml(axes.get('y')),editable_policy='expert_raw',confidence='XDF definition',source=Path(path).name,byte_order='big'))
    return maps

def read_scalar(data:bytes|bytearray,off:int,bits:int,signed:bool,byte_order:str='big')->int:
    n=bits//8; order='little' if str(byte_order).lower().startswith('l') else 'big'; return int.from_bytes(data[off:off+n],order,signed=signed)

def write_scalar(data:bytearray,off:int,bits:int,signed:bool,value:int,byte_order:str='big'):
    n=bits//8; order='little' if str(byte_order).lower().startswith('l') else 'big'; data[off:off+n]=int(value).to_bytes(n,order,signed=signed)

def read_map(data:bytes|bytearray,m:MapDef)->list[int]:
    step=m.bits//8; return [read_scalar(data,m.address+i*step,m.bits,m.signed,m.byte_order) for i in range(m.count)]

def read_axis(data:bytes|bytearray,a:AxisDef)->list[float|int]:
    if a.labels: return a.labels
    if a.address is None or not a.count: return list(range(a.count))
    step=a.bits//8; return [read_scalar(data,a.address+i*step,a.bits,a.signed,a.byte_order) for i in range(a.count)]

def engineer(raw:int,equation:str)->float|int:
    eq=(equation or 'X').replace(' ','')
    if eq in ('X','x'): return raw
    num=r'([+-]?[0-9.]+(?:[eE][+-]?[0-9]+)?)'
    m=re.fullmatch(r'X\*'+num+r'([+-][0-9.]+(?:[eE][+-]?[0-9]+)?)?',eq)
    if m: return raw*float(m.group(1))+(float(m.group(2)) if m.group(2) else 0.0)
    m=re.fullmatch(r'X/'+num+r'([+-][0-9.]+(?:[eE][+-]?[0-9]+)?)?',eq)
    if m: return raw/float(m.group(1))+(float(m.group(2)) if m.group(2) else 0.0)
    m=re.fullmatch(r'X\+'+num,eq)
    if m: return raw+float(m.group(1))
    m=re.fullmatch(r'X-'+num,eq)
    if m: return raw-float(m.group(1))
    return raw

def compare_bytes(a:bytes|bytearray,b:bytes|bytearray)->dict:
    if len(a)!=len(b): raise ValueError('images differ in length')
    diffs=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
    runs=[]
    if diffs:
        start=prev=diffs[0]
        for x in diffs[1:]:
            if x!=prev+1: runs.append((start,prev)); start=x
            prev=x
        runs.append((start,prev))
    return {'changed_bytes':len(diffs),'runs':runs,'first':diffs[0] if diffs else None,'last':diffs[-1] if diffs else None}
