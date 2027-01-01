"""离线复核。参数：私存、旧书库，第三项可给回执文件。"""
import csv, hashlib, json, re, sys, subprocess
from pathlib import Path
if not __debug__: raise SystemExit('请启用断言')
OLD='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def sha(x):return hashlib.sha256(x if isinstance(x,bytes) else x.encode()).hexdigest()
def verify(v,o,r=None):
    rows=[['编号','旧书库题名','署名','原帖行','原始地址','查询原址','可用性回执','回执规范JSON_SHA256','对照选本SHA256']]
    sig=[['编号','107正文行','列','星数','旧页行','旧页列','整行SHA256','现字连读','同篇无星相邻字行列','处置']]
    receipts=json.loads((r or (v/'cloud/193/receipts-193.json')).read_text())
    assert len(receipts)==3
    for (key,title,author,f),record in zip([
        ('S0863','图片也会删，好智能呀','springwood1987','102/S0863/00 存本.txt'),
        ('2178','元老院的黑历史','1452696488','003/2178/02 整理正文.txt'),
        ('2318','女归化民的新生','云北','107/2318/02 整理正文.txt')],receipts):
        t=['']+subprocess.check_output(['git','-C',str(o),'show',f'{OLD}:data/wikitext/{title}.txt']).decode().splitlines()
        b=(v/'cloud'/f).read_bytes()
        a=['']+b.decode().splitlines()
        assert t[10].split('=')[-1].strip()==author
        orig=re.search(r'https?://tieba\.baidu\.com/p/\d+[^\s]*',t[11])[0]
        url=re.sub(r'^http:','https:',orig.split('?')[0])
        assert record==dict(url=url,archived_snapshots={})
        rows.append([key,title,author,11,orig,url,'未返回快照',sha(json.dumps(record,sort_keys=True,separators=(',',':'))),sha(b)])
        if key=='S0863':assert a[5][83]=='*'
        if key=='2178':assert '黑历史八十四' in a and '黑历史八十五' not in a and '黑历史八十六' in a
    lines={19:58,21:60,25:64,39:80,171:233,543:717,553:727,555:729,591:769,1101:1308,1113:1320,1131:1338}
    assert [n for n,l in enumerate(a) if '*' in l]==list(lines)
    for n,j in lines.items():
        assert a[n]==t[j]
        for m in re.finditer(r'\*+',a[n]):
            pos=m.start()+1
            size=len(m[0]);word='';matches=[]
            if size==1:
                word=a[n][pos-2]+a[n][pos]
                assert word=={(19,121):'解放',(39,58):'警察',(39,64):'老鸨',(171,51):'牛郎'}[n,pos]
                matches=[f'{i}行{q.start()+1}列' for i,s in enumerate(a) for q in re.finditer(word,s)]
                note='同篇有连续写法，按词中间隔校读' if matches else '同篇无连续写法，仅记编辑建议'
            else:note='无未遮见证，不动'
            sig.append([key,n,pos,size,j,pos,sha(a[n]),word,'、'.join(matches),note])
    assert [sum(s[3]==i for s in sig[1:])for i in [1,2,3]]==[4,10,1]
    return {'originals':rows,'singles':sig}

if __name__=='__main__':
    for name,rows in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name+'-193.csv').open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,s))for s in rows]
    print('核三条原址与15处星号通过')
