from pathlib import Path
import re,sys,unicodedata,os
def nm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def pack(raw):return '\n\n'.join(s for n,s in raw)+'\n'
def grab(t):
 return [[(i,x.split('<!--')[0].strip().strip('=').strip())for i,x in enumerate(t,1) if a<=i<=b and x.strip() and not x.startswith('<') and x.strip() not in ('{{quote|','}}')]for a,b in [(899,1126),(1134,1405),(1416,1421)]]
if __name__=='__main__':
    import hashlib,csv,subprocess
    if not __debug__:raise SystemExit('请启用断言')
    old,v=map(Path,sys.argv[1:])
    t=subprocess.check_output(['git','-C',old,'show','a4f7b3385a6ddd115abd1633f8e205a67c60076f:data/wikitext/在临高启明同人系列.txt']).decode().splitlines()
    hist,=(v/'library').glob('*总集/历史底稿/22xx/2278 *txt')
    b=hist.read_text().splitlines()
    base=v/'cloud/131/2278-06-03'
    a,c,n=grab(t)
    assert (len(a),len(c),len(n))==(107,114,3)
    with Path(__file__).with_name('align-131.csv').open(encoding='utf-8-sig')as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==224
    for i,((pos,s),r) in enumerate(zip(a+c+n,rows)):
        line=747+i*2
        assert int(r['旧页行'])==pos and int(r['总集行'])==line and nm(s)==nm(b[line-1])
        assert all(r[field]==hashlib.sha256(data.encode()).hexdigest()for data,field in ((t[pos-1],'原行SHA256'),(b[line-1],'总集行SHA256')))
    assert (base/'00 存本.txt').read_text()=='\n'.join(t[898:1421])+'\n'
    assert (base/'02 整理正文.txt').read_text()==pack(a)+pack(c)
    assert all((base/'分章'/f'{i:03}.txt').read_text()==pack(ps)for i,ps in enumerate([a,c],1))
    assert all((base/'附录'/f'{i:03}.txt').read_text()==s+'\n'for i,(_,s)in enumerate(n,1))
    assert [p for p,s in c if 1344<p<1401 and t[p-2].startswith('{{quote')]==[1347,1362,1374,1386,1397]
    print('224段旧页与总集归一核对通过，五处留言留在正文')
