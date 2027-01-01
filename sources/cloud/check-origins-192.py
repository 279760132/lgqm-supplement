"""只读核对两份选本的署名入口、声明和目录位置，不联网。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from difflib import SequenceMatcher
if not __debug__:raise SystemExit('请启用断言')
ROOT=Path(__file__).resolve().parent
BASE='88d817a620ad3d022e84eb2c77e2b4743841392a'
OLD='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
PAT='授权|许可|转载|搬运|发布|抄袭|无偿|著作权|同人|原创|读者|改编|转发|转贴|转帖|转寄|翻印|分享|印刷|版权|有声|复制'
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(re.sub('<[^>]*>','',s))).casefold())
def git(root,rev,path):return subprocess.check_output(['git','-C',root,'show',rev+':'+path])
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def marks(lines):
    for j,t in enumerate(lines,1):
        for m in re.finditer(PAT,t):yield j,m.start()+1,m[0],sha(t.encode())

def check(pub,private=None,original=None,archive=None,rendered=False):
    def old(name):return rows(git(pub,BASE,'sources/cloud/'+name+'.csv'))
    def table(name,h):
        b=(ROOT/(name+'-192.csv')).read_bytes()
        assert sha(b)==h
        return rows(b)
    refs=table('origins','312cf9995b37a3822bfd877c02e94bf086ebdd67c68e8378fcee93f6ec5dd7bd')
    ctx=table('contexts','ae351427e21abd7648cb06281d425b2c5b76fa3eab789979e6bff22a46e3bf7a')
    pool={r['编号']:r for r in old('scope-190')}
    assert len(pool)==133 and len(refs)==6 and len(ctx)==14
    cat=old('epilogues-190')
    fifth=[q for q in rows(git(pub,BASE,'sources/collection-5-parts.csv')) if q['编号']=='S0049']
    assert len(fifth)==42 and all(q['署名']=='chensf' for q in fifth)
    if private:
        src=private/'cloud/013/S0049'
        initial,=(private/'library/临高启明同人官坛五辑/分书').glob('S0049 */分件')
        byseq={q['顺序']:q for q in old('chapters-013')if q['编号']=='S0049'}
        found=[]
        for r in cat:
            j=int(r['原顺序'])
            b=(src/'分章'/('%03d.txt'%j)).read_bytes()
            f,=initial.glob('%03d *.txt'%j)
            z=f.read_bytes()
            assert sha(z)==r['原件指纹']==byseq[str(j)]['原分件SHA256']
            assert sha(b)==byseq[str(j)]['整理SHA256']
            assert [t[2]for t in marks(z.decode().splitlines())]==[t[2]for t in marks(b.decode().splitlines())]
            found.extend((j,*x)for x in marks(b.decode().splitlines()))
        a=(src/'附录/001.txt').read_bytes()
        index=a.decode().splitlines()
        assert sha(a)==next(q['分件 SHA-256'] for q in fifth if q['分区']=='附录')
        assert not list(marks(index)) and '文章名字'in index[0]
        assert found==[(int(r['顺序']),int(r['行']),int(r['列']),r['命中词'],r['行SHA256'])for r in ctx]
    if archive:
        w=next(q for q in old('witness-144')if q['编号']=='S0816')
        assert sha(archive.read_bytes())==w['响应SHA256']
        s=archive.read_text().splitlines()
        assert '哈哈哈plpo'in s[464] and '5008643478'in s[469] and '版权归'in s[461] and '未经特别声明'in s[600]
        assert '家人'in s[489] and '领便当'in s[489]
    if original:
        def raw(name):return git(original,OLD,'data/wikitext/'+name+'.txt').decode().splitlines()
        z=raw('我有把握说服张岱')
        assert '哈哈哈plpo'in z[9] and pool['S0816']['来源'] in z[39]
        assert '借用' in raw('天有可测风云')[34]
    for r in refs:
        k,tag,j=r['编号'],r['核稿批次'],r['顺序']
        tab='chapters' if r['类别']=='分章' else 'annex'
        item,=[q for q in old(tab+'-'+tag) if q['编号']==k and q['顺序']==j]
        assert item['SHA256']==r['分件SHA256'] and pool[k]['选本SHA256']==r['选本SHA256']
        def verify(t):
            u=norm(t)
            assert len(u)==int(r['归一字符']) and sha(u.encode())==r['归一SHA256']
            return u
        if private:
            b=(private/'cloud'/tag/k/r['类别']/('%03d.txt'%int(j))).read_bytes()
            assert sha(b)==item['SHA256']
            v=verify(b.decode())
            if k=='S0816'and tab=='chapters':
                for code,size in [('2422',8),('2840',4)]:
                    u=norm(git(pub,BASE,'sources/cloud/text/'+code+'/manuscript.txt').decode())
                    assert SequenceMatcher(None,v,u,autojunk=False).find_longest_match().size==size
        a=int(r['目录或条件行'])
        if k=='S0049-39':
            ref=cat[37+int(j)]
            assert ref['来源']==r['分件位置'] and ref['原件指纹']==item['SHA256'] and ref['日期']==r['发表时间或题录日期']
            assert ref['目录题名']==r['目录题名或标签'] and r['目录或原帖']==cat[0]['来源']
            if private:assert sha(index[a-1].encode())==r['目录或条件行SHA256']
        elif archive:
            assert sha(s[a-1].encode())==r['目录或条件行SHA256']
            x,y={477:(497,513),478:(517,530),490:(485,490)}[a]
            verify('\n'.join(s[x-1:y]))
            if a!=490:
                fragment=r['分件位置'].split('#')[1]
                assert 'href="#'+fragment+'"' in s[a-1] and 'id="'+fragment+'"' in s[{477:493,478:516}[a]]
                assert sum(l.count('id="'+fragment+'"') for l in s)==1
        if rendered:
            section=(pub/'sources/cloud/ready'/(tag+'.md')).read_text().split('## '+k+'\n',1)[1].split('\n## ',1)[0]
            assert all(u in section for u in [r['分件位置'],r['目录或原帖'],'origins-192.csv','origins-192.md',r['目录题名或标签']])
    print('第192批核合两项六处位置及母稿14处用词。')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('pub','--private','--original','--archive'):p.add_argument(name,type=Path)
    p.add_argument('--rendered',action='store_true')
    check(**vars(p.parse_args()))
