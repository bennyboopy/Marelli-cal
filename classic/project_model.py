from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
import hashlib, json
from typing import Optional


def sha256_bytes(data: bytes | bytearray) -> str:
    return hashlib.sha256(bytes(data)).hexdigest()


def make_runs(original: bytes, current: bytes | bytearray) -> list[dict]:
    if len(original) != len(current):
        raise ValueError('length mismatch')
    out=[]; start=None; buf=bytearray()
    for i,(a,b) in enumerate(zip(original,current)):
        if a != b:
            if start is None or i != start+len(buf):
                if start is not None: out.append({'start':start,'hex':bytes(buf).hex().upper()})
                start=i; buf=bytearray()
            buf.append(b)
        elif start is not None:
            out.append({'start':start,'hex':bytes(buf).hex().upper()}); start=None; buf=bytearray()
    if start is not None: out.append({'start':start,'hex':bytes(buf).hex().upper()})
    return out


def apply_runs(original: bytes, runs: list[dict]) -> bytearray:
    out=bytearray(original)
    for r in runs:
        start=int(r['start']); b=bytes.fromhex(r['hex']); out[start:start+len(b)]=b
    return out

@dataclass
class EditPatch:
    label: str
    changes: list[tuple[int,int,int]]  # address, old, new

@dataclass
class ProjectModel:
    original: bytes
    source_path: Optional[Path]=None
    project_path: Optional[Path]=None
    name: str='Untitled MM8GMC Project'
    vehicle: str='Fiat 500 1.4 MultiAir'
    ecu: str='Marelli MM8GMC HW550 / 55236518'
    notes: str=''
    current_version: str='Working'
    working: bytearray=field(init=False)
    versions: dict[str,list[dict]]=field(default_factory=dict)
    bookmarks: dict[str,int]=field(default_factory=dict)
    custom_maps: list[dict]=field(default_factory=list)
    property_overrides: dict[str,dict]=field(default_factory=dict)
    undo_stack: list[EditPatch]=field(default_factory=list)
    redo_stack: list[EditPatch]=field(default_factory=list)

    def __post_init__(self):
        self.working=bytearray(self.original)
        self.versions.setdefault('Working',[])

    @property
    def source_sha256(self): return sha256_bytes(self.original)

    def is_read_only_version(self)->bool: return self.current_version=='Ori'

    def patch_bytes(self, label: str, writes: list[tuple[int,int]]) -> int:
        if self.is_read_only_version(): raise ValueError('Ori is read-only. Create or switch to a tune version first.')
        changes=[]
        for address,new in writes:
            if not 0 <= address < len(self.working): raise ValueError(f'address out of range: 0x{address:X}')
            old=self.working[address]; new=int(new)&0xFF
            if old!=new: changes.append((address,old,new))
        if not changes:return 0
        for a,old,new in changes:self.working[a]=new
        self.undo_stack.append(EditPatch(label,changes)); self.redo_stack.clear(); return len(changes)

    def replace_working(self, label: str, new_data: bytes | bytearray) -> int:
        if len(new_data)!=len(self.working): raise ValueError('length mismatch')
        writes=[(i,b) for i,b in enumerate(new_data) if self.working[i]!=b]
        return self.patch_bytes(label,writes)

    def undo(self)->Optional[str]:
        if not self.undo_stack:return None
        p=self.undo_stack.pop()
        for a,old,new in reversed(p.changes):self.working[a]=old
        self.redo_stack.append(p); return p.label

    def redo(self)->Optional[str]:
        if not self.redo_stack:return None
        p=self.redo_stack.pop()
        for a,old,new in p.changes:self.working[a]=new
        self.undo_stack.append(p); return p.label

    def save_snapshot(self, name: Optional[str]=None):
        name=(name or self.current_version).strip()
        if not name or name=='Ori': raise ValueError('invalid version name')
        self.versions[name]=make_runs(self.original,self.working)
        self.current_version=name

    def create_version(self,name:str,from_current:bool=True):
        name=name.strip()
        if not name or name=='Ori' or name in self.versions: raise ValueError('version name already exists or is invalid')
        self.versions[name]=make_runs(self.original,self.working) if from_current else []
        self.current_version=name
        self.working=apply_runs(self.original,self.versions[name]); self.undo_stack.clear(); self.redo_stack.clear()

    def switch_version(self,name:str):
        if self.current_version!='Ori': self.versions[self.current_version]=make_runs(self.original,self.working)
        if name=='Ori': self.working=bytearray(self.original)
        elif name in self.versions:self.working=apply_runs(self.original,self.versions[name])
        else:raise KeyError(name)
        self.current_version=name; self.undo_stack.clear(); self.redo_stack.clear()

    def delete_version(self,name:str):
        if name in ('Ori','Working'): raise ValueError('cannot delete this version')
        self.versions.pop(name,None)
        if self.current_version==name:self.switch_version('Working')

    def version_data(self,name:str)->bytearray:
        """Return a detached bytearray for Ori, Current, or a saved project version."""
        if name in ('Current',self.current_version): return bytearray(self.working)
        if name=='Ori': return bytearray(self.original)
        if name in self.versions: return apply_runs(self.original,self.versions[name])
        raise KeyError(name)

    def to_json(self)->dict:
        if self.current_version!='Ori': self.versions[self.current_version]=make_runs(self.original,self.working)
        return {
            'format':'MarelliCalClassicProject','version':1,'name':self.name,'vehicle':self.vehicle,'ecu':self.ecu,'notes':self.notes,
            'source_path':str(self.source_path) if self.source_path else None,'source_sha256':self.source_sha256,'image_size':len(self.original),
            'current_version':self.current_version,'versions':self.versions,'bookmarks':self.bookmarks,'custom_maps':self.custom_maps,
            'property_overrides':self.property_overrides,
        }

    def save(self,path:Path):
        path=Path(path); path.write_text(json.dumps(self.to_json(),indent=2)+'\n',encoding='utf-8'); self.project_path=path

    @classmethod
    def load(cls,path:Path,source_override:Optional[Path]=None)->'ProjectModel':
        path=Path(path); j=json.loads(path.read_text(encoding='utf-8'))
        if j.get('format')!='MarelliCalClassicProject':raise ValueError('not a MarelliCal Classic project')
        src=Path(source_override) if source_override else (Path(j['source_path']) if j.get('source_path') else None)
        if not src or not src.exists():raise FileNotFoundError('original BIN path is unavailable')
        original=src.read_bytes()
        if sha256_bytes(original)!=j['source_sha256']:raise ValueError('original BIN SHA-256 does not match project')
        p=cls(original=original,source_path=src,project_path=path,name=j.get('name','Untitled'),vehicle=j.get('vehicle',''),ecu=j.get('ecu',''),notes=j.get('notes',''))
        p.versions=j.get('versions',{'Working':[]}); p.bookmarks={str(k):int(v) for k,v in j.get('bookmarks',{}).items()}; p.custom_maps=j.get('custom_maps',[]); p.property_overrides=j.get('property_overrides',{})
        target=j.get('current_version','Working')
        if target=='Ori': p.working=bytearray(p.original)
        elif target in p.versions: p.working=apply_runs(p.original,p.versions[target])
        else: target='Working'; p.working=apply_runs(p.original,p.versions.get('Working',[]))
        p.current_version=target; p.undo_stack.clear(); p.redo_stack.clear(); p.project_path=path
        return p
