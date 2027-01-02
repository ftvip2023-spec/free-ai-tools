import json,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."))
import world_earning as w
def test_counts(): assert len(w.DATA["categories"])==24 and len(w.DATA["raastay"])==72
def test_levels():
    for lv in ["aasan","darmiyana","mushkil"]:
        assert sum(1 for p in w.DATA["raastay"] if p["mushkil"]==lv)==24
def test_fields(): assert all(p["pehla_qadam"] and p["seekhna"] and p["fees_lena"] and p["scam_check"] for p in w.DATA["raastay"])
def test_gate(): assert w.gate(96)=="FINAL" and "REDO" in w.gate(90) and "REDO" in w.gate(99,True)
def test_no_guarantee(): assert all("guarantee koi nahi" in p["earning_range"] for p in w.DATA["raastay"])
