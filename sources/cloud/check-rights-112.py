"""核对111批末公开范围、2479原号及南洋两章的发文、转帖和授权边界。见 rights-112.md。"""
from pathlib import Path
import gzip,hashlib,html,json,zipfile,csv,io,re,argparse,subprocess,unicodedata,difflib
from functools import lru_cache
PR='09092b81d09009096b7d7e4572326ca3e5edcf26'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
SR='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
HR='8f230206025d0cdf9686bd2cbf62e90e3984727a'
RAW='57e185e06811ee14c3c3eb26d456f0212b7bc0451d0d3755b2dae5aef327956a'
# (主题号, 北朝文本发文人行) 对应 (pid, 署名, 时间, 引向的发文号, content字段的 UTF-8 SHA-256)。
POSTS={
    (610131, 438): (8200783, 'xuelindiao', '2016-3-27 19:16:08', [], '03976a5f5d21c1cd84b2a6921f56d755688f7e7d57c0dc87f98f5896c34facd1'),
    (613300, 1506): (8211017, '六必治', '2016-3-31 11:30:01', [], 'ac455f0dc34e0e932ea90fa45e4bf31fa0eb002e35cbd9f8bb886945e1265c4d'),
    (639849, 10): (8225353, '铁血龙骑', '2016-4-5 11:06:45', [], 'e8d5746f57501f6b5e2138dc675e799a5e0998826028443b7f4f1399471a2bd7'),
    (639849, 764): (8231738, '铁血龙骑', '2016-4-6 22:20:01', [], 'a7323fdc144b01c95ac5a751c76a10c9fb7d60f3178db2942016a8b57678b030'),
    (639849, 830): (8233035, '铁血龙骑', '2016-4-7 10:41:51', [8231988], 'bd0c6152f908231e6ba4db6e3ef4f8040d9f06117f2322f8acec3b934714d8f6'),
    (639849, 872): (8241581, '铁血龙骑', '2016-4-9 15:09:18', [], 'a5b9f333fc57de49d9806216bbcecac45e5a8c2aea1c7cc09eb4c1134ac3af77'),
    (639849, 916): (8241588, '铁血龙骑', '2016-4-9 15:10:18', [], 'ca084c915fb8febdeb1ee02f884ac32d373fb4480a8b97ad821a33ed7b6cb9d7'),
    (639849, 932): (8241591, '铁血龙骑', '2016-4-9 15:11:08', [], '516b108c8d9a8b9fdce5c64c623d9428f264375058aabd70a0f59d7ae6a5ff50'),
    (639849, 958): (8242304, 'xuelindiao', '2016-4-9 20:08:18', [], 'd1dc21f4cd633936b19c4eef110916ce976becd7935e310aff7b255d406a118c'),
    (639849, 970): (8242533, '铁血龙骑', '2016-4-9 21:31:27', [8242304], '9029e80958f600aed5aaf0d5cfdece3906fdb4d23f162b5526f90d6866bd048c'),
    (639849, 1004): (8528814, 'xuelindiao', '2016-6-11 21:31:02', [], 'ab9564969066557cc9a2c882bdcabff7d7b2c920526932e80b7225ed423573dd'),
    (639849, 1146): (8606581, 'xuelindiao', '2016-6-27 16:12:00', [], 'a44f3dc8a3093760b055317ff0707b3766dffcbdea3e64f6d6fea77a07b17f45'),
    (639849, 1244): (8761068, '铁血龙骑', '2016-8-1 13:27:51', [], 'b02cb5c203dbff75835677c8741e068e11524b174342f10bbdafa5221532dd09'),
    (639849, 1280): (9178243, 'xuelindiao', '2016-11-1 08:42:36', [], 'ce589e91bcf7b40604742267ae9dcae9263d4d4f6276abd0ba0fd41750f446a7'),
    (639849, 1308): (9178245, 'xuelindiao', '2016-11-1 08:42:59', [], 'b8fb203fb31a666fb1d2c4616087788ddf9fe361c6b2615217868a9678c5416b'),
    (639849, 1410): (9182305, 'xuelindiao', '2016-11-2 06:19:10', [], 'cbff48e0b20501bf2dbfa9238de025b4c8a6f578cae6607da98c749e73133f2a'),
    (639849, 1440): (9199835, 'xuelindiao', '2016-11-6 06:23:51', [], 'c1dadadb473b03d3d61e75a6fafaa7c07ce4f393a65cc8b05631afac5e361d59'),
    (639849, 1496): (9199837, 'xuelindiao', '2016-11-6 06:24:49', [], 'c8681213ad4092b9eab325e266ef009f21e76d80a1581029f1537203dc30178e'),
    (639849, 1538): (9203902, 'xuelindiao', '2016-11-7 09:24:00', [], '47c0344d4b5d917942834cc6a46b8e766bec8e6af78cf338db490de86cb58525'),
    (639849, 1564): (9210801, 'xuelindiao', '2016-11-8 15:07:04', [], 'c01efe06272af58cfdeb49fe69cdd5e66b0e98ac6f11e7a76f8fb1292079cd6d'),
    (644053, 10): (8358629, '铁血龙骑', '2016-5-5 17:00:27', [], 'd6848cd4593f0e4347a18fe9e24b9154f516a6d2ddca688622d89bba0c2775d5'),
    (644053, 216): (8359579, '永远忠诚阿尔东', '2016-5-5 21:25:49', [], '330c126b43f1a39680bbaff4d20e7f263454a95c51b0fdc770d4d3cd84b7fbc3'),
    (644053, 264): (8361398, '铁血龙骑', '2016-5-6 12:11:33', [8360671], 'af330a269ebebaa4635691ba5d3273cd1b30ecc39fec5204a7bf394a97e7092d'),
    (652460, 556): (8600984, 'xuelindiao', '2016-6-26 09:24:32', [], 'c9122176cc5811bfef0818f67edee55bf855af5ba8c93db7fcdefbbfed95c775'),
    (751693, 3320): (11961178, 'bart', '2018-7-9 19:40:01', [], 'e1f1649b39924e35f61de3d37be93f068bb14f3a9ac260a1964401dfefbfb77e'),
    (751693, 3408): (11987903, '绝不写明特别白', '2018-7-14 22:54:03', [11961178], 'd306e6b29d236615852c84f485cb4e2543914eed6e127ba38a3a70fd9f3958cd'),
    (751693, 3422): (11987938, 'bart', '2018-7-14 23:02:48', [11987903], 'f6bc2cf9b53e19f31bd213fcbfc10c40761fc749cd8689dde32b4e341da03327'),
    (751693, 3434): (11988181, '绝不写明特别白', '2018-7-14 23:48:11', [11987938], '9bb31eeb66c54b1340ffa78a83a6a3cdbaebd25a489faccafebd425d3db3962e'),
    (751693, 3446): (11988674, 'bart', '2018-7-15 08:01:41', [11988181], 'c26463a1266cb82923e14b8a6973a6ec3b9e3bbf341b69cc8abaafdebec0457f'),
    (751693, 3458): (11991152, '绝不写明特别白', '2018-7-15 20:05:51', [11988674], '79fe64932677408d08fc21e1fad98a43c13097df7ec0cde76ab256192fd973a5'),
    (777372, 30): (12446762, '喜闻乐见', '2018-10-24 09:19:45', [], '8cfcf99b095252f408bea53fed3477b72b248441c6d8a00afa8436af8e7759dc'),
    (777372, 72): (12446881, '绝不写明特别白', '2018-10-24 09:41:17', [12446762], 'c40802fa3722ed566ab65e714c9772bb59d0a2e5c9d5fd1febfd08530a3c24a9'),
    (777372, 108): (12446899, '圣天使高达', '2018-10-24 09:43:54', [12446881], 'ce6cc92e85f4385f2bc6aedbb5b2afb0ec630fa996f14587923e82f60c2ae1db'),
    (777372, 388): (12447197, '绝不写明特别白', '2018-10-24 10:44:02', [12446899], '21c450710c3253db87158a43148209bcbd3629da75e544ce7a228519054f10ea'),
    (777372, 442): (12447390, '圣天使高达', '2018-10-24 11:13:49', [12447197], '25a1ece7fb9d8193fea00e9726596d6692451e3c75c0494faaaba8d6498cfebd'),
}
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
def pack(lines):return ('\n'.join(lines)+'\n').encode()
def size(b):return len(''.join(b.decode().split()))
def git(repo,rev,path):return subprocess.check_output(['git','-C',repo,'show',rev+':'+path])
def lines(repo,rev,path):return git(repo,rev,path).decode('utf-8-sig').splitlines()
def check_raw(f):
    h=hashlib.sha256()
    expect={pid:(t,stamp,refs,fp)for(t,i),(pid,a,stamp,refs,fp)in POSTS.items()}
    found={}
    for b in f:
        h.update(b)
        if not any(str(t).encode()in b for t in (777372,751693,639849,644053,613300,652460,610131)):continue
        obj=json.loads(b);t=int(obj['tid'])
        for p in obj['posts']:
            pid=int(p['pid'])
            if pid not in expect:continue
            c=p['content']
            refs=[int(m)for m in re.findall(r'(?i)(?<![a-z])pid=(\d+)',html.unescape(c))]
            assert pid not in found
            found[pid]=(t,p['post_time'],refs,sha(c.encode()))
            if pid==9210801:assert '外＃￥残￥＃内＆＾%忍'in c
    assert h.hexdigest()==RAW and found==expect and len(found)==35
    print('北朝原始文件、35项发文编号、原内容散列与引用号通过。')
def check(book,north,mirror,pub,private=None):
    @lru_cache(None)
    def doc(t):return lines(north,NR,f'content/beichao/{t}.md')
    prod={r['编号']:r for r in csv.DictReader(io.StringIO(git(pub,PR,'production/list.csv').decode('utf-8-sig')))}
    cat={r['编号']:r for r in csv.DictReader(io.StringIO(git(pub,PR,'sources/cloud/catalog.csv').decode('utf-8-sig')))}
    for (t,i),(pid,a,stamp,refs,fp)in POSTS.items():assert doc(t)[i-1]==f'{a} 于 {stamp} 发表了：'
    def idx(stem):
        table=git(pub,PR,'sources/cloud/'+stem+'.csv').decode('utf-8-sig')
        data=list(csv.DictReader(io.StringIO(table)))
        by={r['编号']:r for r in data}
        assert len(by)==len(data)
        return by
    @lru_cache(None)
    def chapters(batch):
        raw=git(pub,PR,'sources/cloud/chapters-'+batch+'.csv').decode('utf-8-sig')
        return list(csv.DictReader(io.StringIO(raw)))
    old=idx('scope-110');scope=idx('scope-111');ready=idx('ready');online=idx('text/index')
    assert len(old)==84 and len(scope)==87 and all(scope[k]==r for k,r in old.items())
    assert scope.keys()-old.keys()=={'S0885','S0886','S0887'}
    assert len(online)==760 and set(scope)==ready.keys()-online.keys()
    assert set(ready)=={k for k,r in cat.items()if r['分类']=='A'}=={k for k,r in prod.items()if r['可开始制作']=='是'}
    assert not {'2479-02','2479-03'}&(cat.keys()|prod.keys())
    for k,r in online.items():
        assert r['选本SHA256']==ready[k]['存本SHA256']
    for k,r in scope.items():
        assert r['公开范围']=='仅公开书目' and r['依据分类']
        assert r['作品']==ready[k]['作品']==prod[k]['作品']
        assert r['署名']==ready[k]['署名'] and r['来源']==ready[k]['来源']
        assert r['非空白字符']==ready[k]['非空白字符'] and ready[k]['选用范围']==prod[k]['底稿范围']
        assert r['选本SHA256']==ready[k]['存本SHA256'] and r['选本SHA256'][:12]==prod[k]['版本指纹']
        batch=r['核稿批次']
        ch=[c for c in chapters(batch) if c['编号']==k]
        assert [int(c['顺序'])for c in ch]==list(range(1,int(r['正文分件'])+1))
        assert sum(int(c['非空白字符'])for c in ch)==int(r['非空白字符'])
        if private:
            base=private/'cloud'/batch/k
            parts=[p.read_bytes()for p in sorted((base/'分章').glob('*.txt'))]
            assert len(parts)==len(ch) and all(sha(b)==c['SHA256'] and size(b)==int(c['非空白字符'])for b,c in zip(parts,ch))
            b=b''.join(parts)
            assert b==(base/'02 整理正文.txt').read_bytes() and sha(b)==r['选本SHA256']
    for data,qty,chars in [(old,224,276924),(scope,227,277620)]:
        assert sum(int(r['正文分件'])for r in data.values())==qty
        assert sum(int(r['非空白字符'])for r in data.values())==chars
    print('第111批末847项书目、760项公开稿索引、87项仅公开书目及227个分件通过。')
    if private:print('87项存稿及分件逐件指纹通过。')
    rel=idx('release-033')['2479']
    assert rel['公开范围']=='仅公开书目'and rel['依据分类']=='旧页待核'
    rev='adbc76d107bd99062c095ca3a38c1b2ce1a473f5'
    b=git(pub,rev,'sources/cloud/text/2479/manuscript.txt')
    assert sha(b)==rel['选本SHA256']==online['2479']['选本SHA256']
    assert size(b)==11139 and '南洋 血案'not in b.decode()
    assert b==b''.join(git(pub,rev,f'sources/cloud/text/2479/chapters/{i:03}.txt')for i in [1,2])
    assert '独立第一篇'in prod['2479']['底稿范围']
    t=doc(639849)
    w=lines(book,'a4f7b3385a6ddd115abd1633f8e205a67c60076f','data/wikitext/星拳旗下的12个瞬间.txt')
    assert 'kangzhan5'in w[9]and '4187499100'in w[10]and '4592262726'in w[11]and '未完结'in w[26]
    assert 'WIKI'in t[837]and '本章完'in t[941]and '开城前'in t[981]
    assert '只是转发'in t[1415]and '4187499100'in t[1545]and '发重'in doc(644053)[271]
    assert '4187499100'in doc(610131)[441]and '4187499100'in doc(613300)[1801]
    assert '星拳旗下的12个瞬间'in doc(652460)[677]
    p=doc(751693);q=doc(777372)
    assert '星拳旗下的12个瞬间'in p[3417] and '自己的作品'in p[3441] and '续上'in p[3465]
    assert '那是我写的'in q[79]and '可有链接'in q[115]and '4187499100'in q[395]
    m=lines(mirror,SR,'content/9025/639849.md')
    z=lines(book,HR,'hugo/content/9025/639849.md')
    assert all('外＃￥残￥＃内＆＾%忍'in s for s in (t[1565],m[1451],z[1776],w[766]))
    if private:
        rx=re.compile('星拳旗下|南洋[ ·]*血案|南洋[ ·]*正午|铁血龙骑|绝不写明特别白|kangzhan5|4187499100|4592262726',re.I)
        for table in ('全书总表','八部制作清单','八部备份核验','公开稿件','底稿对照','逐集视频'):
            data=(private/f'records/audio/{table}.csv').read_text(encoding='utf-8-sig')
            assert not any(rx.search(str(r))for r in csv.DictReader(io.StringIO(data)))
    print('2479历史公开边界、作者自述、转引及四版符号通过。')
if __name__=='__main__':
    if not __debug__:raise SystemExit('需要启用断言')
    p=argparse.ArgumentParser(description=__doc__)
    for k in ['book','north','mirror','pub']:p.add_argument(k,type=Path)
    p.add_argument('private',type=Path,nargs='?')
    p.add_argument('--threads',type=Path)
    a=p.parse_args()
    check(a.book,a.north,a.mirror,a.pub,a.private)
    if a.threads:
        if zipfile.is_zipfile(a.threads):
            with zipfile.ZipFile(a.threads)as z,z.open('thread.jsonl')as f:check_raw(f)
        else:
            with (gzip.open if a.threads.suffix=='.gz'else open)(a.threads,'rb')as f:check_raw(f)
