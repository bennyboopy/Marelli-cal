from __future__ import annotations
from dataclasses import dataclass
from math import sqrt
import heapq

@dataclass
class AxisCandidate:
    address:int
    count:int
    minimum:int
    maximum:int
    direction:str
    score:float

@dataclass
class MapCandidate:
    address:int
    rows:int
    cols:int
    bits:int
    signed:bool
    score:float
    evidence:str

    @property
    def count(self): return self.rows*self.cols
    @property
    def byte_len(self): return self.count*(self.bits//8)

@dataclass
class SimilarBlock:
    address:int
    correlation:float
    scale:float
    offset:float
    rmse:float
    score:float


def find_parallel_blocks(data:bytes|bytearray,address:int,length:int,max_results:int=100)->list[int]:
    if length<=0:return []
    block=bytes(data[address:address+length])
    if len(block)!=length:return []
    hay=bytes(data); out=[]; start=0
    while len(out)<max_results:
        i=hay.find(block,start)
        if i<0:break
        if i!=address:out.append(i)
        start=i+1
    return out


def _words_be(data:bytes|bytearray,start:int,end:int):
    end=min(end,len(data)); start=max(0,start+(start&1))
    vals=[]
    for a in range(start,end-1,2): vals.append((a,int.from_bytes(data[a:a+2],'big')))
    return vals


def find_axis_candidates(data:bytes|bytearray,start:int=0x1C0000,end:int=0x200000,min_count:int=6,max_count:int=32,max_results:int=250)->list[AxisCandidate]:
    words=_words_be(data,start,end); out=[]; i=0
    while i<len(words)-min_count:
        # Do not absorb long constant padding into an otherwise monotonic axis.
        # Start at the first transition; a single leading zero remains possible
        # and is valid for many real calibration axes.
        if words[i][1] == words[i+1][1]:
            i += 1
            continue
        a0,v0=words[i]; j=i+1; direction=0
        while j<len(words) and j-i<max_count:
            prev=words[j-1][1]; cur=words[j][1]
            if cur==prev: j+=1; continue
            d=1 if cur>prev else -1
            if direction==0: direction=d
            elif d!=direction: break
            j+=1
        n=j-i
        if n>=min_count and direction:
            vals=[x[1] for x in words[i:j]]; span=max(vals)-min(vals); unique=len(set(vals))
            if span>5 and unique>=max(min_count-1,int(n*.70)):
                smooth=sum(abs(vals[k]-vals[k-1]) for k in range(1,n))
                score=(unique/n)*10 + min(n,20)/5 + (1 if smooth and span/smooth>.35 else 0)
                out.append(AxisCandidate(a0,n,min(vals),max(vals),'up' if direction>0 else 'down',score))
                i=j-1
        i+=1
    out.sort(key=lambda x:(-x.score,-x.count,x.address))
    return out[:max_results]


def linear_selection_geometry(start_index:int,end_index:int,row_width:int)->dict:
    """Describe a continuous raw-finder selection without inventing row strides.

    If the selection is exactly one visual row, return 1 x N. If it spans whole
    visual rows and starts/ends on row boundaries, preserve the finder width.
    Otherwise fall back to 1 x N so the resulting map is byte-contiguous.
    """
    width=max(1,int(row_width)); lo=min(int(start_index),int(end_index)); hi=max(int(start_index),int(end_index)); count=hi-lo+1
    sr,sc=divmod(lo,width); er,ec=divmod(hi,width)
    if sr==er:
        return {'start_index':lo,'end_index':hi,'count':count,'rows':1,'cols':count,'clean_rect':True}
    if sc==0 and ec==width-1 and count%width==0:
        return {'start_index':lo,'end_index':hi,'count':count,'rows':count//width,'cols':width,'clean_rect':True}
    return {'start_index':lo,'end_index':hi,'count':count,'rows':1,'cols':count,'clean_rect':False}


def _decode_sequence(data:bytes|bytearray,start:int,count:int,bits:int=16,signed:bool=False,byte_order:str='big')->list[int]:
    step=bits//8
    if start<0 or count<=0 or start+count*step>len(data): return []
    order='little' if str(byte_order).lower().startswith('l') else 'big'
    return [int.from_bytes(data[start+i*step:start+(i+1)*step],order,signed=signed) for i in range(count)]


def _corr(a:list[float],b:list[float])->float:
    if len(a)!=len(b) or len(a)<2:return 0.0
    ma=sum(a)/len(a); mb=sum(b)/len(b)
    va=sum((x-ma)**2 for x in a); vb=sum((x-mb)**2 for x in b)
    if va<=0 or vb<=0:return 0.0
    return sum((x-ma)*(y-mb) for x,y in zip(a,b))/sqrt(va*vb)


def _affine_fit(x:list[float],y:list[float])->tuple[float,float,float]:
    """Least-squares y ~= scale*x + offset and resulting RMSE."""
    if len(x)!=len(y) or not x:return 1.0,0.0,float('inf')
    mx=sum(x)/len(x); my=sum(y)/len(y); den=sum((v-mx)**2 for v in x)
    scale=(sum((a-mx)*(b-my) for a,b in zip(x,y))/den) if den else 0.0
    offset=my-scale*mx
    rmse=sqrt(sum((scale*a+offset-b)**2 for a,b in zip(x,y))/len(x))
    return scale,offset,rmse


def find_similar_blocks(data:bytes|bytearray,address:int,count:int,bits:int=16,signed:bool=False,byte_order:str='big',start:int=0x1C0000,end:int=0x200000,min_correlation:float=.90,max_results:int=50)->list[SimilarBlock]:
    """Find same-length blocks with a similar *shape*, not just identical bytes.

    Search is structural only.  A high correlation means the sampled/full raw
    values have a similar profile after an affine fit; it does not imply the
    same ECU function.
    """
    step=max(1,bits//8); end=min(end,len(data)); start=max(0,start-(start%step))
    target=_decode_sequence(data,address,count,bits,signed,byte_order)
    if len(target)!=count or count<2:return []
    if max(target)==min(target):
        return [SimilarBlock(a,1.0,1.0,0.0,0.0,100.0) for a in find_parallel_blocks(data,address,count*step,max_results)]
    sample_n=min(24,count)
    idx=sorted(set(round(i*(count-1)/max(1,sample_n-1)) for i in range(sample_n)))
    ts=[float(target[i]) for i in idx]
    candidates=[]
    last=end-count*step
    # Keep a bounded heap of prefilter candidates so large maps remain responsive.
    for a in range(start,last+1,step):
        if a==address or not (a+count*step<=address or a>=address+count*step):continue
        vals=[]; ok=True
        for i in idx:
            off=a+i*step
            if off+step>end:ok=False;break
            vals.append(float(int.from_bytes(data[off:off+step],'little' if str(byte_order).lower().startswith('l') else 'big',signed=signed)))
        if not ok or max(vals)==min(vals):continue
        c=_corr(ts,vals)
        if c<min_correlation:continue
        item=(c,a)
        if len(candidates)<max_results*8:heapq.heappush(candidates,item)
        elif c>candidates[0][0]:heapq.heapreplace(candidates,item)
    out=[]
    for sample_corr,a in sorted(candidates,reverse=True):
        vals=[float(v) for v in _decode_sequence(data,a,count,bits,signed,byte_order)]
        c=_corr([float(v) for v in target],vals)
        if c<min_correlation:continue
        scale,offset,rmse=_affine_fit([float(v) for v in target],vals)
        rng=max(vals)-min(vals) or 1.0
        score=100.0*c-max(0.0,min(25.0,25.0*rmse/rng))
        out.append(SimilarBlock(a,c,scale,offset,rmse,score))
    out.sort(key=lambda x:(-x.score,-x.correlation,x.address))
    return out[:max_results]


def _table_score(vals:list[int],rows:int,cols:int)->tuple[float,str]:
    if not vals or len(vals)!=rows*cols:return 0.0,'invalid'
    unique=len(set(vals)); rng=max(vals)-min(vals)
    if unique<max(3,int(len(vals)*.06)) or rng<4:return 0.0,'constant/low range'
    extremes=sum(1 for v in vals if v in (0,0xFFFF,0xFFFE)) / len(vals)
    if extremes>.70:return 0.0,'padding-like'
    diffs=[]
    if cols>1:
        for r in range(rows):
            base=r*cols
            diffs.extend(abs(vals[base+c]-vals[base+c-1]) for c in range(1,cols))
    if rows>1:
        for r in range(1,rows):
            diffs.extend(abs(vals[r*cols+c]-vals[(r-1)*cols+c]) for c in range(cols))
    mean_diff=(sum(diffs)/len(diffs)) if diffs else rng
    smooth=max(0.0,1.0-min(1.0,mean_diff/(rng or 1)))
    unique_ratio=min(1.0,unique/max(1,len(vals)))
    score=25*smooth+8*unique_ratio+4*(1-extremes)+min(8,len(vals)/80)
    return score,f'smooth={smooth:.2f}, unique={unique}/{len(vals)}, range={rng}'


def find_map_candidates(data:bytes|bytearray,start:int=0x1C0000,end:int=0x200000,max_results:int=200)->list[MapCandidate]:
    """Rank structural 1D/2D calibration candidates around monotonic axes.

    The scanner intentionally does not assign ECU names or units.  It uses
    monotonic axes, common calibration dimensions, proximity and table
    smoothness to rank regions that deserve manual review.
    """
    end=min(end,len(data)); axes=find_axis_candidates(data,start,end,min_count=6,max_count=32,max_results=500)
    common=(8,9,12,14,16,20,24)
    seen={};
    def add(addr,rows,cols,axis_bonus,evidence):
        if rows<1 or cols<1 or rows*cols>1024:return
        n=rows*cols; bl=n*2
        if addr<start or addr+bl>end or addr&1:return
        vals=_decode_sequence(data,addr,n,16,False,'big')
        base,why=_table_score(vals,rows,cols)
        if base<=0:return
        geom_bonus=(5.0 if rows in common else -2.0)+(5.0 if cols in common else -2.0)
        score=base+axis_bonus+geom_bonus
        if max(vals)-min(vals)>60000:score-=4.0
        key=(addr,rows,cols)
        cand=MapCandidate(addr,rows,cols,16,False,score,evidence+'; '+why)
        if key not in seen or seen[key].score<score:seen[key]=cand
    # Axis-adjacent curves and tables.  Search both before and after because
    # calibration packages use both layouts.
    for ax in axes:
        ax_end=ax.address+ax.count*2
        for addr in (ax_end,ax.address-ax.count*2):
            add(addr,1,ax.count,8.0,f'1D adjacent to {ax.count}-pt axis @0x{ax.address:X}')
        for other_count in common:
            n=ax.count*other_count; bl=n*2
            for addr in (ax_end,ax.address-bl):
                add(addr,other_count,ax.count,6.0,f'{ax.count}-pt axis @0x{ax.address:X}; common companion {other_count}')
                add(addr,ax.count,other_count,5.5,f'{ax.count}-pt axis @0x{ax.address:X}; common companion {other_count} transposed')
    # Closely located axis pairs are stronger evidence of a 2D table package.
    by_addr=sorted(axes,key=lambda a:a.address)
    for i,a in enumerate(by_addr):
        for b in by_addr[i+1:i+24]:
            distance=b.address-a.address
            if distance>0x1000:break
            for rows,cols in ((b.count,a.count),(a.count,b.count)):
                bl=rows*cols*2; after=max(a.address+a.count*2,b.address+b.count*2); before=min(a.address,b.address)-bl
                add(after,rows,cols,13.0,f'nearby axes {a.count}@0x{a.address:X} + {b.count}@0x{b.address:X}')
                add(before,rows,cols,11.0,f'table before nearby axes {a.count}@0x{a.address:X} + {b.count}@0x{b.address:X}')
    out=sorted(seen.values(),key=lambda x:(-x.score,x.address,x.rows*x.cols))
    # Suppress near-duplicate hypotheses at exactly the same address by keeping
    # the highest-ranked few geometries only.
    counts={}; filtered=[]
    for c in out:
        if counts.get(c.address,0)>=3:continue
        counts[c.address]=counts.get(c.address,0)+1; filtered.append(c)
        if len(filtered)>=max_results:break
    return filtered
