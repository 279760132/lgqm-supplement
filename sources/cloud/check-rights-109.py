"""只读核对北朝18个固定发文、分署、正文版本差异及项目同署选本。见 rights-109.md。"""
from pathlib import Path
import gzip,hashlib,html,json,zipfile,csv,io,re,argparse,subprocess,unicodedata,difflib
from functools import lru_cache
PR='993a7cda6c2d289a15b503a1cb73afbd16513cea'
NR='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
SR='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
HR='8f230206025d0cdf9686bd2cbf62e90e3984727a'
CR='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
RAW='57e185e06811ee14c3c3eb26d456f0212b7bc0451d0d3755b2dae5aef327956a'
# (主题号, 北朝文本发文人行) 对应 (pid, 署名, 时间, 引向的发文号, content字段的 UTF-8 SHA-256)。
POSTS={
    (663446, 198): (8959142, '下水道里的鳄鱼', '2016-9-12 19:54:03', [], '47a7841242e3856de96d26ed979c7f7e31dda8cb30299f24c3c7b4f2e3d6f3c9'),
    (663446, 244): (8959152, '下水道里的鳄鱼', '2016-9-12 19:58:04', [], '334e899db02a5a388d745b534fee4f05667359f4c443d1fee9b891cf9f607337'),
    (663446, 264): (8959158, '下水道里的鳄鱼', '2016-9-12 19:59:10', [], 'a779637b5fe547fdc05a63d83b94f427f1bacd4e87ddf280466b4dbc7f252c4a'),
    (663446, 300): (8959171, '下水道里的鳄鱼', '2016-9-12 20:03:17', [], 'a5e8ed66e7745f40b281eb8be47a32d970c8a04cf06d40b35970a7775c5ab186'),
    (663446, 310): (8959177, '下水道里的鳄鱼', '2016-9-12 20:04:15', [], '73c04ddfba7199f75a2afc68d8eddca9ced953fbddb8823fefd495250b4216b1'),
    (663446, 330): (8959180, '下水道里的鳄鱼', '2016-9-12 20:05:00', [], '85a82d72cd9b9efa6a46f97c202c729e9706d4433ef055280b3bdcfe38a9f475'),
    (663446, 340): (8959194, '下水道里的鳄鱼', '2016-9-12 20:08:46', [], 'e2b8cd3c4444d0ce7e2fe9e8fcea418576a46cd26302bc6653a57edde19d9005'),
    (663446, 362): (8959218, '下水道里的鳄鱼', '2016-9-12 20:14:22', [], 'a63f5669b7b0181f44ee9b45400d19e34711d616038e2b8b666d9237ae84684f'),
    (663446, 378): (8959267, '下水道里的鳄鱼', '2016-9-12 20:29:47', [8921845], '49882ec4d1488e0ed3b06362b353739471834241dec473fc56ed41c38191bec4'),
    (666536, 210): (9009922, '下水道里的鳄鱼', '2016-9-23 15:36:15', [9009679], '31c70d1167b023cf28f98f4d5bb194faea875d11942af9386930e2100b35ff65'),
    (666536, 236): (9010053, '下水道里的鳄鱼', '2016-9-23 16:05:18', [9009472], 'f5f2e64472624acc9813365ae550db44155addc2f4b2bdcffb746a59ee288c82'),
    (639494, 942): (8583913, '真红骑士', '2016-6-21 22:53:21', [8583379], 'cf508273593836ec667e0b7b55c4434831db66612d79ac5426d1a5c0986349d6'),
    (639494, 956): (8584296, '钟利时', '2016-6-22 03:43:09', [8583913], 'be413c01537420d4af74e20f3c87fcf595eeaa6553fa7a82a3bf3a6e3a275763'),
    (639494, 984): (8584549, '传福音者', '2016-6-22 08:42:53', [8584296], '08bfc4119c4709aacd88c1cced373d2c15c3e51dc9bb7458a5e721ceb603e881'),
    (702436, 10): (10055314, 'corsola', '2017-5-27 21:38:03', [], 'e637567b0dd6938e257e20b300598e31c5614932522963fdbdde6fd6ed586ed3'),
    (702436, 38): (10056053, '翔龙', '2017-5-28 01:12:11', [], 'e1c5132f720c7649cfd5e5e44df44d16c5ff41706687a9b68f11024af8cd355e'),
    (702436, 48): (10056086, 'corsola', '2017-5-28 01:49:09', [10056053], 'e001772b8aebb979e5b8068db9ea04101aa548447b6defec373153b3ec75a5d3'),
    (702436, 86): (10056600, '汉家天子使', '2017-5-28 09:53:24', [], '671c7e523c6203a8cf5df58c50393f277ee3e2bf55da8d4b17bb549ad9c7c4d1'),
}
ALIGN=[
 (663446,202,240,4,172,72,106,2135,1908,1812,288),
 (663446,246,260,4,171,46,58,978,897,884,262),
 (663446,266,296,4,169,58,90,1315,1224,1205,409),
 (663446,312,326,4,170,12,22,642,574,551,140),
 (663446,344,358,4,172,8,22,822,764,757,202),
 (666536,254,304,5,255,32,72,1821,1464,1405,210),
 (666536,306,332,5,256,22,46,899,820,796,105)]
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
        if not any(str(t).encode()in b for t in (663446,666536,639494,702436)):continue
        obj=json.loads(b);t=int(obj['tid'])
        for p in obj['posts']:
            pid=int(p['pid'])
            if pid not in expect:continue
            c=p['content']
            refs=[int(m)for m in re.findall(r'(?i)(?<![a-z])pid=(\d+)',html.unescape(c))]
            assert pid not in found
            found[pid]=(t,p['post_time'],refs,sha(c.encode()))
            if pid==10056600:
                assert re.search(r'敢同&nbsp; &nbsp; 争高下，不向&nbsp; &nbsp;&nbsp; &nbsp;让半分',c)
    assert h.hexdigest()==RAW and found==expect and len(found)==18
    print('北朝原始文件、18项发文编号、原内容散列与引用号通过。')
def check(book,north,mirror,pub,private=None):
    @lru_cache(None)
    def doc(t):return lines(north,NR,f'content/beichao/{t}.md')
    prod={r['编号']:r for r in csv.DictReader(io.StringIO(git(pub,PR,'production/list.csv').decode('utf-8-sig')))}
    cat={r['编号']:r for r in csv.DictReader(io.StringIO(git(pub,PR,'sources/cloud/catalog.csv').decode('utf-8-sig')))}
    assert 'S0881'not in prod and {k for k,r in cat.items()if r['署名']=='钟利时'}==set('2400 N0034 2122 N0088 N0096 2122-01 2122-02 2122-04 S0872'.split())
    for (t,i),(pid,a,stamp,refs,fp)in POSTS.items():assert doc(t)[i-1]==f'{a} 于 {stamp} 发表了：'
    t=doc(639494);m=lines(mirror,SR,'content/9025/639494.md');z=lines(book,HR,'hugo/content/9025/639494.md')
    assert '真红骑士 于 'in t[9]and '03:46 编辑'in t[957]
    assert t[967:980]==[x.rstrip()for x in z[1429:1442]]
    assert t[967:980]==[x.replace(' Sherman ','Sherman')if i==884 else x for i,x in enumerate(m[873:886],874)]
    assert m[883].count(' Sherman ')==2
    full=pack(t[967:980]);chosen=pack([t[967],'']+t[971:980]);note=pack([t[969]])
    assert [size(x)for x in [full,chosen,note]]==[576,530,46]
    assert sha(full)=='7ef55f9159a577043f34b0fb8c03125410b8844c0742e8b6629da872101996ef'
    assert sha(chosen)=='433636e12fe276444b58b4a367f549e61fefdc70aba8cd605db0aacb8415ce6e'
    assert sha(note)=='7e25ea990b7a1a6fffff4ee5114f123b4ee49b99b1ffc3b18a723e9b7680ce89'
    assert doc(702436)[9].startswith('corsola 于 ')and '楼主'in doc(702436)[39]and 'WIKI'in doc(702436)[39]and 'wiki'in doc(702436)[57]
    assert '临高启明WIKI'in doc(117150)[1019]and '尽管拿去'in doc(117150)[1031]
    def longest(s):return difflib.SequenceMatcher(None,norm(s),norm(full.decode()),autojunk=False).find_longest_match().size
    for k in ('2400','N0088','N0096'):
        b=git(pub,PR,f'sources/cloud/text/{k}/manuscript.txt')
        assert sha(b)==cat[k]['存本SHA256']and prod[k]['已生成音频']=='是' and longest(b.decode())==2
    p=doc(707385)
    assert '科技馆展览计划大纲'in p[12779] and longest(''.join(p[12779:12948]))==3
    if private:
        q=(private/'cloud/036/2656/02 整理正文.txt').read_bytes()
        assert sha(q)==cat['2656']['存本SHA256']and longest(q.decode())==4
        records=list(csv.DictReader((private/'records/audio/逐集视频.csv').read_text(encoding='utf-8-sig').splitlines()))
        hits=[(r['卷号'],r['分P'])for r in records if '钟利时'in r['标题']]
        assert hits==[('1001','51')]
    print('署名、题签、说明、版本及项目分集对照通过。')
    for t,a,b,v,c,i,j,l,r,matched,longest_block in ALIGN:
        ref=lines(book,CR,f'content/{v:04}/{c:04}.md')
        x=norm(''.join(doc(t)[a-1:b]));y=norm(''.join(ref[i-1:j]))
        diff=difflib.SequenceMatcher(None,x,y,autojunk=False)
        assert (len(x),len(y),sum(u.size for u in diff.get_matching_blocks()),diff.find_longest_match().size)==(l,r,matched,longest_block)
    assert '吹牛写了'in doc(663446)[333]and '吹牛的设定'in doc(663446)[367]and '脑洞'in doc(663446)[393]
    assert '按照吹牛的设定'in doc(666536)[249]
    print('七个对照片段及讨论语境通过。')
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
