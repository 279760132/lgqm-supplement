"""离线复核。参数为旧书库、北朝备份和按编号保存的 HTML 目录。需要 lxml。"""
from pathlib import Path
from urllib.parse import unquote
import hashlib,csv,sys,unicodedata,re,subprocess
from lxml import html

def digest(b):
    return hashlib.sha256(b).hexdigest()
def norm(t):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def blob(repo,rev,path):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+path])
def audit(original,north,folder):
    here=Path(__file__).resolve().parent
    def read(table):
        with (here/(table+'-129.csv')).open(encoding='utf-8-sig') as f:
            return list(csv.DictReader(f))
    seen=set()
    for row in read('lookups'):
        k=row['编号']
        raw=(Path(folder)/(k+'.tmp')).read_bytes()
        assert digest(raw)==row['HTML散列']
        src=raw.decode()
        assert re.search(r'"wgRevisionId":\s*(\d+)',src)[1]==row['修订号']
        body=html.fromstring(src).get_element_by_id('mw-content-text')
        body=(body.xpath('.//*[@class="mw-parser-output"]') or [body])[0]
        filename=unquote(row['旧页'].split('/wikitext/')[1].split('#')[0])
        w=blob(original,'a4f7b3385a6ddd115abd1633f8e205a67c60076f','data/wikitext/'+filename)
        assert digest(w)==row['旧页散列']
        old=w.decode('utf-8-sig').splitlines()
        flat=''.join(map(norm,old))
        ps=[x for x in body.xpath('.//p') if norm(x.text_content())]
        diff=[x.sourceline for x in ps if norm(x.text_content()) not in flat]
        assert [len(ps),sum(len(norm(x.text_content()))>=20 for x in ps),len(diff)]==[int(row[i]) for i in ['段数','长段数','未整段命中']]
        assert diff==[int(i) for i in row['差异行'].split()]
        for r in read('picture-check'):
            if r['编号']==k:
                pic,=[x for x in body.xpath('.//img') if x.sourceline==int(r['行'])]
                assert digest(pic.get('src').encode())==r['引用SHA256']
        if k=='2785':
            ref=blob(north,'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa','content/beichao/759985.md').decode('utf-8-sig').splitlines()
            texts={x.sourceline:x.text_content().strip() for x in ps}
            keys=set()
            for r in read('variants'):
                a,b,c=[int(r[t]) for t in ['快照行','旧页行','北朝行']]
                parts=(texts[a] if a else '',old[b-1],ref[c-1])
                assert [digest(t.encode()) for t in parts]==[r[t+'散列'] for t in ('快照','旧页','北朝')]
                if a: keys.add(a)
                q,s,t=map(norm,parts)
                if a==845: q=q[:103] if b==620 else q[103:]
                assert r['归一对照']==('同文隔图' if q==s==t else '旧页合北朝' if s==t else '快照合北朝' if q==t else '三本有异')
            assert keys==set(diff)
        seen.add(k)
    assert len(seen)==12
    print('十二页快照、旧页、三本异文及图片引用核对通过')
if __name__=='__main__':
    if not __debug__: raise SystemExit('请启用断言')
    audit(*sys.argv[1:])
