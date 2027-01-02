import json,pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parents[1]))
from register import load,validate
def test_orders():
 d=load(); assert validate(d); assert len(d["orders"])>=15
def test_prompts():
 p=pathlib.Path(__file__).parents[1]/"prompts"; assert len(list(p.glob("*.md")))==8
def test_no_secret_words():
 t=(pathlib.Path(__file__).parents[1]/"orders.json").read_text().lower(); assert "password:" not in t and "api_key" not in t
