"""参数为私存、补遗、北朝帖子JSONL.gz、灰机修订20789存页。校验存本与校点本，不输出正文。"""
import hashlib,gzip,csv,sys,re,html,unicodedata,json,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('须启用断言')
A='ef3989666e0efae8c65696996f56f70e78aeb51881c0ca8ee5ef5cf3f971c8ff'
B='d1645d68fa2211212b554baee56fe4ae3593a6b9b84e60d432b3974b42fd9e6c'
def read(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b.encode()if isinstance(b,str)else b).hexdigest()
def size(s):return len(''.join(s.split()))
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def parse(s):return html.unescape(re.sub('(?s)<[^>]+>','',re.sub('(?is)<blockquote.*?</blockquote>|<i class="pstatus".*?</i>','',s)))
def verify(v,p,f,web,d):
    c=p/'sources/cloud'
    files={sha(z.read_bytes()):z.read_text()for z in (v/'library').glob('*/*/*/S0377 新安惊变/02 正文.txt')}
    assert set(files)=={A,B}
    raw=files[A];other=files[B]
    assert ''.join(raw.split())==''.join(other.split())and size(raw)==42689
    assert len(raw.splitlines())==329 and len(other.splitlines())==323
    assert sha(web.read_bytes())=='252409c33565f998701172921d76a6472a2d3408513ef741bd3c17444e4ff73f'
    with gzip.open(f)as g:
        t,=[x for z in g if b'760377'in z for x in [json.loads(z)]if x['tid']==760377]
    assert t['author']==112895
    own={q['pid']:q for q in t['posts']if q['uid']==112895}
    assert len(own)==91 and max(own)==12809080
    seq=[[11915653,11916728],[11916733,11916735,11920233,11920235],[11920237,11920240,11920248,11920254,11920296],[11934033,11934133,11934171,11948772,11987654],[11987756,11987918],[12040106,12164256],[12183144],[12193948],[12231955],[12236181,12239641],[12267426],[12293091],[12312639],[12378901],[12396752],[12412989],[12466933],[12474481],[12595529],[12809080]]
    groups=read(c/'continuity-034.csv')
    posts=[['节','顺位','发文号','发文日时','原帖内位置','原发摘要','原发归一长度','存稿归一起','存稿归一止','本段覆盖','原帖范围','说明']]
    changes=[['节','发文号','行','列','旧字','新字','原页版本行','旧行SHA256','校后行SHA256','理由','依据性质']]
    fixes={129:(7,12183144,523,'”','“',631,'前接叙述，后接发言，608位为该句闭引号'),219:(14,12378901,1589,'"','”',737,'接1526位开引号，下一句另起发言'),321:(20,12809080,401,'“','',868,'第400位闭合发言，401位后为叙述，409位再起发言')}
    a=raw.splitlines(True);z=a[:]
    for line,(n,k,j,x,y,wl,reason)in fixes.items():
        r=a[line-1];assert r[j-1]==x
        assert r[j-8:j]in web.read_text().splitlines()[wl-1] and r[j-8:j]in parse(own[k]['content'])
        z[line-1]=r[:j-1]+y+r[j:]
        assert z[line-1][:j-1]+x+z[line-1][j-1+len(y):]==r
        changes.append([n,k,line,j,x,y,wl,sha(r),sha(z[line-1]),reason,'编辑校点，原帖存页未改'])
    ch=[['编号','顺序','分件名','起行','止行','非空白字符','SHA256','来源']]
    pieces=[]
    for n,(r,ids)in enumerate(zip(groups,seq,strict=True),1):
        lo,hi=int(r['起行']),int(r['止行'])
        src=''.join(a[lo-1:hi]);part=''.join(z[lo-1:hi])
        assert sha(src)==r['SHA256']and norm(src)==norm(part)
        assert part.count('“')==part.count('”')and '"'not in part
        assert all(q.count('“')==q.count('”')for q in part.splitlines())
        txt=norm(src);at=0
        for i,k in enumerate(ids,1):
            q=own[k];m=norm(parse(q['content']));sub=m
            if n==12:
                assert len(m)==2137 and m[:1987]+m[1997:]==txt
                sub=txt
            assert txt[at:at+len(sub)]==sub,(n,k)
            posts.append([n,i,k,q['post_time'],t['posts'].index(q)+1,sha(q['content']),len(m),at+1,at+len(sub),len(sub),r['来源'],'原发第1988至1997位对应旧存略处，只核位置' if n==12 else '连续命中'])
            at+=len(sub)
        assert at==len(txt)==int(r['归一字'])
        if n==1:
            for k,u,w in [(11915655,326,463),(11915674,1087,1783)]:
                assert norm(parse(own[k]['content']))==txt[u-1:w]
        pieces.append(part)
        ch.append(['S0377',n,r['分件名'],lo,hi,size(part),sha(part),r['来源']])
    x=norm(pieces[0])[463:1086]
    assert len(x)==623 and norm(parse(own[11915663]['content']))==x[:418]+x[425:440]+x[418:425]+x[440:]
    body=''.join(pieces)
    assert size(body)==42688 and norm(body)==norm(raw) and len(norm(body))==38344
    assert len(posts)==36 and sum(q[9]for q in posts[1:])==38344
    result={'chapters':ch,'xinan-posts':posts,'xinan-changes':changes,'editions':[['编号','作品','署名','分件数','基线字符','基线SHA256','整理字符','整理SHA256','归一SHA256'],['S0377','新安惊变','往事如风2002',20,42689,A,42688,sha(body),sha(norm(body))]]}
    from difflib import SequenceMatcher
    with gzip.open(f)as stream:
        u,=[r for line in stream if b'11825122'in line for t0 in [json.loads(line)] if t0['tid']==641433 for r in t0['posts']if r['pid']==11825122]
    assert u['uid']==109593 and u['post_time']=='2018-6-12 09:52:28'
    add=norm(parse(u['content']))
    aux=(d if d else Path(__file__).parent)/'2274'
    b=(aux/'异署资料.txt').read_text()
    assert size(b)==195 and len(add)==183 and add==norm(b) and b.splitlines()[0].endswith('嘉奖令')
    assert (aux/'原发.html.txt').read_text()==u['content']
    book=c/'text/2274/manuscript.txt'
    assert sha(book.read_bytes())=='35c8577691c58f4b65aac83483d3d929d714aa3b775dee4077114a61d6bfd3d8'
    extras=sorted((v/'cloud/015/2274/附录').glob('*.txt'))
    hits=[SequenceMatcher(None,norm(q.read_text()),add,autojunk=False).find_longest_match().size for q in [book,*extras]]
    assert len(hits)==9 and hits[0]==4 and max(hits[1:])==3
    url='https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/641433.md#L1338-L1348'
    result['award']=[['关联号','资料题名','发文署名','发文号','时间','非空白字符','原发SHA256','文本SHA256','同帖主稿最长同文','旧附录最长同文','类别','范围','来源'],['2274',b.splitlines()[0],'南海农庄店小二',u['pid'],u['post_time'],size(b),sha(u['content']),sha(b),hits[0],max(hits[1:]),'G','异署虚构公文，单存不并入小说',url]]
    if d:
        f=d/'S0377'
        assert (f/'02 整理正文.txt').read_bytes()==body.encode()
        assert [q.read_bytes() for q in sorted((f/'分章').glob('*.txt'))]==[x.encode()for x in pieces]
        assert read(f/'目录.csv')==read(d/'chapters-405.csv')
        for name,rs in result.items():
            with (c/(name+'-405.csv')).open(encoding='utf-8-sig',newline='')as stream:assert list(csv.reader(stream))==[list(map(str,r))for r in rs]
        r,=[x for x in read(c/'catalog.csv')if x['编号']=='S0377']
        assert r['分类']=='D'and r['存本SHA256']==sha(body)
    return result,body,pieces
if __name__=='__main__':
    v,p,t,f=map(Path,sys.argv[1:])
    verify(v,p,t,f,v/'cloud/405')
    print('S0377 两版旧稿、35次发文、20节、3处校点及整稿复核通过')
