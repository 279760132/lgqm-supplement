"""按原号核验两件附件。私库可用 - 跳过，附加 --all 的全量历史查重需要两库。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata,json,gzip
from pathlib import Path
from urllib.parse import urlsplit,unquote
from functools import lru_cache

ROOT=Path(__file__).resolve().parent
BASE='9479f5ce42238b5962dd69211395494170a71d92'
KEYS=['澳宋春秋','肇庆解放专辑','星拳旗下','文德嗣主席的利益','金九顺','罗季妪','11361098','5068238452']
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
    same={"2044":extra[0]}
    positions={"2044":(0,113)}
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
                assert k in same and r['原序']=='1'and k not in found,k
                pos,size=positions[k];src=norm(same[k].decode())
                assert y[pos:pos+size]==src[:size]
                assert size==len(src)
                assert not any(y[j:j+15]in long for j in range(len(y)-14)if not pos<=j<=pos+size-15)
                found.add(k)
    assert found==set(same)
    assert len(rows)==3555 and sum(counts.values())==3523
    assert [counts[x] for x in ['1010','2025','2565','2753','2844']]==[495,141,1,1,1]

def frozen_public(p,bonus):
    index=subprocess.check_output(['git','-C',p,'show',BASE+':sources/cloud/text/index.csv'])
    rows=list(csv.DictReader(io.StringIO(index.decode('utf-8-sig'))))
    assert len(rows)==985 and sum(int(r['正文分件'])for r in rows)==3922
    assert sum(int(r['非空白字符'])for r in rows)==8013094
    keys=set();windows=set();matched=set()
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
                hits=[i for i in range(len(y)-14)if y[i:i+15] in windows]
                if hits:
                    a,b,offset={'S0783':(841,847,9859),'S0864':(85,91,4841)}[key]
                    sig=norm(bonus[1].decode())
                    assert norm(''.join(data.decode().splitlines()[a-1:b]))==sig and len(sig)==57
                    assert y.find(sig)==offset and hits==list(range(offset,offset+43))
                    assert '金九顺'not in y
                    matched.add(key)
        proc.stdin.close();assert proc.wait()==0
    assert matched=={"S0783","S0864"}

@lru_cache(None)
def original(repo,link):
    path=unquote(urlsplit(link).path)
    ref,file=path.split('/blob/')[1].split('/',1)
    assert re.fullmatch('[a-f0-9]{40}',ref)
    return ['']+subprocess.check_output(['git','-C',repo,'show',ref+':'+file]).decode().splitlines()

def verify_archive(path):
    expected={x['发文号']:x for x in read(ROOT/'bonus-posts-403.csv')}
    with (gzip.open(path,'rb')if path.suffix=='.gz'else path.open('rb'))as stream:
        for line in stream:
            if b'11361098'not in line:continue
            t=json.loads(line)
            if str(t['tid'])!='743669':continue
            for num,w in enumerate(t['posts'],1):
                pid=str(w['pid'])
                if pid not in expected:continue
                x=expected.pop(pid)
                assert t['author']!=w['uid']and x['北朝帖号']==str(t['tid'])
                assert sha(w['content'])==x['发文内容SHA256']and w['post_time']==x['发文时间']
                assert num==int(x['存档原楼序'])
    assert not expected

def verify(v,p,stage=None,full=False,wiki=None,north=None,threads=None):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud';notes=ROOT/'bonus-403.csv'
    for part,fingerprint in [('', '38e4331ff815c9f7f0dccb0943a5e6bf3c5ee67e3467f0114c69b2e53a4ffa92'),
        ('-lines','7399aa05736b6b3b37763cee996578544909c80c4408831a79e498b24dc61a5c'),
        ('-posts','65e91beca0c28797a7d02f23328c09003f82775e3b3bd13450cb2300f59c5965'),
        ('-receipts','fcaa02201a8c6d6646c40fc91868e9b0176016723d5a6ebc3de89b289dcbf32c')]:
        assert sha((ROOT/('bonus'+part+'-403.csv')).read_bytes())==fingerprint
    rows=read(notes);extra=[]
    assert [d['编号']for d in rows]==['2044','N0051']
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
        old,=[x for x in select(c/f'annex-{tag}.csv',k) if x['顺序']=='1']
        assert a['编号']==k and a['文件']=='001.txt'and a['发文号']==d['发文号']
        assert a['署名']==d['署名']and a['分件名']==old['分件名']==d['附件名']
        assert old['SHA256']==a['SHA256']==sha(x)==d['附件SHA256']and old['顺序']==a['原附录序']=='1'
        assert str(length(x))==d['附件字数']==a['非空白字符']==old['非空白字符']
        assert x not in data and x.endswith(b'\n')and not x.endswith(b'\n\n')
        pos=int(a['接在正文章后']);assert pos==int(d['接在正文章后'])==2*int(k=='N0051')
        assert int(a['合读次序'])==pos+1
        target=chunks[:pos]+[x]+chunks[pos:]
        joint=b'\n'.join(b.rstrip(b'\n')+b'\n'for b in target)
        assert sha(joint)==d['合读SHA256']and length(joint)==int(d['合读字数'])and len(joint.splitlines())==int(d['合读行数'])
        start=int(a['合读起行'])-1;end=int(a['合读止行'])
        assert b''.join(joint.splitlines(True)[start:end])==x
        s=x.decode().splitlines();assert int(a['起行'])==1 and int(a['止行'])==len(s)
        assert not any(s[1::2])and len(set(s[::2]))==len(s[::2])and not re.search('[*□�]',x.decode())
        loc=select(ROOT/'bonus-lines-403.csv',k)
        assert {int(q['附件行'])for q in loc}==set(range(1,len(s)+1,2))
        for q in loc:
            i=int(q['附件行']);j=int(q['原件行'])
            assert sha(s[i-1])==q['选行SHA256']and start+i==int(q['合读行'])
            repo=wiki if q['原件']=='旧书库'else north
            if repo:
                source=original(repo,q['原位'].split('#')[0]);line=source[j]
                assert sha(line)==q['原行SHA256']
                if k=='2044':assert d['原帖或异本']in source[11] and d['署名']in source[10]
                if q['原件']=='北朝':
                    assert source[82].startswith('Doro 于 ') and '保存' in source[84]
                    assert '来自专栏 澳宋帝国历史探秘' in source[86] and '火星后继者' in source[5]
                clean=line.strip().strip('|=').replace("'''","")
                assert s[i-1]==clean
        if str(v)!='-':
            olddir=v/'cloud'/tag/k
            assert x==(olddir/'附录/001.txt').read_bytes()
            expected={'2044':'c9a71ba7924313a211541acf0a1d0292b71029a78d82b0a4f9a4720836d6dceb',
                      'N0051':'fb0d1f5fc7901fa1bb7414a2a98b1cb459ea95d2bb8e59e8167ebec2e4b9cba4'}
            assert sha((olddir/'00 存本.txt').read_bytes())==expected[k]
            assert data==(olddir/'02 整理正文.txt').read_bytes()
            assert chunks==[t.read_bytes()for t in sorted((olddir/'分章').glob('*.txt'))]
        if not stage:
            toc=(main/'README.md').read_text();sums=(main/'SHA256SUMS').read_text().splitlines()
            for f in folder.iterdir():
                name='bonus/'+f.name
                assert name in toc and sha(f.read_bytes())+'  '+name in sums
        print(k,'原件',length(x),'主稿',length(data),'合读',length(joint),sha(joint)[:12],flush=True)
    if threads:verify_archive(threads)
    if str(v)!='-':
        assert [list(map(str,r))for r in project_receipts(v)]==[list(r.values())for r in read(ROOT/'bonus-receipts-403.csv')]
    if full:
        assert str(v)!='-'
        tab=subprocess.check_output(['git','-C',p,'show',BASE+':production/list.csv'])
        old={r['编号']:r for r in csv.DictReader(io.StringIO(tab.decode('utf-8-sig')))}
        assert old['N0051']['已生成音频']=='是' and old['N0051']['制作范围']=='音频 2/2 集'
        assert old['2044']['成品依据']=='项目清单未命中'
        known=[r for r in read(v/'records/audio/底稿对照.csv') if r['作者']=='狂热祭司']
        assert len(known)==10 and all(r['卷号']=='2010' and r['书目']=='九山王计划'for r in known)
        frozen_public(p,extra)
        full_project(v,extra)
        print('400公开库985份、项目制作记录、总集3523件通过')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('private',type=Path);parser.add_argument('public',type=Path)
    parser.add_argument('stage',type=Path,nargs='?');parser.add_argument('--all',action='store_true')
    for key in ('wiki','north','threads'):parser.add_argument('--'+key,type=Path)
    a=parser.parse_args();verify(a.private,a.public,a.stage,a.all,a.wiki,a.north,a.threads)
