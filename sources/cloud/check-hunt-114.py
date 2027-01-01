"""无网络，只读对照 S0883、S0783 与两处外部见证，不输出正文。"""
import argparse
import csv
import difflib
import hashlib
import io
import json
import re
import subprocess
from pathlib import Path

BASE='9df216b94733202a8593920ff8c958b63aa9bfde'
NC='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'


def git(root,ref,path):
    return subprocess.check_output(['git','-C',str(root),'show',ref+':'+path]).decode('utf-8-sig')


def sha(x):
    return hashlib.sha256(x.encode()).hexdigest()


def common(a,b):
    x,y=[re.sub('[^一-龥]','',s) for s in (a,b)]
    t=difflib.SequenceMatcher(None,x,y,autojunk=False).find_longest_match()
    return t.a+1,t.b+1,t.size


def verify(pri,pub,north,en=None,cn=None):
    def table(path):
        return list(csv.DictReader(io.StringIO(git(pub,BASE,path))))
    p={r['编号']:r for r in table('production/list.csv')}
    for k in ('S0883','S0783'):
        assert p[k]['已生成音频']=='未见'
    assert p['S0785']['已生成音频']=='是'
    assert p['S0883']['可开始制作']=='待核' and p['S0783']['可开始制作']=='是'
    first=Path(pri)/'cloud/110/S0883'
    a=(first/'02 整理正文.txt').read_text()
    assert sha(a)=='9525cb7fa9f51a4665335bff21c0073333490b7989809a434dde919c43a1d92b'
    assert a[137:141]=='跑步出来' and a.strip() in (first/'原发文/1650547.txt').read_text()
    f=git(north,NC,'content/beichao/74770.md').splitlines()
    assert 'nangi' in f[795] and '2012-10-16' in f[795] and f[797].strip()==a.strip()
    item=next(r for r in table('sources/cloud/early-items-058.csv') if (r['编号'],r['期'],r['原号'])==('S0783','2','7'))
    assert item['选稿行']=='125–131' and item['判断']=='选'
    b='\n'.join((Path(pri)/'cloud/058/S0783/02 整理正文.txt').read_text().splitlines()[124:131])
    assert sha(b)=='0a1b67297c1c46b3eb676ae4b84d85e235d8e2f1c54e937caaffa26e2c1856fb'
    c='\n'.join(git(north,NC,'content/beichao/743722.md').splitlines()[109:116])
    assert sha(c)=='95901b16f3d009199b7e478812718a40d361b99a52c9628f3cb433cf8accd705'
    assert '1'+b.replace('“','"')==c and common(a,b)==(141,179,4)
    assert all(w not in b for w in ('跑步出来','跑不出来'))
    if en:
        z=Path(en).read_text()
        if 'html' in z.lower():
            z='\n'.join(z.splitlines()[44:59])
        assert sha(z)=='6bbec488955ffe41fb58cb8e5e23b22afb592e0c823c342c7f657ca61d953dd9'
        assert all(w in z for w in ['CIA','FBI','LAPD','burn the forest','bear','rabbit'])
    if cn:
        z=Path(cn).read_text()
        if len(z.splitlines())>=147:
            z=json.loads(z.splitlines()[146].strip().rstrip(','))
        assert sha(z)=='67d4ebbabcab857a460246db07b4c4ec6bffac4998f31f0c7ed66080e415d1fc'
        assert common(a,z)==(149,209,3) and common(b,z)==(115,127,64)
    print('S0883、S0783 两稿四行定位通过，最长连续同文4字，已验英文、中文外证',bool(en),bool(cn))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('pri','pub','north','--en','--cn'):
        p.add_argument(name,type=Path)
    verify(**vars(p.parse_args()))
