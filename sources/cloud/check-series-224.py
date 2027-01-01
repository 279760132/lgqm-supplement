"""核官坛秘闻录与已制早餐选本。参数为公库根及金城宾馆整稿路径。"""
import re,unicodedata,csv,sys,hashlib
from pathlib import Path
from difflib import SequenceMatcher
p,f=map(Path,sys.argv[1:])
def norm(b):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',b.decode()).casefold())
a=f.read_bytes();b=(p/'sources/cloud/text/2206/manuscript.txt').read_bytes()
assert hashlib.sha256(a).hexdigest().startswith('72be53624c4f') and hashlib.sha256(b).hexdigest().startswith('992bd3ff079a')
r,=[x for x in csv.DictReader((p/'production/list.csv').open(encoding='utf-8-sig'))if x['编号']=='2206']
assert r['已生成音频']=='是' and '早餐'in r['作品']
z=SequenceMatcher(None,norm(a),norm(b),autojunk=False).find_longest_match()
assert z.size==5;print('S0237与2206最长连续归一同文5字')
