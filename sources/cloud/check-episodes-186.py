"""离线核对已制分集、底稿和北朝位置。仅处理文本位置与指纹。"""
import argparse,csv,gzip,hashlib,io,json,re,subprocess,unicodedata
from urllib.parse import unquote
from pathlib import Path
from functools import lru_cache
from difflib import SequenceMatcher
if not __debug__:raise SystemExit('校验需启用断言')
ROOT=Path(__file__).resolve().parent
PUB='89ecaa8cfd22ed7126e763dc3720735b1848dfcc'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
RAW='57e185e06811ee14c3c3eb26d456f0212b7bc0451d0d3755b2dae5aef327956a'
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def git(root,rev,path):return subprocess.check_output(['git','-C',root,'show',rev+':'+path])
def link(t,a,b):return f'https://github.com/lzjluzijie/beichao/blob/{NR}/content/beichao/{t}.md#L{a}-L{b}'
def cut(ls,a,b):return '\n'.join(ls[int(a)-1:int(b)])
def stripimg(s):return re.sub(r'!\[[^\]]*\]\([^)]*\)','',s)
def matching(x,y):return sum(b.size for b in SequenceMatcher(None,x,y,autojunk=False).get_matching_blocks())
def check(pub,private=None,north=None,original=None,threads=None):
    def table(name,h):
        b=(ROOT/(name+'-186.csv')).read_bytes()
        assert sha(b)==h
        return rows(b)
    ep=table('episodes','38dcfbfcd6ea8d6ff97f47c903f5a90fc412e308669a1eeba9dca10878e3fcaf')
    posts=table('thread','743da78570bd389fca362a6594caf00ea25e55e67a956a13fdabd53f4f1e995f')
    cat={(r['卷号'],r['原序或制作序号']):r for r in rows(git(pub,PUB,'catalog.csv'))if r['分类']=='正文'}
    prod={r['编号']:r for r in rows(git(pub,PUB,'production/list.csv'))}
    if private:
        src=private/'library/临高启明同人底稿总集'
        def record(name):return rows((private/'records/audio'/(name+'.csv')).read_bytes())
        vid={(r['BV'],r['分P']):r for r in record('逐集视频')}
        docs={(r['卷号'],r['原序']):r for r in record('底稿对照') if r['分类']=='正文'}
        idx={(r['卷号'],r['原序']):r for r in rows((src/'底稿索引.csv').read_bytes()) if r['分类']=='正文' and r['文件'].startswith('原卷与补遗/')}
        for bv,count in [('BV1bt1Uz7E5R','29'),('BV1WX1ozAEuM','9'),('BV1kd11zhEW4','82')]:
            item,=[r for r in record('公开稿件')if r['BV']==bv]
            assert item['分P数']==count and item['状态']=='开放浏览'
        assert '第十七章' in vid['BV1WX1ozAEuM','9']['标题']
    @lru_cache(None)
    def lines(t):return git(north,NR,'content/beichao/'+str(t)+'.md').decode('utf-8-sig').splitlines()
    pids={r['发文号']:r for r in posts}
    if north:
        for p,r in pids.items():
            t,a,b=r['主题号'],int(r['署名行']),int(r['末行'])
            z=lines(t)
            assert z[a-1]==r['发文署名']+' 于 '+r['时间']+' 发表了：'
            assert sha(cut(z,a,b).encode())==r['原段SHA256'] and link(t,a,b)==r['北朝位置']
        assert {int(r['署名行'])for r in posts if r['主题号']=='603522'}=={i for i,l in enumerate(lines('603522'),1)if l.startswith('xq77109 于 ')}
        assert '第二部分结束' in lines('603522')[1555]
        assert all('![' in lines('603522')[j-1]for j in (18,1188,1190,1242))
    if threads:
        digest=hashlib.sha256()
        hits=set()
        with (gzip.open(threads,'rb') if threads.suffix=='.gz' else threads.open('rb')) as f:
            for b in f:
                digest.update(b)
                if b'603522' not in b and b'656806' not in b:continue
                tr=json.loads(b)
                for p in tr['posts']:
                    pid=str(p['pid'])
                    if pid in pids:
                        r=pids[pid]
                        assert str(tr['tid'])==r['主题号'] and p['post_time']==r['时间']
                        assert sha((p['content']or'').encode())==r['内容字段SHA256']
                        hits.add(pid)
        assert hits==pids.keys() and digest.hexdigest()==RAW
    done=set()
    for r in ep:
        k,j,bv=r['编号'],r['原序'],r['BV']
        d=cat[k,j]
        q=prod[k]
        assert q['可开始制作']=='否' and q['已生成音频']==q['已制成视频']==q['已上传B站']=='是'
        assert bv in q['BV'] and d['原底稿SHA256']==r['制作底稿SHA256']
        assert d['作者']==r['署名'] and d['篇名']==r['章名']
        done.add((k,j))
        u=d['阅读地址'].replace('/blob/main/','/blob/'+PUB+'/')
        assert u==r['底稿依据']
        text=None
        if '279760132/lgqm-supplement/' in u:
            body=git(pub,PUB,'content/'+k+'/'+j.zfill(4)+'.md').decode().splitlines()[13:]
            data=('\n'.join(body)+'\n').encode()
            assert sha(data)==r['制作底稿SHA256']
            text=data.decode()
        elif original:
            path,ref=u.split('/blob/')[1].split('#')
            rev,fn=path.split('/',1)
            a,b=re.findall('[0-9]+',ref)
            text=cut(git(original,rev,unquote(fn)).decode().splitlines(),a,b)
        if private:
            v=vid[bv,j]
            assert j==r['分P'] and v['卷号']==k and v['说明']=='已匹配' and v['B站']==r['本项目分集']
            assert v['标题']==r['项目分集标题'] and v['SHA256']==r['成片记录SHA256']
            assert docs[k,j]['SHA256']==r['制作底稿SHA256'] and docs[k,j]['标题']==d['篇名']
            item=idx[k,j]
            data=(src/item['文件']).read_bytes()
            assert sha(data)==r['历史存本SHA256']==item['SHA256']
            saved=data.decode('utf-8-sig')
            if text is not None:assert norm(text)==norm(saved)
            if (k,j)==('2004','25'):
                z=saved.splitlines(keepends=True)
                assert z[53]=='\n' and ''.join(z[:53]+z[54:])==text
            else:assert item['SHA256']==r['制作底稿SHA256']
            text=saved
        if text is not None:
            x=norm(cut(text.splitlines(),r['存本起行'],r['存本止行']))
            assert sha(x.encode())==r['存段归一SHA256'] and len(x)==int(r['存段归一字数'])
        if north:
            p=pids[r['发文号']]
            a,b=int(r['北朝起行']),int(r['北朝止行'])
            assert int(p['署名行'])<a<=b<=int(p['末行'])
            y=norm(stripimg(cut(lines(p['主题号']),a,b)))
            assert link(p['主题号'],a,b)==r['北朝位置'] and sha(y.encode())==r['北朝归一SHA256'] and len(y)==int(r['北朝归一字数'])
            if text is not None:
                if r['对照件']=='幕间一':
                    h='7d41dd2ce37c1c2cda80bde975260f90bfd710ad7610e4b57b000104263ad0f7'
                    assert sha(norm(cut(text.splitlines(),59,61)).encode())==h
                    assert sha(norm(cut(lines(p['主题号']),1008,1010)).encode())==h
                    assert sha(x.encode())==sha(y.encode()) and len(y)==int(r['匹配归一字数'])
                else:assert matching(x,y)==int(r['匹配归一字数'])
                if j=='19':assert x.count('舅舅')==18 and x.count('外甥')==4 and y.count('叔叔')==19
                if r['对照件']=='两张图说':assert x[:5]+x[33:]==y and x[5:33]==x[33:61]
                if k=='2001':assert norm(text).find(y)==16763 and len(y)==1772
    assert done=={('2001','9')}|{('2004',str(i))for i in range(18,32)}
    print('第186批已制版本核合两卷15个项目分集、19段位置及北朝发文指纹。')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('pub','--private','--north','--original','--threads'):p.add_argument(name,type=Path)
    check(**vars(p.parse_args()))
