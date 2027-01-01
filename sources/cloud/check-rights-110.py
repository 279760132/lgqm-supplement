"""核对第110批四个选段、三版位置、同署选本和固定发文。见 rights-110.md。"""
from pathlib import Path
import gzip,hashlib,html,json,zipfile,csv,io,re,argparse,subprocess,unicodedata,difflib
from functools import lru_cache
PR='88b854f68fee6afc446db4f299607b551f96f982'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
SR='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
HR='8f230206025d0cdf9686bd2cbf62e90e3984727a'
RAW='57e185e06811ee14c3c3eb26d456f0212b7bc0451d0d3755b2dae5aef327956a'
# (主题号, 北朝文本发文人行) 对应 (pid, 署名, 时间, 引向的发文号, content字段的 UTF-8 SHA-256)。
POSTS={
    (74770, 10): (1647449, '不食美麦闻一多', '2012-10-16 13:11:19', [], 'df49e7c9aea285a830d605e261b5225988221872748a2a3b3e28febbe43c7344'),
    (74770, 686): (1648650, 'qarc', '2012-10-16 17:24:09', [], '3f6d0b22d412ed3e5d3d19a9aa194aa2f6e1bec335ae138d4cd052840413914f'),
    (74770, 692): (1649213, '传福音者', '2012-10-16 19:25:50', [], '070d3affe2d9a24ea3adb6c3acad5652f827a3c93cb1dd5ed75d7f92bc3d01ef'),
    (74770, 738): (1650155, '飞翔的轰炸机', '2012-10-16 21:41:49', [], '589331b9cef1fb3b79cdcae4a4b5967dbbde700e47c2d8be6bb0fcfd807e0b01'),
    (74770, 796): (1650547, 'nangi', '2012-10-16 22:28:27', [], '4fe0155ddafb6d4f241f3805f66483cc2a8eeeaab004a12701639d577d5d6bce'),
    (74770, 802): (1651389, '我是大鲨鱼', '2012-10-17 00:28:24', [], '441678ee76d16a34f066e4ce3dca87aa530b8d0906e99ed9fb4b1bfa0f9e24c8'),
    (74770, 818): (1651667, '满清文字狱', '2012-10-17 04:37:35', [], '93433612dd6978be045c90609bbe67ee1a84ec4a85e0bb2fbb6215238f8bd51d'),
    (74770, 904): (1653595, '越骑校尉', '2012-10-17 13:10:56', [], 'd7b9946b590e57073294b9b92487366703bf7032d3099073f88f1669940d6dde'),
    (74770, 994): (1660545, 'Luke', '2012-10-18 17:00:19', [1651667], 'a20394a370b7b3f4238fea2e5952a7f6d31c6cd425168b772ec145829e689ba5'),
    (74770, 1006): (1661175, 'dby250', '2012-10-18 19:12:20', [], '24ce11dd4e798d5646c2a437420758f09f90377e3c2fb0fe22bb220e11de3dfe'),
    (74770, 1066): (1661631, '拖拉机', '2012-10-18 20:47:18', [], 'eec0e19f815e618090e27eccf7ddc2f4c25300f6e509ed4507aa061b061614f5'),
    (74770, 1194): (1681603, 'wolfsoft', '2012-10-23 20:54:00', [1651389], '3aabb190bd9ad2bcb2d86899329fab296a1295ceb337abda8b166e870aaff3a7'),
    (74770, 1240): (6049588, 'silveroscar', '2014-9-21 17:50:45', [1651389], 'e997b6719f40f57b809bc9e28779ceb370ee151e195583e510bfcc82a7c2ab97'),
    (74770, 1304): (11283804, '80年代的大胖子', '2018-2-28 16:30:49', [1651389], 'b2b925f46373c25d430a32dd24526bffa085d53086e0492e6322973291d9566e'),
    (667216, 10): (9026921, '可乐加冰块②', '2016-9-27 12:49:27', [], '641f12eade94fae1808d0bf54149390bd3b5a9f5d66a49abe88ac0a9db6a45cd'),
    (667216, 52): (9027104, '钟利时', '2016-9-27 13:19:47', [], 'abc893031cda09283cc94a045ed4b082f2369189a2434d7ea9343472378c50d9'),
    (667216, 64): (9027142, '真红骑士', '2016-9-27 13:25:30', [9027104], 'e97c2b255bb13c144c232e487f7724d7d9c440d34d363af2001397443893b953'),
    (667216, 182): (9027434, '下水道里的鳄鱼', '2016-9-27 14:20:14', [9027368], 'c70a9460a0e9061711c56fb315ff499d5f06f4f8979d82e214e629428e55fdd6'),
    (667216, 200): (9027461, '下水道里的鳄鱼', '2016-9-27 14:24:18', [9027142], '60e1cd5092a9c39e2e274bdda96fab63ce96725d17df22458e8089b9effc2619'),
    (667216, 228): (9027489, '下水道里的鳄鱼', '2016-9-27 14:29:54', [9027104], '38984bfb36f23713a35d14637b9fc0e9020e0712f018b8b20f39c8867bf72b65'),
    (667216, 248): (9027564, '钟利时', '2016-9-27 14:41:01', [9027434], '087766cac1d9254ae832e4cf2078fe8a1a3f6cd6353c8238b5d38954370d49f9'),
    (667216, 290): (9027631, '下水道里的鳄鱼', '2016-9-27 14:52:59', [9027564], 'c35c0e1a5bd99ac92ef4c73064fbd25e3319fc4c048f6e60fc8ff590992b8ef7'),
    (667216, 308): (9027716, '下水道里的鳄鱼', '2016-9-27 15:02:15', [], 'de9738f98d37ac670647e4a6c148029d1cdb1126cd2cee78baa2f9424c70b784'),
    (667216, 412): (9031743, '钟利时', '2016-9-28 13:18:10', [9030821], 'b0e855285ce34fe49a58423675d04591fcc97da4d1504bfdfe49a54fd20520fc'),
    (667216, 550): (9036393, '钟利时', '2016-9-29 13:09:00', [], '083954925e5e7a58823a9a4d231f5414817131c7cb32dad843496702c08c4c76'),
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
        if not any(str(t).encode()in b for t in (74770,667216)):continue
        obj=json.loads(b);t=int(obj['tid'])
        for p in obj['posts']:
            pid=int(p['pid'])
            if pid not in expect:continue
            c=p['content']
            refs=[int(m)for m in re.findall(r'(?i)(?<![a-z])pid=(\d+)',html.unescape(c))]
            assert pid not in found
            found[pid]=(t,p['post_time'],refs,sha(c.encode()))
            if pid==1650547:assert '跑步出来'in c
    assert h.hexdigest()==RAW and found==expect and len(found)==25
    print('北朝原始文件、25项发文编号、原内容散列与引用号通过。')
def check(book,north,mirror,pub,private=None):
    @lru_cache(None)
    def doc(t):return lines(north,NR,f'content/beichao/{t}.md')
    prod={r['编号']:r for r in csv.DictReader(io.StringIO(git(pub,PR,'production/list.csv').decode('utf-8-sig')))}
    cat={r['编号']:r for r in csv.DictReader(io.StringIO(git(pub,PR,'sources/cloud/catalog.csv').decode('utf-8-sig')))}
    for (t,i),(pid,a,stamp,refs,fp)in POSTS.items():assert doc(t)[i-1]==f'{a} 于 {stamp} 发表了：'
    # 北朝主题、首末行、镜像及旧库首行、非空白、独立分件散列。S0882两案、S0883和S0884。
    parts=[
        (667216,264,286,224,411,305,'3e0c0361ee11caaef452ca67e184408aa1f0afc73d9487c95736f81ff809759c'),
        (667216,552,570,474,826,286,'2671105a5dd615724ea24203fa12b0630c4a06540b5ed5433d235eae348c3003'),
        (74770,798,798,722,1184,203,'9525cb7fa9f51a4665335bff21c0073333490b7989809a434dde919c43a1d92b'),
        (74770,806,814,730,1193,217,'e9fbfb3580d53806ba2221d2a113e36ab86ae11124937e4546415b3f76961d8e'),
    ]
    assert not set('S0882 S0883 S0884'.split())&(prod.keys() | cat.keys())
    q=[]
    for t,start,end,j,k,length,fp in parts:
        body=doc(t)[start-1:end]
        m=lines(mirror,SR,f'content/9025/{t:06d}.md')[j-1:j+end-start]
        z=lines(book,HR,f'hugo/content/9025/{t:06d}.md')[k-1:k+end-start]
        if start==552:
            assert '1m 见方'in m[16]
            m[16]=m[16].replace('1m 见方','1m见方')
        assert body==m==[x.rstrip()for x in z]
        assert size(pack(body))==length and sha(pack(body))==fp
        q.append(norm(''.join(body)))
    t=doc(667216)
    assert '20:31 编辑'in t[249] and '第二种可能性'in t[551]
    b=pack(t[263:286]+['']+t[551:570])
    assert size(b)==591 and sha(b)=='439c88149c1ffd8dcfd4c9573e1ce330a4e26f0305cabc25d910c55af0f9e393'
    def mx(s):
        return [difflib.SequenceMatcher(None,norm(s),p,autojunk=False).find_longest_match().size for p in q]
    assert mx(''.join(t[191:196]))[:2]==[2,2] and mx(q[0])[1]==3
    u=doc(74770)
    assert '跑步出来'in u[797] and u[811:814]==u[819:822]
    assert u[1313]==u[811] and '搬凳子'in u[1315] and u[1315]!=u[813]
    assert mx(''.join(u[11:590]))[2:]==[4,4]
    assert '苏联'in u[693] and '苏联'in u[905]
    assert '临高启明WIKI'in doc(117150)[1019] and '尽管拿去'in doc(117150)[1031]
    published={'2400':[3,3,3,2],'N0088':[2,2,1,1],'N0096':[2,2,2,2],
               'S0785':[3,2,2,3],'2854':[2,2,2,2],'N0090':[2,1,2,2],'2122':[2,3,4,2]}
    for k,m in published.items():
        b=git(pub,PR,f'sources/cloud/text/{k}/manuscript.txt')
        assert sha(b)==cat[k]['存本SHA256']and mx(b.decode())==m
        if k!='2122':assert prod[k]['已生成音频']=='是'
    p=doc(707385)
    assert '科技馆展览计划大纲'in p[12779] and mx(''.join(p[12779:12948]))[:2]==[2,3]
    print('三版分件、同串改写、署名及项目七份公开稿通过。')
    if private:
        extra=[('024','N0034',[3,3,3,2]),('024','N0047',[3,3,3,2]),
               ('104','S0872',[2,1,2,1]),('109','S0881',[2,2,2,2])]
        for folder,k,m in extra:
            b=(private/f'cloud/{folder}/{k}/02 整理正文.txt').read_bytes()
            assert sha(b)==cat[k]['存本SHA256']and mx(b.decode())==m
        records=list(csv.DictReader((private/'records/audio/逐集视频.csv').read_text(encoding='utf-8-sig').splitlines()))
        assert [(r['卷号'],r['分P'])for r in records if '钟利时'in r['标题']]==[('1001','51')]
        assert {(r['卷号'],r['分P'])for r in records if '张允幂'in r['标题']}=={('2003','66'),('2003','76')}
        print('四份历史同署选本及项目分集通过。')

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
