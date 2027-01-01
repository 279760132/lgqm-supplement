"""只读复核第111批三篇回帖、同源三版、两个仅定位项和一处转载答复。见 rights-111.md。"""
from pathlib import Path
import gzip,hashlib,html,json,zipfile,csv,io,re,argparse,subprocess,unicodedata,difflib
from functools import lru_cache
PR='9df216b94733202a8593920ff8c958b63aa9bfde'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
SR='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
HR='8f230206025d0cdf9686bd2cbf62e90e3984727a'
RAW='57e185e06811ee14c3c3eb26d456f0212b7bc0451d0d3755b2dae5aef327956a'
# (主题号, 北朝文本发文人行) 对应 (pid, 署名, 时间, 引向的发文号, content字段的 UTF-8 SHA-256)。
POSTS={
    (545990, 10): (5588395, 'footjob76', '2014-6-10 19:00:54', [], '89667f335f1d96c9d7558e810b7b2a92a3aebfc3871d18a113ee5baa2a1936db'),
    (545990, 74): (5589764, 'bingbing305', '2014-6-11 05:55:15', [], '3b31c1fc5228d8c5b4fe06da3ca89ec48224c02fe142b3ac18c9cf4454805101'),
    (545990, 102): (5589969, '哈罗哈', '2014-6-11 08:33:35', [], '3df51d7862f5734779e44d184a4a60355c64db7cf9a34343d9b42e767def28c3'),
    (545990, 318): (5592600, '小鬼头', '2014-6-11 18:19:20', [5589764], '163bb5dedcc904a6fc65e3fdd9b51b67cfb3490e2510f951163b15401cac0cd3'),
    (545990, 392): (5593518, '以一敌七', '2014-6-11 23:08:11', [], '4323015f016055902ae8b4468971ffde62423da72b0ddadcd3dcd1145785f950'),
    (545990, 424): (5594012, 'de9000', '2014-6-12 08:08:47', [5593518], '538a0d2f56dec7d6791a5fca2b2b5b8509f47ff23bfabe41d0c31d5b433f8ed0'),
    (545990, 468): (5594195, 'movemove', '2014-6-12 08:57:28', [5593518], 'e826b87b912be1b95fb57f06e1a11e40ae9cbb6c6927a781b2c40ca2b169f1ef'),
    (545990, 540): (5596468, 'joeyzh', '2014-6-13 00:25:26', [5589764], '83e4fd5c179f020782da9a0602314f6dd3abafa85557a45e520fb2917c86e661'),
    (547098, 10): (5619654, 'isdily', '2014-6-18 01:20:34', [], 'edf8ab9f743fb8757e4d4a6ebcb5aeb65372bb34319d99941eab3937fd187468'),
    (547098, 46): (5619783, 'bingbing305', '2014-6-18 03:12:26', [], '766fcf4818333b32ed23053d04b0b80b1772d06bfd5b2197751881251c1cf9ac'),
    (547098, 64): (5620006, 'de9000', '2014-6-18 08:10:56', [5619783], '8997ffc225ec45c049821a8b2dd099941af7fa3adf3c98333ec53a55ed47a2eb'),
    (547098, 226): (5624831, 'isdily', '2014-6-18 23:50:11', [5619783], '6b36b87a3feed8268b84557d4928d3c63638f1b13fffae5ab88885288514b8c0'),
    (547098, 320): (5625970, 'bingbing305', '2014-6-19 10:17:57', [5625774], '3f98a24fc1c2ecc685f19e310c69406618bb7e652d4dcb84fb498916f7a57f53'),
    (547441, 10): (5630147, 'bingbing305', '2014-6-20 01:16:07', [], '536b714785bdd694eceb5e6145dc6fa3a40d20f60a6542b839e879c07ddcaf91'),
    (594628, 10): (7016278, 'kkndlmf', '2015-6-1 23:24:19', [], '7b180dc58b5dc12e9f83410cb03ec1dbe2081b9db5ce1e8c429ddf6e88dda40e'),
    (594628, 284): (7021954, 'bingbing305', '2015-6-3 04:48:30', [], '50311e8c165467070b204981dc1370fbc0cd4a779394aa5a1788e7b448641862'),
    (759060, 10): (11874578, '人畜无害小白免', '2018-6-21 22:05:22', [], '2a45354fac215c6a143a5d55759422f00de040d9bb1bb58553942d5db9b93dc8'),
    (759060, 40): (11874667, '人畜无害小白免', '2018-6-21 22:25:57', [], 'ce245710ff1469ef38d8ba888d75adfc1aba4c3213089e25f85021486bc097ff'),
    (759060, 48): (11874722, '解放军-ZSC', '2018-6-21 22:35:16', [], 'f998d4b7711a7644669b19f5e91be3de514042b38d5eea6dd5fe1bf0994458b7'),
    (759060, 54): (11874732, '人畜无害小白免', '2018-6-21 22:37:19', [11874722], '95eca4c1b9c24551a831d4f1da3020c730994b41546100117e0cd64efd3e22cd'),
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
        if not any(str(t).encode()in b for t in (545990,547098,547441,594628,759060)):continue
        obj=json.loads(b);t=int(obj['tid'])
        for p in obj['posts']:
            pid=int(p['pid'])
            if pid not in expect:continue
            c=p['content']
            refs=[int(m)for m in re.findall(r'(?i)(?<![a-z])pid=(\d+)',html.unescape(c))]
            assert pid not in found
            found[pid]=(t,p['post_time'],refs,sha(c.encode()))
            if pid==5619783:
                assert c.count('<img')==2 and '残号声'in c and '字贴'in c
            if pid==5589764:
                assert c.count('<img')==1 and '依然'in c and '郝元传：血与纱'in c
    assert h.hexdigest()==RAW and found==expect and len(found)==20
    print('北朝原始文件、20项发文编号、原内容散列与引用号通过。')
def check(book,north,mirror,pub,private=None):
    @lru_cache(None)
    def doc(t):return lines(north,NR,f'content/beichao/{t}.md')
    prod={r['编号']:r for r in csv.DictReader(io.StringIO(git(pub,PR,'production/list.csv').decode('utf-8-sig')))}
    cat={r['编号']:r for r in csv.DictReader(io.StringIO(git(pub,PR,'sources/cloud/catalog.csv').decode('utf-8-sig')))}
    for (t,i),(pid,a,stamp,refs,fp)in POSTS.items():assert doc(t)[i-1]==f'{a} 于 {stamp} 发表了：'
    assert not set('S0885 S0886 S0887'.split())&(prod.keys()|cat.keys())
    def copies(n):
        return doc(n),lines(mirror,SR,f'content/9025/{n}.md'),lines(book,HR,f'hugo/content/9025/{n}.md')
    def plain(line):return line.split('![')[0].rstrip()
    t,m,z=copies(547098)
    assert '20:28 编辑'in t[47] and t[49:55]==m[49:55]==[s.rstrip()for s in z[54:60]]
    assert plain(t[55])==plain(m[55])==z[60].rstrip()
    assert '残号声'in t[55] and '字贴'in t[53] and '!['in t[55] and '!['in t[59]
    q1=[t[49],'',t[53],'',plain(t[55])]
    assert size(pack([t[51]]))==157
    t,m,z=copies(545990)
    assert '01:27 编辑'in t[75] and '郝元传：血与纱'in t[79] and t[79:84]==m[79:84]
    assert '!['in t[77] and plain(t[77])==z[90].rstrip()
    assert len(plain(m[77]))-len(plain(t[77]))==4
    assert plain(t[77]).replace(' ','')==plain(m[77]).replace(' ','')
    q2=[plain(t[77])]
    t,m,z=copies(594628)
    assert '04:50 编辑'in t[285] and t[289].startswith('”')and t[289].endswith('“')
    q3=t[287:296]
    assert [v.rstrip()for v in q3]==[v.rstrip()for v in m[267:276]]==[v.rstrip()for v in z[385:394]]
    q=[q1,q2,q3]
    assert [size(pack(v))for v in q]==[285,224,187]
    assert [sha(pack(v))for v in q]==[
        '718421f14849e5f7e08ed032b5fa34370421abca3db8b0828a56bb5177fd8ceb',
        'd8b808406ddae55d65577288d85415245188c7edf4c2ebb7b18fd5e88d155a59',
        '9f22ee3c111f13998a79d02ec8722d7eb0e7f577aa4ecbacc427fce5e6a5f68f']
    edited=q3.copy()
    edited[2]='“'+edited[2][1:-1]+'”'
    assert sha(pack(edited))=='1512fdac60ad491ca25be17811753a76f072f1edda69e75a79505e347312eb6c'
    u,v=doc(547098),doc(545990)
    annex=[[u[51]],['![]'+u[55].split('![]',1)[1],'']+u[57:60],['![]'+v[77].split('![]',1)[1],'']+v[79:84]]
    assert [size(pack(a))for a in annex]==[157,159,172]
    assert [sha(pack(a))for a in annex]==[
        '954e0658e277463cd9322700dd113eabef2cf097efea634393a5d34e4e3f883e',
        '3477379beae05a024d8e94a60ff6fb8ac25a4a7b44699bf1a29c5a6df67f9356',
        'ed9ded869a4ad70ef2b693217bb11305df361f772472363af8ef835c8287006a']
    # 下两处仅验证固定存档区间指纹，不导出内容。
    assert sha(pack(doc(547441)[9:120]))=='af78d4b89540982c355b0aceea29834e3160a7b9a5837990a0edfbc4f1900f36'
    assert sha(pack(doc(545990)[391:394]))=='ae93e8699fb1062db2bd2f10e209dd1f901046ef20f2b929372ac45c52798773'
    t=doc(759060)
    assert 'zhihu.com'in t[41] and '原创'in t[49] and '经原作者同意'in t[61]
    assert '679995.md'in cat['S0836']['来源']and cat['S0836']['署名'].startswith(POSTS[759060,54][1])
    def mx(b):
        return [difflib.SequenceMatcher(None,norm(''.join(v)),norm(b.decode()),autojunk=False).find_longest_match().size for v in q]
    expected={'2273':[2,5,3],'N0006':[4,3,5],'N0032':[2,3,3],'N0049':[2,2,2],
              'F14':[2,3,4],'F15':[3,3,3],'N0041':[2,3,2],'N0084':[2,3,2],
              '2803':[2,2,2],'2298':[4,5,16],'2638':[2,2,3]}
    for k,v in expected.items():
        b=git(pub,PR,f'sources/cloud/text/{k}/manuscript.txt')
        assert sha(b)==cat[k]['存本SHA256']and mx(b)==v
        if k not in {'2803','2298','2638'}:assert prod[k]['已生成音频']=='是'
        if k=='2298':
            tail=norm(''.join(q3))[148:]
            assert tail[:8]==tail[8:] and tail==norm(b.decode())[9759:9775]
    print('三篇选段、三版位置、两处仅定位、转载答复及十一份公开稿通过。')
    if private:
        for batch,k,v in [('036','N0058',[3,3,3]),('102','2433',[3,3,3]),('094','2337',[2,2,2])]:
            b=(private/f'cloud/{batch}/{k}/02 整理正文.txt').read_bytes()
            assert sha(b)==cat[k]['存本SHA256']and mx(b)==v
        rx=re.compile('郝元|午木|握手|姐夫|纸鬼|残号|bingbing305|548058|547098|594628|545990|血与纱|郝圆|好圆|血和纱|血與紗|女王同志|红旗杂志|完璧惨案|西华')
        for table in ('全书总表','八部制作清单','八部备份核验','公开稿件','底稿对照','逐集视频'):
            data=(private/f'records/audio/{table}.csv').read_text(encoding='utf-8-sig')
            assert not any(rx.search(str(r))for r in csv.DictReader(io.StringIO(data)))
        print('三份存稿与项目六张记录表的题名和署名检索通过。')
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
