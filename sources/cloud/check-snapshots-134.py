"""离线复核。参数为旧书库、北朝备份、授权存档、本轮原始回执与 HTML 所在目录。需要 lxml。"""
import sys,re,csv,hashlib,json,subprocess,unicodedata
from pathlib import Path
from urllib.parse import unquote
from lxml import html
def nm(t):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())
def sha(b):
    return hashlib.sha256(b).hexdigest()
def fingerprint(s):
    return sha(s.encode())
def get(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file])
def verify(original,north,v,folder):
    def rows(name):
        with Path(__file__).with_name(name+'-134.csv').open(encoding='utf-8-sig') as f:
            return list(csv.DictReader(f))
    archive=rows('snapshots')
    assert len(archive)==12
    found=total=0
    for r in archive:
        k=r['编号']
        receipt=(folder/(k+'.json')).read_bytes()
        assert sha(receipt)==r['回执SHA256']
        meta=json.loads(receipt)
        assert meta['url']==r['查找地址']
        if not r['快照']:
            assert not meta['archived_snapshots']
            continue
        found+=1
        url=meta['archived_snapshots']['closest']['url']
        assert url.replace('http://web.archive.org/','https://web.archive.org/')==r['快照']
        raw=(folder/(k+'.tmp')).read_bytes()
        assert sha(raw)==r['网页SHA256']
        src=raw.decode()
        assert re.search(r'"wgRevisionId":\s*(\d+)',src)[1]==r['修订号']
        root=html.fromstring(src).get_element_by_id('mw-content-text')
        b=(root.xpath('.//*[@class="mw-parser-output"]')or[root])[0]
        if k=='S0377':
            f,=v.glob('library/*续校/北朝增补/*/S0377*/02*txt')
            base=f.read_bytes()
        elif k=='S0727':
            base=(v/'cloud/006/S0727/02 整理正文.txt').read_bytes()
        else:
            fn=unquote(r['原档来源'].split('/wikitext/')[1].split('#')[0])
            base=get(original,'a4f7b3385a6ddd115abd1633f8e205a67c60076f','data/wikitext/'+fn)
        assert sha(base)==r['对照SHA256']
        old=base.decode('utf-8-sig').splitlines()
        flat=''.join(map(nm,old))
        allp={x.sourceline:nm(x.text_content())for x in b.xpath('.//p')}
        ps={x.sourceline:nm(x.text_content())for x in b.xpath('.//p')if len(nm(x.text_content()))>=15}
        bad=[i for i,t in ps.items() if t not in flat]
        assert len(ps)==int(r['长段数']) and bad==list(map(int,r['未整段命中行'].split()))
        total+=len(ps)
        if k=='S0727':
            assert bad==[543,544,545,546,559,706]
            for i,file in zip(bad,[3,3,3,3,4,5]):
                assert ps[i] in nm((v/f'cloud/006/S0727/附录/{file:02}.txt').read_text())
            assert all(nm(x)in nm(b.text_content()) for x in old if len(nm(x))>=15)
        elif k=='S0377':
            links=[x.getparent().sourceline for x in b.xpath('.//a[@class="mw-userlink"]')]
            assert len(links)==9 and set(bad)==set(links)|{504,703}
            clean={i:t.replace('无法不甜讨论','')for i,t in ps.items()}
            assert all(clean[i] in flat for i in links)
            assert all(clean[n]==clean[m]for n,m in [(488,499),(489,501),(490,502),(494,506),(495,507),(496,508),(497,509)])
            x,y=ps[492],ps[504]
            assert x==nm(old[10]) and x==y[:122]+y[137:144]+y[122:137]+y[144:]
            assert ps[703][:63]+ps[703][73:]==nm(old[206])
            assert '第15节'in allp[750]
        elif k=='2481-02':
            ref=get(north,'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa','content/beichao/696897.md').decode('utf-8-sig').splitlines()
            var=rows('volume')
            assert bad==[int(x['快照行']) for x in var] and len(var)==29
            for x in var:
                i,j,n=[int(x[f])for f in ['快照行','旧页行','原帖行']]
                assert nm(old[j-1]) in nm(ref[n-1])
                assert [fingerprint(t)for t in [ps[i],nm(old[j-1]),nm(ref[n-1])]]==[x[f+'归一SHA256']for f in ('快照','旧页','原帖')]
        else:
            assert not bad
        for x in rows('image-refs'):
            if x['编号']==k:
                pic,=[z for z in b.xpath('.//img') if z.sourceline==int(x['行'])]
                assert fingerprint(pic.get('src'))==x['引用SHA256']
                info=json.loads((folder/(k+'-'+x['行']+'.info')).read_text())
                assert str(info['状态'])==x['状态']
    assert (found,total)==(7,4019)
    print('12个入口、7份快照、4,019个长段与29处三本对照通过')
if __name__=='__main__':
    if not __debug__: raise SystemExit('请启用断言')
    verify(*map(Path,sys.argv[1:]))
