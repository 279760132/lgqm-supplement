"""北朝历史回帖引用关系。仅离线读取，参数见 rights-108.md。"""
import argparse,csv,hashlib,html,io,json,re,subprocess,zipfile,gzip,unicodedata
from pathlib import Path
from functools import lru_cache
from collections import Counter
PUB='31f52fe9fcc79d0257bb49d8fa30a978afd59453'
NORTH='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
RAW='57e185e06811ee14c3c3eb26d456f0212b7bc0451d0d3755b2dae5aef327956a'
# (主题号, 北朝文本发帖人行) 对应 [pid, 署名, 时间, 原文引向的pid列表, content字段UTF-8散列]
POSTS = {
    (4199, 10560): [1068083, '钟利时', '2012-7-9 22:32:22', [], '9b69a4d1141b0abd34e7ca5a7acb5fbb9d8985e43c79c8d2d825eae67286ba38'],
    (4199, 22644): [8779380, 'xuelindiao', '2016-8-5 11:14:20', [8606290], 'c357ba66a5ee9b3770c20f10dbbc47546c7b76b267dfebdb79723b401d52c5ba'],
    (4199, 22730): [9520685, 'xuelindiao', '2017-1-28 17:23:32', [], '1ff62a8fe01de24fbaf0ec3853cfcb3e24bbd675f19f0de5ac28dfef616a75bc'],
    (4199, 22736): [9520799, '念力', '2017-1-28 18:07:23', [9520685], 'b58980ec43ef71e79dd896b3fa7c706c62af75caaf2af57ab655765b83f6953f'],
    (6064, 10): [62125, '海盗', '2011-10-10 23:07:25', [], 'a3081b0d06d885af7004540f2709864c354a3767847bde627ee7fd59a8343d11'],
    (104615, 1224): [8170177, 'xuelindiao', '2016-3-17 18:19:10', [], '67ac2cad95fd5322d7b6082b5cb779d2d291e8d64b39937a5dc0aa785fc5a13e'],
    (104615, 1230): [8171132, 'Scat', '2016-3-17 23:36:31', [8170177], 'f832886ee5c7199133204f5c16670b10b44736af5b55b6affaa5eaa5e406eb3c'],
    (117150, 1018): [8170007, 'xuelindiao', '2016-3-17 17:24:43', [], '67ac2cad95fd5322d7b6082b5cb779d2d291e8d64b39937a5dc0aa785fc5a13e'],
    (117150, 1024): [8178036, '钟利时', '2016-3-20 05:42:36', [8170007], '5d7e62ad86a480bdd5d214a3e9ec34467a79123bed629f0a93ba92ecf92fef0e'],
    (552996, 38): [5800650, 'Scat', '2014-7-27 11:28:17', [], '23dea2749017b63e9004e6f245e252aa91b413a3a0f1e8502e3235c6a2abb0bd'],
    (601568, 3504): [8166765, 'xuelindiao', '2016-3-16 18:37:49', [], 'b4eb00d145ce5ba39b9542275ea29e366ab023b6956bfb840c68c8af63dc8948'],
    (601568, 3510): [8166964, 'Scat', '2016-3-16 19:40:40', [8166765], '43d786c67adb14ae946551d30642b4fd8e1036e59c987f6905905c9138a44c4c'],
    (671638, 564): [9164361, 'xuelindiao', '2016-10-28 18:27:50', [], '95ec59bd6d2aeb2453debe06fbd96492d554c2f38eaa3cfcd761074327c03a4a'],
    (671638, 574): [9164547, '表情生动泰瑞尔', '2016-10-28 19:10:45', [9164361], '91b6c63deaee8e9bbb4495b04a89ad2eb260f435b3d07324d9138f06405183f5'],
    (671638, 1790): [9321960, '表情生动泰瑞尔', '2016-12-8 15:24:25', [], '0ec5a8828919a2bc89e6572888c13477c7de77a2f0bda8175e9c1e6cdda43feb'],
    (671638, 2072): [9354009, '表情生动泰瑞尔', '2016-12-17 09:43:18', [], '9f05b767104a1723f950a1706474948b6fd1ec05c8327d70c8e4db08b8d15a0c'],
    (671638, 2228): [9354111, '表情生动泰瑞尔', '2016-12-17 10:09:31', [], '4a33f5ecd65a637d9b7f23df274748d0d85807f3fee8247f4828c78825a9e3c0'],
    (681167, 4974): [11756257, 'xuelindiao', '2018-5-31 21:54:01', [], '78f76bf7551ab33adde1c78013dd06128a2fa6bc9d8b9ade443e67e8933f28dc'],
    (681167, 4980): [11756304, 'Scat', '2018-5-31 22:03:33', [11756257], '7b56425f6bc7d5cfd67fcbe651e39549109b4e906fee59172deac6d96bf4034f'],
    (681167, 4992): [11756352, 'xuelindiao', '2018-5-31 22:15:56', [11756304], '4bef69a4b5a3233b1f0fca2209a4e619b9779fad021637f53a870b1e8c4acb04'],
    (698606, 2606): [10060328, '薛定谔的猫DoA', '2017-5-29 10:55:27', [], 'bf39d27fc245820e1e5fab0b1b0fc75c668f814247c48e264acbe93d23600684'],
    (698606, 2784): [10079376, '六必治', '2017-6-2 21:20:45', [], 'aa10fb45ba9aead0e9dcc7df96b4f6fdb478b427129247b2e9cf44b5c9578451'],
    (698606, 2806): [10083592, 'xuelindiao', '2017-6-3 21:47:00', [], '319cdabd61a3124aff927119bbc8507cade21a2788dfed785a6bbe445cf9a683'],
    (698606, 2912): [10086282, '薛定谔的猫DoA', '2017-6-4 14:47:23', [10083592], 'ebf083b43fe0d3d278f4f81d7a14ed2b9f74afde0cbfd8846f0984d07ad56167'],
    (698606, 2924): [10086286, '薛定谔的猫DoA', '2017-6-4 14:47:48', [10079376], '87cbfc33d683ba05f49a0677de37b6f676c0b1c351b42f710ab9de5f2c8773b6'],
}
COUNT = {681167: 402, 4199: 2408, 698606: 123, 671638: 102, 117150: 56, 104615: 75, 601568: 259, 552996: 33, 6064: 31}
def sha(b):return hashlib.sha256(b).hexdigest()
def fold(s):return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold()if c.isalnum())
def git(root,rev,f):return subprocess.check_output(['git','-C',root,'show',rev+':'+f])
def getrefs(content):return [int(m[1])for m in re.finditer('(?i)(?:(?<![a-z])pid=|#pid)([0-9]+)',html.unescape(content))]
def verify_raw(f):
    h=hashlib.sha256();counts=Counter();seen=set()
    expected={p[0]:[n,p[2],p[3],p[4]]for(n,_),p in POSTS.items()}
    for b in f:
        h.update(b)
        if not b.strip():continue
        thread=json.loads(b)
        n=int(thread['tid']);posts=thread['posts']
        assert n not in counts
        counts[n]=len(posts)
        if n not in COUNT:continue
        for p in posts:
            pid=int(p['pid'])
            if pid not in expected:continue
            assert pid not in seen
            c=p['content'];seen.add(pid)
            assert expected[pid]==[n,p['post_time'],getrefs(c),sha(c.encode())]
    assert h.hexdigest()==RAW and seen==set(expected)
    assert (len(counts),counts.total(),sum(v>0 for v in counts.values()))==(5413,222890,5399)
    assert all(counts[n]==cnt for n,cnt in COUNT.items())
    print('原备份 5,413 个主题、222,890 条发文，所列25条原始内容指纹与引用关系通过。')
def verify(north,pub,private=None):
    @lru_cache(None)
    def doc(n):return git(north,NORTH,f'content/beichao/{n}.md').decode().splitlines()
    for (n,i),(pid,name,t,refs,h)in POSTS.items():
        assert doc(n)[i-1]==f'{name} 于 {t} 发表了：'
    assert len(POSTS)==25
    for n,a,b in [(601568,3504,3510),(104615,1224,1230),(681167,4974,4980),(681167,4980,4992),
                  (698606,2806,2912),(698606,2784,2924),(4199,22730,22736),(117150,1018,1024),(671638,564,574)]:
        assert POSTS[n,b][3]==[POSTS[n,a][0]]
    for n,i,text in [(601568,3506,'临高启明WIKI'),(104615,1226,'临高启明WIKI'),(104615,1238,'海盗和scat'),
                     (681167,4976,'临高启明公众号'),(681167,4988,'准奏'),(698606,2810,'临高启明WIKI'),
                     (698606,2786,'相声演员'),(698606,2932,'段子'),(4199,22664,'临高漫画'),(4199,22732,'更新'),
                     (117150,1020,'临高启明WIKI'),(671638,568,'章节划分'),(671638,586,'内容没变'),
                     (671638,1822,'几座后'),(671638,2100,'xx'),(671638,2270,'xx')]:
        assert text in doc(n)[i-1],(n,i,text)
    tbl={r['编号']:r for r in csv.DictReader(io.StringIO(git(pub,PUB,'sources/cloud/catalog.csv').decode('utf-8-sig')))}
    for k,cls in [('S0873','A'),('S0872','A'),('2787','A'),('S0418-14','A'),('2460-25','B')]:
        assert tbl[k]['分类']==cls
    print('25处署名及发帖时间、9对引用关系、选本分类和关键行定位通过。')
    if private:
        for batch,k,n,points in [('077','S0418-14',698606,[(2700,179),(2748,227),(2766,245)]),
                                 ('080','2460-25',671638,[(1822,155),(2100,405),(2270,527)]),
                                 ('104','S0872',4199,[(10562,1),(10564,3)])]:
            b=(private/'cloud'/batch/k/'02 整理正文.txt').read_bytes()
            assert sha(b)==tbl[k]['存本SHA256']
            a=b.decode().splitlines()
            for i,j in points:assert fold(doc(n)[i-1])==fold(a[j-1])
        print('章节对应位置与存稿指纹通过。')
if __name__=='__main__':
    if not __debug__:raise SystemExit('请勿使用 -O')
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('north','pub'):p.add_argument(key,type=Path)
    p.add_argument('private',nargs='?',type=Path)
    p.add_argument('--threads',type=Path,help='完整 thread.jsonl、其 gzip 压缩文件或包含该文件的 ZIP')
    arg=p.parse_args()
    verify(arg.north,arg.pub,arg.private)
    if arg.threads:
        if zipfile.is_zipfile(arg.threads):
            with zipfile.ZipFile(arg.threads)as z,z.open('thread.jsonl')as f:verify_raw(f)
        else:
            with (gzip.open if arg.threads.suffix=='.gz'else open)(arg.threads,'rb')as f:verify_raw(f)
