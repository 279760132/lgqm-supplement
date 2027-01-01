"""第107批，核对第106批末的公开目录、旧附录与新选本、北朝发文定位。仅离线读取。"""
import argparse, csv, hashlib, io, json, re, subprocess, zipfile
from functools import lru_cache
from pathlib import Path
from collections import Counter
PUB='040652ea6f620770fdbd35e6ff615b083f31d2e3'
BOOK='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
NORTH='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
ARCHIVE='57e185e06811ee14c3c3eb26d456f0212b7bc0451d0d3755b2dae5aef327956a'
# 键为北朝主题号、正文备份中的发帖署名行，值为原 pid、署名、发帖时间、原 content UTF-8 SHA-256。
POSTS={(773055, 10): (12314677, 'bart', '2018-9-22 15:16:24', '81dc5cfed845848700e8b089eef4d16c40911ea5055db9a8c52b79fd26864bf0'),
       (773055, 120): (12316529, '钟利时', '2018-9-23 01:35:09', '96c756c3e8033903de8aec301e72bf54f9745b15126a67418131991555875fde'),
       (773055, 128): (12316847, 'bart', '2018-9-23 08:34:09', '507a4997cf5431481dfd9d6ea8a532453d4af56642b2a86cde9288c0ed2aa6a5'),
       (773055, 140): (12317639, '项天鹰', '2018-9-23 11:58:52', '1a1ad8833c96fa5e748e46dfaa394d0be2007e3288d415e54f9e20b6639bf082'),
       (704779, 326): (10132854, 'xuelindiao', '2017-6-14 11:03:23', '2772a5f2973394f89e7f96951aa2e33dbf80dd31a761515117e6b3f0d44921cf'),
       (704779, 352): (10132979, '真红骑士', '2017-6-14 11:21:47', 'f8a8c416ad5be2103ef8ba0e4304a3d22724c57627f64d4b0ff393cbeb6557b3'),
       (716499, 452): (10576222, 'xuelindiao', '2017-9-15 21:21:39', 'c32c5a9e2a2d6eb8fcd5a430db20ac93adb55a3e732f61f5a45a5282f4ebfc0e'),
       (716499, 462): (10576574, '夏秋', '2017-9-15 23:06:14', '48662f6212a03b682422cea23aa01dbc0a7b3c42ad5276d874b596bc11c74679'),
       (698606, 2806): (10083592, 'xuelindiao', '2017-6-3 21:47:00', '319cdabd61a3124aff927119bbc8507cade21a2788dfed785a6bbe445cf9a683'),
       (698606, 2912): (10086282, '薛定谔的猫DoA', '2017-6-4 14:47:23', 'ebf083b43fe0d3d278f4f81d7a14ed2b9f74afde0cbfd8846f0984d07ad56167'),
       (721244, 1688): (10658643, '赵学浩', '2017-10-3 08:12:33', 'ec8d8a022809c90c058666b9fc6d7c80dd951b37e66ff9acf726977c765e71dc'),
       (721244, 2054): (10717421, 'xuelindiao', '2017-10-18 23:07:02', 'c32c5a9e2a2d6eb8fcd5a430db20ac93adb55a3e732f61f5a45a5282f4ebfc0e'),
       (732352, 2342): (11021224, '下水道里的鳄鱼', '2017-12-30 21:10:49', 'e605db80e925c7d24e49a914abfaa693b6bf2f63c6325b08d0cebccb67dbaf76'),
       (726605, 1004): (10822626, '项天鹰', '2017-11-15 17:14:16', 'd641616ac0646ea128ad0b134d20863f9ca1c2b1cfdebbca6fd14d93d5ac84d8')}
COUNT={773055:27,704779:96,716499:36,698606:123,721244:49,732352:200,726605:64}
def digest(b):return hashlib.sha256(b).hexdigest()
def git(repo,rev,f):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+f])
def read(repo,rev,f):return git(repo,rev,f).decode('utf-8-sig').splitlines()
def pack(a):return ('\n'.join(a)+'\n').encode()
def size(b):return len(''.join(b.decode('utf-8-sig').split()))
def verify_record(log):
    for topic,count in COUNT.items():
        assert len(log[topic])==count
    for (topic,line),(pid,name,stamp,sha)in POSTS.items():
        assert [(i,h) for i,t,h in log[topic]if t==stamp]==[(pid,sha)]
def verify_raw(stream):
    log={};hs=hashlib.sha256()
    for b in stream:
        hs.update(b)
        if not b.strip():continue
        x=json.loads(b);tid=int(x['tid'])
        if tid not in COUNT:continue
        assert tid not in log
        log[tid]=[(int(p['pid']),p['post_time'],digest(p['content'].encode()))for p in x['posts']if isinstance(p['content'],str)]
    assert hs.hexdigest()==ARCHIVE
    verify_record(log)
    print('北朝原始主题文件、14处发文编号及原记录内容指纹通过。')
def check(book,north,pub,private=None):
    @lru_cache(None)
    def n(i):return read(north,NORTH,f'content/beichao/{i}.md')
    for topic,count in COUNT.items():
        assert sum(bool(re.fullmatch(r'.+? 于 \d+-\d+-\d+ \d+:\d+:\d+ 发表了：',x))for x in n(topic))==count
    for (topic,line),(pid,name,stamp,sha)in POSTS.items():
        assert n(topic)[line-1]==f'{name} 于 {stamp} 发表了：'
        assert sum(f' 于 {stamp} 发表了：'in x for x in n(topic))==1
    for topic,request,answer,phrase in [(704779,328,360,'没问题'),(716499,454,470,'完全没有问题'),(698606,2810,2920,'可以啊')]:
        assert '临高启明WIKI'in n(topic)[request-1] and phrase in n(topic)[answer-1]
    assert '临高启明WIKI'in n(721244)[2055]and not any('发表了：'in x for x in n(721244)[2056:])
    assert '邓铂鋆'in n(732352)[2361]and '商业转载'in n(732352)[2367]
    assert '米泽藩'in n(726605)[1005]and '论坛转'in n(726605)[1009]
    @lru_cache(None)
    def rows(k):
        name='production/list'if k=='production'else 'sources/cloud/'+k
        return list(csv.DictReader(io.StringIO(git(pub,PUB,name+'.csv').decode('utf-8-sig'))))
    def idx(k):
        z={r['编号']:r for r in rows(k)}
        assert len(z)==len(rows(k));return z
    ready=idx('ready');prod=idx('production');public=idx('text/index')
    assert set(ready)=={k for k,r in idx('catalog').items()if r['分类']=='A'}=={k for k,r in prod.items()if r['可开始制作']=='是'}
    assert len(ready)==840 and len(public)==760
    for k,r in public.items():assert ready[k]['存本SHA256']==r['选本SHA256']
    scope=idx('scope-106');adds=idx('release-additions-106')
    assert len(scope)==78 and set(adds)=={'2622-02','S0594-02'}
    rev=idx('review-106')
    for k,r in adds.items():scope[k]=dict(r,正文分件=r['分章复验数'],非空白字符=rev[k]['非空白字符'],来源=r['证据位置'])
    assert len(scope)==80 and set(scope)==ready.keys()-public.keys()
    assert sum(int(r['非空白字符'])for r in scope.values())==275319
    assert Counter(r['来源'].split('/')[4]for r in scope.values())=={'lgqm':58,'beichao':22}
    total=0
    for k,r in scope.items():
        batch=r['核稿批次']
        assert r['公开范围']=='仅公开书目'
        assert r['署名']==ready[k]['署名'] and r['作品']==ready[k]['作品']==prod[k]['作品']
        assert r['选本SHA256']==ready[k]['存本SHA256']and r['选本SHA256'][:12]==prod[k]['版本指纹']
        assert r['非空白字符']==ready[k]['非空白字符'] and ready[k]['选用范围']==prod[k]['底稿范围']
        ch=[c for c in rows('chapters-'+batch)if c['编号']==k]
        assert len(ch)==int(r['正文分件'])
        assert [int(c['顺序'])for c in ch]==list(range(1,len(ch)+1))
        assert sum(int(c['非空白字符'])for c in ch)==int(r['非空白字符'])
        total+=len(ch)
        if private:
            base=private/'cloud'/batch/k
            parts=sorted((base/'分章').glob('*.txt'))
            assert len(parts)==len(ch)
            bs=[p.read_bytes()for p in parts]
            assert all(digest(b)==c['SHA256']and size(b)==int(c['非空白字符'])for b,c in zip(bs,ch))
            assert b''.join(bs)==(base/'02 整理正文.txt').read_bytes()
            assert digest(b''.join(bs))==r['选本SHA256']
    assert total==219
    origin=idx('origins-106')
    t=read(book,BOOK,'data/wikitext/琼山五君子墓碑记.txt')
    assert t[67]=='==戴鄂回复=='and t[69]=='下水道里的鳄鱼：'and '汉家天子使'in t[91]
    old=t[67:90];old[0]=old[0].strip('=');old[-1]=re.sub(r'<[^>]+>','',old[-1]).strip()
    assert digest(pack(old))==origin['2622-02']['分取SHA256']
    before=old[4:];head=pack(old[:3]);assert digest(head)==idx_one(rows('annex-106'),'2622-02')['SHA256']
    assert digest(pack(before))=='b5e6fce63d9d8f21ea8cd351f2b4a3bf24e5b42f673d4c1cee50064041327d7a'
    assert size(pack(before))==670 and before[2][18:23]=='希望能您能'
    after=before.copy();after[2]=after[2][:20]+after[2][21:]
    assert digest(pack(after))==scope['2622-02']['选本SHA256'] and size(pack(after))==669
    other=pack(n(773055)[147:158]);o=origin['S0594-02']
    assert digest(other)==o['整件SHA256']==o['分取SHA256']==scope['S0594-02']['选本SHA256'] and size(other)==915
    if private:
        for k,src,chosen in [('2622-02',pack(old),pack(after)),('S0594-02',other,other)]:
            r=origin[k];base=private/'cloud'/'106'/k
            annex=(private/'cloud'/r['原批']/r['原号']/'附录'/'001.txt').read_bytes()
            assert digest(annex)==r['整件SHA256']
            assert pack(annex.decode().splitlines()[int(r['起行'])-1:int(r['止行'])])==src==(base/'00 存本.txt').read_bytes()
            assert (base/'02 整理正文.txt').read_bytes()==chosen
        assert (private/'cloud/106/2622-02/附录/001.txt').read_bytes()==head
    print('第106批末840项、760份公开选本、80项仅公开书目，219件275,319字。旧附录和新选本转换通过。')
    if private:print('80份选本与219件分章的字节和校验值均相符。')
def idx_one(rows,k):
    row,=(r for r in rows if r['编号']==k)
    return row
if __name__=='__main__':
    if not __debug__:raise SystemExit('请取消 -O 选项')
    a=argparse.ArgumentParser(description=__doc__)
    for key in ['book','north','pub']:a.add_argument(key,type=Path)
    a.add_argument('private',type=Path,nargs='?')
    a.add_argument('--threads',type=Path,help='北朝原始 thread.jsonl 或所附完整 ZIP')
    args=a.parse_args()
    check(args.book,args.north,args.pub,args.private)
    if args.threads:
        if zipfile.is_zipfile(args.threads):
            with zipfile.ZipFile(args.threads)as z,z.open('thread.jsonl')as f:verify_raw(f)
        else:
            with args.threads.open('rb')as f:verify_raw(f)
