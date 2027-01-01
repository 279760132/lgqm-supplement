"""核对第183批末的选本和灰机存页目录位置，不访问网络。"""
import argparse,csv,hashlib,html,io,json,re,gzip,subprocess,unicodedata
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote
if not __debug__:raise SystemExit('请启用断言')
ROOT=Path(__file__).resolve().parent
BASE='d8ec528cbd67ccf88070e5d6d21ea74c3f3d836a'
RAW='57e185e06811ee14c3c3eb26d456f0212b7bc0451d0d3755b2dae5aef327956a'
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def norm(s):
    s=html.unescape(re.sub(r'<[^>\n]{1,1200}>','',s))
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def piece(s,k,n,anchor,width):
    w=norm(s.split('id="'+anchor+'"',1)[1].split('<span class="mw-headline"',1)[0])
    if (k,n)==('S0910','1'):
        pre=norm(s.splitlines()[486])
        assert len(pre)==24
        w=pre+w
    if (k,n)==('S0859','6'):
        assert w[1302:1304]=='zi' and w[1992:1994]=='沉沉' and w[2007]=='种'
        w=w[:1302]+'子'+w[1304:1992]+w[1993:2007]+'钟'+w[2008:]
    return w[:width]

def check(pub,private=None,src=None,threads=None,rendered=False):
    @lru_cache(None)
    def old(path):
        return subprocess.check_output(['git','-C',pub,'show',BASE+':'+path])
    @lru_cache(None)
    def index(name):
        return rows(old('sources/cloud/'+name+'.csv'))
    @lru_cache(None)
    def page(tag,live):
        path='sources/cloud/ready/'+tag+'.md'
        return (pub/path).read_text() if live else old(path).decode()
    def block(k,live=False):
        return page(scope[k]['核稿批次'],live).split('## '+k+'\n',1)[1].split('\n## ',1)[0]
    scope={q['编号']:q for q in index('scope-182')}
    cat={q['编号']:q['存本SHA256'] for q in index('ready')}
    public={q['编号'] for q in index('text/index')}
    prod={q['编号'] for q in rows(old('production/list.csv')) if q['可开始制作']=='是'}
    assert len(scope)==128 and len(public)==760 and len(prod)==888 and cat.keys()==prod==scope.keys()|public
    parts={}
    for k,r in scope.items():
        tag=r['核稿批次']
        assert cat[k]==r['选本SHA256'] and cat[k] in block(k)
        if private:
            d=private/'cloud'/tag/k
            b=(d/'02 整理正文.txt').read_bytes()
            assert sha(b)==cat[k] and len(''.join(b.decode().split()))==int(r['非空白字符'])
        for tab,kind in [('chapters','分章'),('annex','附录')]:
            seen=[q for q in index(tab+'-'+tag) if q['编号']==k]
            if kind=='分章':assert len(seen)==int(r['正文分件'])
            for q in seen:
                assert q['SHA256'] in block(k)
                key=k,kind,q['顺序']
                assert key not in parts
                parts[key]=q
                if private:assert sha((d/kind/(key[2].zfill(3)+'.txt')).read_bytes())==q['SHA256']
    assert len(parts)==437 and sum(key[1]=='分章' for key in parts)==327
    assert sum(int(r['非空白字符'])for r in scope.values())==377838
    assert {k for k,q in scope.items() if q['来源'] not in block(k)}=={'S0722','S0856'}
    for k,record in [('S0722','fenghuang-117.md'),('S0856','answer-119.md'),('S0919','review-182.md')]:
        url=scope[k]['来源']
        if k!='S0919':assert url in old('sources/cloud/'+record).decode()
        if rendered:
            b=block(k,True)
            assert url in b and record in b and scope[k]['依据分类'] in b and 'sections-184.md' in b
    data=(ROOT/'sections-184.csv').read_bytes()
    assert sha(data)=='0bf75cfcde1f757c65ae28b33cae0556da89403e65988eed6d527a095e5c6fa9'
    anchors=rows(data)
    assert len(anchors)==20 and len({r['编号']for r in anchors})==5 and sum(int(r['归一字符']) for r in anchors)==13203
    for r in anchors:
        k,kind,n=r['编号'],r['类别'],r['顺序']
        q=parts[k,kind,n]
        url,fragment=r['原页标题锚点'].split('#')
        assert q['来源']==url and q['SHA256']==r['分件SHA256'] and cat[k]==r['选本SHA256']
        assert r['原页标题锚点'] not in block(k)
        hd,=[a for a in index('mastheads-176') if a['编号']==k and a['证据页']==r['证据页']]
        assert hd['原页SHA256']==r['原页SHA256'] and hd['页址']==url
        if src:
            buf=(src/('idx'+r['证据页'].split('/')[0]+'.tmp')).read_bytes()
            assert sha(buf)==hd['原页SHA256']
            s=buf.decode()
            x,y=map(int,(r['目录行'],r['标题行']))
            row=s.splitlines()[y-1]
            assert x<y and sha(row.encode())==r['标题行SHA256']
            m=re.search(r'<span class="mw-headline" id="([^"]+)">(.*?)</span>',row)
            assert m and norm(m[2])==norm(q['分件名']) and quote(m[1],safe='._-')==fragment
            assert s.count('id="'+m[1]+'"')==1 and 'href="#'+m[1]+'"' in s.splitlines()[x-1]
            assert sha(piece(s,k,n,m[1],int(r['归一字符'])).encode())==r['归一SHA256']
        if private:
            w=norm((private/'cloud'/r['核稿批次']/k/kind/(n.zfill(3)+'.txt')).read_text())
            assert len(w)==int(r['归一字符']) and sha(w.encode())==r['归一SHA256']
        if rendered:
            assert r['原页标题锚点'] in block(k,True) and 'sections-184.csv' in block(k,True)
    if threads:
        digest=hashlib.sha256()
        hit,=[a for a in index('posts-182') if a['发文号']=='10833998']
        count=0
        author=False
        with (gzip.open(threads,'rb') if threads.suffix=='.gz' else threads.open('rb')) as f:
            for line in f:
                digest.update(line)
                if b'726211' not in line and b'10833998' not in line:continue
                thread=json.loads(line)
                for post in thread['posts']:
                    c=post['content'] or ''
                    assert '10833998' not in html.unescape(c)
                    if int(thread['tid'])!=726211:continue
                    count+=1
                    if int(post['pid'])==10833998:
                        assert sha(c.encode())==hit['内容字段SHA256']
                        author=True
                    assert not re.search('转载|转贴|转帖|授权|版权|许可|搬运|wiki|公众号|同意|收录|复制',html.unescape(c),re.I)
        assert digest.hexdigest()==RAW and count==18 and author
    print('第183批末888项达标。128项仅书目，327件正文、110件附录。新增20个标题锚点，2条受限快照入口，复核S0919。')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for opt in ('pub','--private','--src','--threads'):p.add_argument(opt,type=Path)
    p.add_argument('--rendered',action='store_true')
    check(**vars(p.parse_args()))
