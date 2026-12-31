"""核对校读依据、旧帖遮号和选本唯一改字。"""
import csv,hashlib,subprocess,sys,re,unicodedata
from pathlib import Path
from functools import lru_cache
from os.path import commonprefix
base=Path(__file__).resolve().parent
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def rows(f):
    with (base/(f+'.csv')).open(encoding='utf-8-sig')as inp:return list(csv.DictReader(inp))
def sha(t):return hashlib.sha256(t.encode()).hexdigest()
def nm(t):return ''.join(x for x in unicodedata.normalize('NFKC',t).casefold() if x.isalnum())
@lru_cache(None)
def lines(repo,rev,name):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+name]).decode().splitlines()
def main(original,north,private=None):
    def nt(n):return lines(north,N,f'content/beichao/{n}.md')
    def wiki(name):return lines(original,W,'data/wikitext/'+name+'.txt')
    evidence=rows('alignment-091')
    assert len(evidence)==15 and len({tuple(list(x.values())[:3])for x in evidence})==14
    for x in evidence:
        n,i,a,title,j,b,L,R,h,u,*_=x.values()
        t=nt(n)[int(i)-1];w=wiki(title)[int(j)-1]
        assert sha(t)==h and sha(w)==u
        t=t.replace('\\*','*');a=int(a)-1;b=int(b)-1
        assert t[a:a+5]=='二***纪' and w[b:b+5]=='二十一世纪'
        assert len(commonprefix([nm(t[:a])[::-1],nm(w[:b])[::-1]]))==int(L)>=5
        assert len(commonprefix([nm(t[a+5:]),nm(w[b+5:])]))==int(R)>=5
    counts={}
    get=subprocess.check_output(['git','-C',north,'grep','-lF','-e',r'二\*\*\*纪','-e','二十一世纪',N,'--','content/beichao/*.md'])
    for path in get.decode().splitlines():
        for line in nt(Path(path).stem):
            for key in ['二***纪','二十一世纪','二十世纪','十七世纪','21世纪','20世纪']:
                counts[key]=counts.get(key,0)+line.replace('\\*','*').count(key)
    print('含目标写法的帖子数',len(get.splitlines()),counts)
    assert len(get.splitlines())==78 and counts['二***纪']==135 and counts['二十一世纪']==1
    assert '21世纪' in wiki('货贸协议-来自沈阳的风暴')[178]
    x=nt(559554)
    assert x[89].replace('\\*','*')[91:96]=='二***纪' and '十七世纪'in x[99]
    if private:
        d=Path(private)/'cloud'
        a=(d/'024/N0013/02 整理正文.txt').read_text()
        b=(d/'091/N0013/02 整理正文.txt').read_text()
        assert len(a.splitlines())==93
        assert all(nm(t)==nm(x[i+11])for i,t in enumerate(a.splitlines()))
        assert a.count('二***纪')==1 and a.replace('二***纪','二十一世纪')==b
        assert sha(b)==next(x['整理SHA256']for x in rows('editions-091')if x['编号']=='N0013')
    print('十五对出处和十四个原位复验通过')
if __name__=='__main__':
    if not __debug__ or len(sys.argv)not in (3,4):raise SystemExit('python3 check-era-091.py 原书库 北朝备份 [私存库]')
    main(*sys.argv[1:])
