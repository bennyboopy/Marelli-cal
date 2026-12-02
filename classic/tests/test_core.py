from pathlib import Path
import sys, json, unittest, tempfile
HERE=Path(__file__).resolve(); CLASSIC=HERE.parents[1]; ROOT=HERE.parents[2]
sys.path.insert(0,str(CLASSIC))
from mm8gmc_core import *
STOCK=Path('/mnt/data/55236518 original(1).bin')
TUNED=Path('/mnt/data/55236518(1).Bin')

class CoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock=STOCK.read_bytes(); cls.tuned=TUNED.read_bytes()
    def test_target_and_checksum(self):
        self.assertTrue(strict_target(self.stock)); self.assertTrue(strict_target(self.tuned)); self.assertTrue(checksum_status(self.stock)[0]); self.assertTrue(checksum_status(self.tuned)[0])
    def test_checksum_repair(self):
        b=bytearray(self.stock); b[0x1E11B6]^=1; self.assertFalse(checksum_status(b)[0]); c=correct_checksum(b); self.assertTrue(checksum_status(c)[0])
    def test_rev15_values(self):
        defs={m.uid:m for m in builtin_rev15_delta()}
        self.assertEqual(read_map(self.stock,defs['0x5032']),[5872]); self.assertEqual(read_map(self.stock,defs['0x5037']),[500,650,650,500,650]); self.assertEqual(read_map(self.stock,defs['0x5036'])[-2:],[-25,-50]); self.assertEqual(read_map(self.stock,defs['0x5039']),[6500]); self.assertEqual(read_map(self.tuned,defs['0x5039']),[6800])
    def test_dtc_mask_fail_closed(self):
        states={r['code']:dtc_state(self.stock,r) for r in DTC_RULES}; self.assertTrue(all(v=='active' for v in states.values()))
        m=mask_dtcs(self.stock,[r['code'] for r in DTC_RULES]); self.assertTrue(all(dtc_state(m,r)=='masked' for r in DTC_RULES)); self.assertFalse(checksum_status(m)[0]); self.assertTrue(checksum_status(correct_checksum(m))[0])
        bad=bytearray(self.stock); off=int(DTC_RULES[0]['address'],16); bad[off+4]^=1
        with self.assertRaises(ValueError): mask_dtcs(bad,['P0420'])
    def test_compare(self):
        r=compare_bytes(self.stock,self.tuned); self.assertGreater(r['changed_bytes'],0); self.assertIsNotNone(r['first'])
    def test_native_54_catalog(self):
        maps=native_rev15_catalog()
        self.assertEqual(len(maps),54); self.assertEqual(len({m.uid for m in maps}),54)
        for m in maps:
            self.assertLessEqual(m.address+m.byte_len,len(self.stock),m.uid)
            self.assertEqual(len(read_map(self.stock,m)),m.count,m.uid)
        by={m.uid:m for m in maps}
        self.assertEqual(read_map(self.stock,by['0x5025']),[14950])
        self.assertEqual(engineer(14950,by['0x5025'].equation),14.95)
        self.assertEqual(read_map(self.stock,by['0x5026']),[1028,160,160,-160,288,960])
        self.assertEqual(read_map(self.stock,by['0x502D']),[1])
        self.assertEqual(read_map(self.stock,by['0x5036'])[-2:],[-25,-50])
        changed=[m.uid for m in maps if read_map(self.stock,m)!=read_map(self.tuned,m)]
        self.assertEqual(changed,['0x5001','0x5003','0x5010','0x5011','0x5013','0x501C','0x501F','0x5039'])
    def test_affine_equations(self):
        self.assertAlmostEqual(engineer(100,'X*0.1+2'),12.0)
        self.assertAlmostEqual(engineer(100,'X/10-3'),7.0)
        self.assertAlmostEqual(engineer(100,'X+2.5'),102.5)
    def test_xdf_parser_minimal(self):
        xml='''<XDFFORMAT><XDFHEADER><CATEGORY index="0x0" name="Fuel"/></XDFHEADER><XDFTABLE uniqueid="0x1"><title>T</title><CATEGORYMEM category="0x0"/><XDFAXIS id="z"><EMBEDDEDDATA mmedaddress="0x100" mmedelementsizebits="16" mmedrowcount="2" mmedcolcount="3" mmedtypeflags="0x01"/><units>deg</units><MATH equation="X*0.0625"/></XDFAXIS></XDFTABLE></XDFFORMAT>'''
        with tempfile.NamedTemporaryFile('w',suffix='.xdf',delete=False) as f:f.write(xml); name=f.name
        m=load_xdf(name)[0]; self.assertEqual((m.address,m.rows,m.cols,m.signed),(0x100,2,3,True)); self.assertEqual(engineer(16,m.equation),1.0)

if __name__=='__main__': unittest.main()
