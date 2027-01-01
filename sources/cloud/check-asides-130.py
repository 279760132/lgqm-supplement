"""参数为只读旧书库和私存库。逐段核对第四篇与旧总集，不输出正文。"""
from pathlib import Path
import sys,hashlib,csv,subprocess,re,unicodedata
def nm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def selections(t):
 def clean(x):return x.split('<!--')[0].strip().strip('=').replace("''",'')
 def pack(s):return '\n\n'.join(s)+'\n'
 raw=[(i,clean(s)) for i,s in enumerate(t,1) if 491<=i<=687 and s.strip() and not s.startswith('<')]
 assert t[687][15:17]=='，“'and t[687][-1]=='”'
 raw.append((688,t[687][:15]+'。'))
 assert len(raw)==82
 a1=[(n,s)for n,s in raw if n in (497,545,579)]
 parts=[pack([s for n,s in raw if a<=n<=b and (n,s) not in a1]) for a,b in [(491,608),(614,688)]]
 return raw,a1,parts
if __name__=='__main__':
    if not __debug__: raise SystemExit('请启用断言')
    source,private=map(Path,sys.argv[1:])
    t=subprocess.check_output(['git','-C',source,'show','a4f7b3385a6ddd115abd1633f8e205a67c60076f:data/wikitext/在临高启明同人系列.txt']).decode().splitlines()
    hist,=(private/'library').glob('*总集/历史底稿/22xx/2278 *txt')
    b=hist.read_text().splitlines()
    d=private/'cloud/130/2278-04'
    raw,notes,parts=selections(t)
    with Path(__file__).with_name('align-130.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==len(raw)==82
    for i,((n,s),row) in enumerate(zip(raw,rows)):
        assert int(row['旧页行'])==n and int(row['总集行'])==411+2*i
        assert nm(s) in nm(b[410+2*i])
        assert hashlib.sha256(t[n-1].encode()).hexdigest()==row['原行SHA256']
        assert hashlib.sha256(b[410+2*i].encode()).hexdigest()==row['总集行SHA256']
    assert (d/'00 存本.txt').read_text()=='\n'.join(t[490:687]+[t[687][:15]])+'\n'
    for i,text in enumerate(parts,1):
        assert (d/'分章'/f'{i:03}.txt').read_text()==text
    for i,(_,text) in enumerate(notes,1):
        assert (d/'附录'/f'{i:03}.txt').read_text()==text+'\n'
    assert ''.join(parts)==(d/'02 整理正文.txt').read_text()
    print('第四篇82段核合，叙事分件和注释可复验')
