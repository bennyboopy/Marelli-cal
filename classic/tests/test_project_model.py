import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from project_model import *
from map_scanner import *

class ProjectModelTests(unittest.TestCase):
    def test_runs_roundtrip(self):
        a=bytes(range(32)); b=bytearray(a); b[2:5]=b'abc'; b[20]=99
        self.assertEqual(bytes(apply_runs(a,make_runs(a,b))),bytes(b))
    def test_undo_redo(self):
        p=ProjectModel(bytes([0]*16)); self.assertEqual(p.patch_bytes('x',[(2,10),(3,11)]),2); self.assertEqual(p.working[2:4],b'\x0a\x0b')
        self.assertEqual(p.undo(),'x'); self.assertEqual(p.working[2:4],b'\x00\x00'); self.assertEqual(p.redo(),'x'); self.assertEqual(p.working[2:4],b'\x0a\x0b')
    def test_versions(self):
        p=ProjectModel(bytes([0]*16)); p.patch_bytes('x',[(4,9)]); p.save_snapshot('Tune1'); p.create_version('Tune2',False); self.assertEqual(p.working[4],0); p.switch_version('Tune1'); self.assertEqual(p.working[4],9)
    def test_project_file(self):
        with tempfile.TemporaryDirectory() as td:
            td=Path(td); src=td/'a.bin'; src.write_bytes(bytes([7])*64); p=ProjectModel(src.read_bytes(),source_path=src); p.patch_bytes('x',[(8,9)]); p.save_snapshot('Tune'); f=td/'x.mcalproj'; p.save(f); q=ProjectModel.load(f); self.assertEqual(q.working[8],9)
    def test_parallel(self):
        d=b'xxABCDyyABCDzz'; self.assertEqual(find_parallel_blocks(d,2,4),[8])
    def test_selection_geometry(self):
        self.assertEqual(linear_selection_geometry(0,15,16),{'start_index':0,'end_index':15,'count':16,'rows':1,'cols':16,'clean_rect':True})
        self.assertEqual(linear_selection_geometry(0,31,16)['rows'],2)
        g=linear_selection_geometry(3,20,16); self.assertEqual((g['rows'],g['cols'],g['clean_rect']),(1,18,False))
    def test_axis_scan(self):
        d=bytearray(512); vals=[100,200,300,400,500,600,700,800]
        for i,v in enumerate(vals):d[100+i*2:102+i*2]=v.to_bytes(2,'big')
        got=find_axis_candidates(d,80,160,min_count=6,max_results=20); self.assertTrue(any(x.address in (98,100) for x in got))

if __name__=='__main__':unittest.main()

class Workflow182Tests(unittest.TestCase):
    def test_version_data_is_detached(self):
        p=ProjectModel(bytes([0]*32)); p.patch_bytes('a',[(5,9)]); p.save_snapshot('TuneA'); p.create_version('TuneB',False)
        self.assertEqual(p.version_data('Ori')[5],0); self.assertEqual(p.version_data('TuneA')[5],9); self.assertEqual(p.version_data('Current')[5],0)
        x=p.version_data('TuneA'); x[5]=1; self.assertEqual(p.version_data('TuneA')[5],9)
    def test_similarity_search_affine_pair(self):
        d=bytearray(1024); a=[10,20,35,50,70,95,120,150]
        b=[v*2+5 for v in a]
        for i,v in enumerate(a):d[100+i*2:102+i*2]=v.to_bytes(2,'big')
        for i,v in enumerate(b):d[400+i*2:402+i*2]=v.to_bytes(2,'big')
        got=find_similar_blocks(d,100,len(a),16,False,'big',0,1024,.98,20)
        hit=next(x for x in got if x.address==400)
        self.assertGreater(hit.correlation,.999); self.assertAlmostEqual(hit.scale,2.0,places=4); self.assertAlmostEqual(hit.offset,5.0,places=4)
    def test_map_candidate_scanner_synthetic(self):
        d=bytearray(4096)
        # x axis 8 values then a smooth 8x8 table adjacent to a second 8-value axis.
        x=[100,200,300,400,500,600,700,800]; y=[1000,1500,2000,2500,3000,3500,4000,4500]
        for i,v in enumerate(x):d[400+i*2:402+i*2]=v.to_bytes(2,'big')
        for i,v in enumerate(y):d[416+i*2:418+i*2]=v.to_bytes(2,'big')
        base=432
        vals=[]
        for r in range(8):
            for c in range(8):vals.append(1000+r*80+c*12)
        for i,v in enumerate(vals):d[base+i*2:base+i*2+2]=v.to_bytes(2,'big')
        got=find_map_candidates(d,300,800,50)
        self.assertTrue(any(x.address==base for x in got),[(x.address,x.rows,x.cols,x.score) for x in got[:10]])
