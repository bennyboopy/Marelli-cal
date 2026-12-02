import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from definition_importer import load_a2l
from mm8gmc_core import MapDef, read_map, write_scalar

A2L='''
/begin PROJECT P "test"
 /begin MODULE M "module"
  BYTE_ORDER MSB_FIRST
  /begin RECORD_LAYOUT RL_MAP
    FNC_VALUES 1 UWORD COLUMN_DIR DIRECT
    AXIS_PTS_X 1 UWORD INDEX_INCR DIRECT
  /end RECORD_LAYOUT
  /begin COMPU_METHOD CM_KPA "kpa" RAT_FUNC "%6.1" "kPa"
    COEFFS_LINEAR 0.1 0
  /end COMPU_METHOD
  /begin AXIS_PTS AX_PRESS "pressure" 0x200 IQ RL_MAP 0 CM_KPA 4 0 500
  /end AXIS_PTS
  /begin CHARACTERISTIC TEST_MAP "test map" MAP 0x100 RL_MAP 0 CM_KPA 0 1000
    MATRIX_DIM 4 3
    /begin AXIS_DESCR STD_AXIS IQ CM_KPA 4 0 500
      AXIS_PTS_REF AX_PRESS
    /end AXIS_DESCR
    /begin AXIS_DESCR STD_AXIS RPM CM_KPA 3 0 7000
    /end AXIS_DESCR
  /end CHARACTERISTIC
 /end MODULE
/end PROJECT
'''

class DefinitionImporterTests(unittest.TestCase):
    def test_a2l_map(self):
        with tempfile.NamedTemporaryFile('w',suffix='.a2l',delete=False) as f:
            f.write(A2L); name=f.name
        r=load_a2l(name); self.assertEqual(len(r.maps),1)
        m=r.maps[0]
        self.assertEqual((m.address,m.rows,m.cols,m.bits,m.signed,m.byte_order),(0x100,3,4,16,False,'big'))
        self.assertEqual(m.x.address,0x200); self.assertEqual(m.x.count,4); self.assertEqual(m.x.units,'kPa'); self.assertEqual(m.x.equation,'X*0.1')
        self.assertEqual(m.y.count,3); self.assertEqual(m.editable_policy,'expert_raw')
    def test_unresolved_layout_is_review_required(self):
        a='''/begin CHARACTERISTIC X "x" CURVE 0x300 UNKNOWN 0 NO_COMPU_METHOD 0 1\nMATRIX_DIM 8\n/end CHARACTERISTIC'''
        with tempfile.NamedTemporaryFile('w',suffix='.a2l',delete=False) as f:f.write(a); name=f.name
        r=load_a2l(name); self.assertEqual(r.maps[0].editable_policy,'import_review'); self.assertTrue(r.warnings)
    def test_little_endian_map_support(self):
        b=bytearray(8); b[0:2]=(0x1234).to_bytes(2,'little'); m=MapDef(uid='T',name='T',address=0,rows=1,cols=1,bits=16,byte_order='little')
        self.assertEqual(read_map(b,m),[0x1234]); write_scalar(b,0,16,False,0x4567,'little'); self.assertEqual(read_map(b,m),[0x4567])

if __name__=='__main__':unittest.main()
