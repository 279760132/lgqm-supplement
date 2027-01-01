"""用三个固定版本核对角色对话、剧中剧及报道自称，不代填遮字。"""
import hashlib
from pathlib import Path
import subprocess
import sys
import re
import unicodedata

W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
title='临高时报头版头条：熊文灿等7名甲级战犯伏法认罪'


def raw(p,digest):
    b=p.read_bytes()
    assert hashlib.sha256(b).hexdigest()==digest
    return b.decode('utf-8-sig').splitlines()


def norm(t):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())


def check(original,private):
    p=Path(private)
    d=next((p/'library').glob('*官坛六辑/分书/S0102 *'))
    e=next((p/'library').glob('*官坛三辑/分书/S0633 *'))
    a=raw(d/'02 校读正文.txt','e09efe8d3b62b60a3e7e9550d98d0cdb824a05b2f9e35f8db8e2d31ae6baa5f3')
    b=raw(e/'02 校读正文.txt','4c11c16f1d0d113ed526dd71f5c4f069d3a368a25b0e3afc06c1ac3c5f4ff887')
    c=raw(p/'cloud/037/S0775/02 整理正文.txt','d29d8786b9de593f6ac37de641cff78397b115b5be84d85072bf87819e13b5bb')
    for home,text,no,digest,pairs in [
        (d,a,4,'97b7f2eb4040e011a5150e1581d1770cb5e98b8e54a7de0d09c1123afb313adc',[(89,501),(91,503),(93,505),(95,507)]),
        (e,b,1,'c0a02952512899ebf32a5ccacc9edb6ec6a2521c623972b91527246b98a1204e',[(29,29)]),
        (e,b,4,'817688ffcb690fe3f5e1e11331676b6e775191b5457203dd2d43f40a512226f8',[(33,121)]),
        (e,b,5,'107c49ddc80a161fca0586e78ab3a6a0dbd5d22876a8fe23e3cb67f5b84e3851',[(1,127),(3,129)])]:
        z=raw(next((home/'分件').glob(f'{no:03d} *.txt')),digest)
        assert all(z[i-1]==text[j-1] for i,j in pairs)
    assert a[502][6:8]=='**' and '陛下之过' in a[500] and '贪腐无能' in a[504]
    assert all('励精图治' in x and '勤俭爱民' in x for x in (a[504],a[506]))
    assert '天灾人祸' in b[28] and b[28][296:298]=='**'
    assert '海龙兽' in b[120] and '海龙兽' in b[126]
    assert b[120][222:224]=='决战' and b[126][65:67]=='**' and b[128][318:320]=='决战'
    assert '火器少女' in b[128]
    w=subprocess.check_output(['git','-C',original,'show',W+':data/wikitext/'+title+'.txt']).decode().splitlines()
    assert all(norm(c[j-1])==norm(w[i-1]) for i,j in ((40,1),(58,17),(62,19),(68,25),(70,27),(72,29)))
    assert '临高时报' in w[10] and '启明星报' in w[39] and '临高时间' in w[61]
    assert w[61].count('省缺待定')==2 and w[61].count('同上')==1
    assert all('创造一个新的时代' in w[j-1] for j in (58,70,72))
    assert w[71][302:304]==c[28][296:298]=='**'
    print('S0102、S0633、S0775 14处对照通过，四处双星未动')


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=3:
        raise SystemExit('python3 check-context-094.py 原书库 私存库')
    check(*sys.argv[1:])
