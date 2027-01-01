"""核对 S0920 明引关系和四项使用条件的选本范围。离线、只读，不输出原文。"""
from pathlib import Path
import argparse,csv,gzip,hashlib,html,io,json,re,subprocess,unicodedata
if not __debug__:raise SystemExit('请启用断言')
BASE='6a361c1d548610b65eb6512902551151572c24fc'
NORTH='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
RAW='57e185e06811ee14c3c3eb26d456f0212b7bc0451d0d3755b2dae5aef327956a'
ROOT=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(b):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',b.decode()).casefold())
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def git(repo,rev,path):return subprocess.check_output(['git','-C',repo,'show',rev+':'+path])
def table(name,h):
    b=(ROOT/(name+'-185.csv')).read_bytes()
    assert sha(b)==h
    return rows(b)
def shared(word,books,n):
    # 各选本独立切片，避免跨书首尾误中。
    chunks={word[i:i+n]for i in range(len(word)-n+1)}
    return any(w[i:i+n] in chunks for w in books for i in range(len(w)-n+1))

def check(pub,private=None,north=None,threads=None,rendered=False):
    def old(name):return rows(git(pub,BASE,'sources/cloud/'+name+'.csv'))
    scope={r['编号']:r for r in old('scope-184')}
    assert len(scope)==129 and sum(int(r['非空白字符'])for r in scope.values())==378142
    cat={r['编号']:r for r in old('catalog')}
    sel=scope['S0920']['选本SHA256']
    stock={}
    for k,r in scope.items():
        assert cat[k]['存本SHA256']==r['选本SHA256']
        if private:
            b=(private/'cloud'/r['核稿批次']/k/'02 整理正文.txt').read_bytes()
            assert sha(b)==r['选本SHA256']
            stock[k]=norm(b)
    bounds=table('bounds','26ee885f2e73b34edb57a8c3af090fc346b45c064a0a533a2bfe7f6638949a9f')
    for row in bounds:
        k,j=row['对照号'],row['同文示例编号']
        tag={'2078':'040','2237':'023','2618':'034','2390':'024'}[k]
        assert cat[k]['存本SHA256']==row['对照选本SHA256'] and cat[j]['存本SHA256']==row['该件选本SHA256']
        assert k not in scope and len(scope)==int(row['仅书目选本数'])
        if private:
            b=(private/'cloud'/tag/k/'02 整理正文.txt').read_bytes()
            assert sha(b)==cat[k]['存本SHA256']
            w=norm(b)
            assert len(w)==int(row['对照归一字数'])
            x,y,n,m=map(int,[row[q]for q in ('对照起点','该件起点','最长连续同文字数','S0920最长连续同文字数')])
            assert w[x:x+n]==stock[j][y:y+n] and len(w[x:x+n])==n
            assert not shared(w,stock.values(),n+1)
            assert shared(w,[stock['S0920']],m) and not shared(w,[stock['S0920']],m+1)
    refs=table('proposal','eaa74888846db04bae5c8b468a154d7d5ed1de10d6aba5fbfb803805a1575ebd')
    links={r['发文号']:r for r in refs}
    assert links['3830999']['明引发文号']=='3829874' and links['3831389']['明引发文号']=='3830999'
    assert links['3830999']['内容字段SHA256']==next(r for r in old('posts-184') if r['发文号']=='3830999')['内容字段SHA256']
    if rendered:
        block=(pub/'sources/cloud/ready/184.md').read_text().split('## S0920\n',1)[1].split('\n## ',1)[0]
        assert 'proposal-185.md' in block and 'bounds-185.csv' in block and 'proposal-185.csv' in block
    for r in refs:
        assert r['编号']=='S0920' and r['选本SHA256']==sel
        a,b=map(int,(r['起行'],r['止行']))
        path='content/beichao/'+r['帖号']+'.md'
        url=f'https://github.com/lzjluzijie/beichao/blob/{NORTH}/{path}#L{a}-L{b}'
        assert url==r['固定链接']
        if rendered:assert url in block and 'PID '+r['发文号'] in block
        if north:
            lines=git(north,NORTH,path).decode().splitlines()[a-1:b]
            assert sha('\n'.join(lines).encode())==r['原行SHA256']
            assert r['署名']+' 于 '+r['时间']+' 发表了：' in lines
    if threads:
        def archive():
            with (gzip.open(threads,'rb') if threads.suffix=='.gz' else threads.open('rb')) as f:
                yield from f
        # 只在内存中关联发帖账号，不输出或保存账号标识。
        account=next(p['uid'] for b in archive() if b'3830999'in b for p in json.loads(b)['posts'] if str(p['pid'])=='3830999')
        digest=hashlib.sha256()
        matched=set()
        posts={}
        titles={}
        total=0
        for b in archive():
            digest.update(b)
            if not b.strip():continue
            tr=json.loads(b)
            tid=str(tr['tid'])
            for i,p in enumerate(tr['posts']):
                pid=str(p['pid'])
                s=p['content']or''
                data=sha(s.encode())
                if pid in links:
                    row=links[pid]
                    assert tid==row['帖号'] and p['post_time']==row['时间'] and data==row['内容字段SHA256']
                    assert '|'.join(re.findall(r'(?:pid=|#pid)(\d+)',html.unescape(s)))==row['明引发文号']
                    matched.add(pid)
                if p['uid']==account:
                    total+=1
                    if not i:titles[tid]=tr['title']
                    assert posts.setdefault((tid,pid),data)==data
                    own=html.unescape(re.sub('<[^>]+>','',re.sub(r'(?is)<blockquote\b.*?</blockquote>','',s)))
                    assert not re.search('转载|许可|授权|版权|著作权|随便[用转]|通告|转贴|转帖|转发|自由使用|搬运|收录|公众号',own)
        assert digest.hexdigest()==RAW and matched==links.keys()
        assert total==232 and len(posts)==220 and len({k[0]for k in posts})==25 and len(titles)==16
        assert [k for k,s in titles.items() if re.search('转载|许可|授权|版权|随意使用|通告|自由使用|转贴|转帖|转发|收录',s)]==['136640']
    print('第185批核合6处发文，129项对照4份选本，未见同版覆盖。')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ['pub','--private','--north','--threads']:p.add_argument(name,type=Path)
    p.add_argument('--rendered',action='store_true')
    check(**vars(p.parse_args()))
