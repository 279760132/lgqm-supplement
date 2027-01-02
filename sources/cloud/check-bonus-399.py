"""按原号核验三件附件。私库可用 - 跳过，附加 --all 的全量历史查重需要两库。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata,json,gzip
from pathlib import Path
from urllib.parse import urlsplit,unquote
from functools import lru_cache

ROOT=Path(__file__).resolve().parent
BASE='aabdd156f39344887d9c7a07f1ef54c3fa132c24'
KEYS=['壮志千里','杩树城早期文章集锦','贾华京','粤宋研究','金五六先生','大宋司法实践','黑屋里的粗胚','朱新城','34980866','10296249','11882704','11883094']
def sha(b):
    return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()

def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def select(p,k):
    return [r for r in read(p) if r['编号']==k]

def length(b):
    return len(''.join(b.decode().split()))

def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not any(t in data.decode('utf-8-sig')for t in KEYS)
        yield [name,sha(data),0]

def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())

def full_project(v,extra):
    root=v/'library/临高启明同人底稿总集'
    rows=read(root/'底稿索引.csv')
    t="".join(norm(b.decode())for b in extra)
    same=dict(zip(("2285","2296","2828"),extra))
    positions={"2285":(30734,196),"2296":(0,548),"2828":(1174,84)}
    found=set()
    # 15字内必有一段按原库8字步长对齐的完整8字，命中后再查连续15字。
    short={t[i:i+8]for i in range(len(t)-7)}
    long={t[i:i+15]for i in range(len(t)-14)}
    counts={}
    for r in rows:
        if not r['文件']:continue
        raw=(root/r['文件']).read_bytes()
        assert sha(raw)==r['SHA256']
        y=norm(raw.decode('utf-8-sig'))
        k=r['卷号']
        counts[k]=counts.get(k,0)+1
        if any(y[i:i+8]in short for i in range(0,len(y)-7,8)):
            if any(y[i:i+15]in long for i in range(len(y)-14)):
                assert k in same and r['原序']=='1'and k not in found
                pos,size=positions[k];src=norm(same[k].decode())
                assert y[pos:pos+size]==src[:size]
                assert len(y)==pos+size if k=='2828'else size==len(src)
                assert not any(y[j:j+15]in long for j in range(len(y)-14)if not pos<=j<=pos+size-15)
                found.add(k)
    assert found==set(same)
    assert len(rows)==3555 and sum(counts.values())==3523
    assert [counts[x] for x in ['1010','2025','2565','2753','2844']]==[495,141,1,1,1]

def frozen_public(p,bonus):
    index=subprocess.check_output(['git','-C',p,'show',BASE+':sources/cloud/text/index.csv'])
    rows=list(csv.DictReader(io.StringIO(index.decode('utf-8-sig'))))
    assert len(rows)==983 and sum(int(r['正文分件'])for r in rows)==3920
    assert sum(int(r['非空白字符'])for r in rows)==8012771
    keys=set();windows=set()
    for b in bonus:
        a=norm(b.decode())
        keys.update(a[i:i+8]for i in range(len(a)-7))
        windows.update(a[i:i+15]for i in range(len(a)-14))
    with subprocess.Popen(['git','-C',p,'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)as proc:
        for row in rows:
            key=row['编号'];assert row['正文']==key+'/manuscript.txt'
            proc.stdin.write((BASE+':sources/cloud/text/'+row['正文']+'\n').encode());proc.stdin.flush()
            oid,typ,n=proc.stdout.readline().split()
            assert typ==b'blob'
            data=proc.stdout.read(int(n));assert proc.stdout.read(1)==b'\n'and sha(data)==row['选本SHA256']
            y=norm(data.decode())
            if any(y[i:i+8]in keys for i in range(0,len(y)-7,8)):
                assert not any(y[i:i+15]in windows for i in range(len(y)-14)),key
        proc.stdin.close();assert proc.wait()==0

@lru_cache(None)
def original(repo,link):
    path=unquote(urlsplit(link).path)
    ref,file=path.split('/blob/')[1].split('/',1)
    assert re.fullmatch('[a-f0-9]{40}',ref)
    return ['']+subprocess.check_output(['git','-C',repo,'show',ref+':'+file]).decode().splitlines()

def verify_archive(path):
    expected={x['发文号']:x for x in read(ROOT/'bonus-posts-399.csv')}
    with (gzip.open(path,'rb')if path.suffix=='.gz'else path.open('rb'))as stream:
        for line in stream:
            if b'759321'not in line and b'710045'not in line:continue
            t=json.loads(line)
            if str(t['tid'])not in ('759321','710045'):continue
            for num,w in enumerate(t['posts'],1):
                pid=str(w['pid'])
                if pid not in expected:continue
                x=expected.pop(pid)
                assert t['author']==w['uid']and x['北朝帖号']==str(t['tid'])
                assert sha(w['content'])==x['发文内容SHA256']and w['post_time']==x['发文时间']
                assert num==int(x['存档原楼序'])
    assert not expected

def verify(v,p,stage=None,full=False,wiki=None,north=None,threads=None):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud';notes=ROOT/'bonus-399.csv'
    for part,fingerprint in [('', '080c27ea8d7c4db623d1cd2f61c79edd62a24e05ab91344e61c4523c230e9c5c'),
        ('-lines','f85127579981a05b96837f949d29e07c4e422e745c22c12fe807a8dca645086c'),
        ('-posts','6af7737b6129cf471e9a1e23f5c58f6df27e6a292f08562795c7fc9a4092ed77'),
        ('-receipts','fcaa02201a8c6d6646c40fc91868e9b0176016723d5a6ebc3de89b289dcbf32c')]:
        assert sha((ROOT/('bonus'+part+'-399.csv')).read_bytes())==fingerprint
    rows=read(notes);extra=[]
    assert [d['编号']for d in rows]==['2285','2296','2828']
    for d in rows:
        k=d['编号'];tag=d['来源批次'];main=c/'text'/k;folder=(stage/k if stage else main)/'bonus'
        assert not select(c/'transfer-197.csv',k)
        r,=select(p/'production/list.csv',k)
        assert r['作品']==d['作品']and d['主稿SHA256'].startswith(r['版本指纹'])and r['版本指纹']
        for table in ('catalog.csv','ready.csv'):
            q,=select(c/table,k)
            assert (q['署名'],q['存本SHA256'],q['非空白字符'])==(d['署名'],d['主稿SHA256'],d['主稿字数'])
        parts=sorted((main/'chapters').glob('*.txt'))
        chunks=[f.read_bytes()for f in parts];data=(main/'manuscript.txt').read_bytes()
        assert data==b''.join(chunks)and sha(data)==d['主稿SHA256']and str(length(data))==d['主稿字数']
        assert len(chunks)==int(d['主稿分件'])
        for b,q in zip(chunks,select(c/f'chapters-{tag}.csv',k),strict=True):
            assert sha(b)==q['SHA256']
        assert {x.name for x in folder.iterdir()}=={'index.csv','001.txt'}
        assert sha((folder/'index.csv').read_bytes())==d['目录SHA256']
        a,=read(folder/'index.csv');x=(folder/'001.txt').read_bytes();extra.append(x)
        old,=select(c/f'annex-{tag}.csv',k)
        assert a['编号']==k and a['文件']=='001.txt'and a['发文号']==d['发文号']
        assert a['署名']==d['署名']and a['分件名']==old['分件名']==d['附件名']
        assert old['SHA256']==a['SHA256']==sha(x)==d['附件SHA256']and old['顺序']==a['原附录序']=='1'
        assert str(length(x))==d['附件字数']==a['非空白字符']==old['非空白字符']
        assert x not in data and x.endswith(b'\n')and not x.endswith(b'\n\n')
        pos=int(a['接在正文章后']);assert pos==int(d['接在正文章后'])==int(k=='2828')
        assert int(a['合读次序'])==pos+1
        target=chunks[:pos]+[x]+chunks[pos:]
        joint=b'\n'.join(b.rstrip(b'\n')+b'\n'for b in target)
        assert sha(joint)==d['合读SHA256']and length(joint)==int(d['合读字数'])and len(joint.splitlines())==int(d['合读行数'])
        start=int(a['合读起行'])-1;end=int(a['合读止行'])
        assert b''.join(joint.splitlines(True)[start:end])==x
        s=x.decode().splitlines();assert int(a['起行'])==1 and int(a['止行'])==len(s)
        assert not any(s[1::2])and len(set(s[::2]))==len(s[::2])and not re.search('[*□�]',x.decode())
        loc=select(ROOT/'bonus-lines-399.csv',k)
        assert {int(q['附件行'])for q in loc}==set(range(1,len(s)+1,2))
        for q in loc:
            i=int(q['附件行']);j=int(q['原件行'])
            assert sha(s[i-1])==q['选行SHA256']and start+i==int(q['合读行'])
            repo=wiki if q['原件']=='旧书库'else north
            if repo:
                source=original(repo,q['原位'].split('#')[0]);line=source[j]
                assert sha(line)==q['原行SHA256']
                if k=='2285':assert d['原帖或异本']in source[23] and d['署名']in source[16]
                if q['原件']=='北朝':assert source[5]=='author: '+d['署名']
                clean=line.strip().strip('|=').replace("'''","")
                if k=='2296'and j==20:clean=clean.removesuffix('：')
                assert s[i-1]==clean
        if str(v)!='-':
            olddir=v/'cloud'/tag/k
            assert x==(olddir/'附录/001.txt').read_bytes()
            assert (olddir/'00 存本.txt').read_bytes()==data==(olddir/'02 整理正文.txt').read_bytes()
            assert chunks==[t.read_bytes()for t in sorted((olddir/'分章').glob('*.txt'))]
        if not stage:
            toc=(main/'README.md').read_text();sums=(main/'SHA256SUMS').read_text().splitlines()
            for f in folder.iterdir():
                name='bonus/'+f.name
                assert name in toc and sha(f.read_bytes())+'  '+name in sums
        print(k,'原件',length(x),'主稿',length(data),'合读',length(joint),sha(joint)[:12],flush=True)
    if threads:verify_archive(threads)
    if str(v)!='-':
        assert [list(map(str,r))for r in project_receipts(v)]==[list(r.values())for r in read(ROOT/'bonus-receipts-399.csv')]
    if full:
        assert str(v)!='-'
        tab=subprocess.check_output(['git','-C',p,'show',BASE+':production/list.csv'])
        old={r['编号']:r for r in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert all(old['2828'][k]=='是'for k in ['已生成音频','已制成视频','已上传B站'])
        assert old['2828']['BV']=='BV1fS2ezfEGJ'
        assert all(old[k]['成品依据']=='项目清单未命中'for k in ['2285','2296'])
        frozen_public(p,extra)
        full_project(v,extra)
        print('397公开库983份、项目制作记录、总集3523件通过')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('private',type=Path);parser.add_argument('public',type=Path)
    parser.add_argument('stage',type=Path,nargs='?');parser.add_argument('--all',action='store_true')
    for key in ('wiki','north','threads'):parser.add_argument('--'+key,type=Path)
    a=parser.parse_args();verify(a.private,a.public,a.stage,a.all,a.wiki,a.north,a.threads)
