"""第277批。核验原帖分件、作者前言与原注、跨作同文。参数为私存根、补遗根、原书库根。"""
from collections import defaultdict
import csv
import hashlib
import io
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

BASE='6b7ecd5e357707e7dd231a85625edaa827ba2041'
REF='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
BOOKS={
 '2846':('阿贵正传','forum-chapters.csv',5,'cf3fbda194a8577ada1158575bd2dc78e0df8d8835a15ad1d5b928c46ea68122'),
 'S0194':('大宋女县长','continued-parts.csv',14,'27e3af4bb48e223cb900b64e3386e734dd280af30dae44c2bdccb451996fbe4c')
}
NOTES=[
 (1,1,'首发','作者说明首发平台'),
 (1,3,'2015','创作首节时形成另一个草稿'),
 (1,5,'2019','重启并写完《阿贵正传》的年份'),
 (1,5,'写完','明确完结'),
 (1,5,'没写入','山阴女县长设定保留，草稿正文未收入'),
 (1,9,'临时把女主换成','另作改用张允幂及余姚背景'),
 (3,1,'阿贵正传','第二节原注指向山阴县长设定'),
 (5,1,'阿贵正传','第十节原注指回中篇'),
 (5,1,'大阶梯事件','原注另指漫画，非补稿')
]
LOC={
 '2846':[(313,'**','第三节疑处'),(507,'监守自盗','点明劫案内情'),
 (519,'官绅一体纳粮','税制起因'),(521,'山阴（女）知县','县令身份未明写姓名'),
 (523,'山阴（女）知县','女县令拒绝变更'),(525,'五名士子','哭庙伤亡人数'),
 (525,'十一个','被捕人数'),(527,'至辰刻','引文有时标'),
 (543,'**','第五节第一处疑点'),(555,'监守自盗','以假案掩盖盗窃'),
 (565,'**','第五节第二处疑点'),(613,'正式落幕','案结'),
 (615,'绍兴府哭庙案','县志回顾'),(621,'坚守自盗','同案同音异写，原读'),
 (621,'拿着补偿的钱离开','可以获释'),(623,'大米','人物反问收束')],
 'S0194':[(89,'江清月','明确山阴县长姓名'),(981,'官绅一体纳粮','交代征税时地'),
 (983,'五名士子','同场伤亡人数'),(983,'十一个','同场被捕人数'),
 (985,'笔记','引文另附注1'),(989,'张福庆','转向目击者，不承接劫案'),
 (1171,'江清月','后文再及山阴县长')]
}

def sha(b):
    return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()

def git(p,r,file):
    return subprocess.check_output(['git','-C',str(p),'show',r+':'+file])

def read(p):
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))

def flat(lines):
    s=[];pos=[]
    for i,l in enumerate(lines,1):
        for j,ch in enumerate(l,1):
            for c in unicodedata.normalize('NFKC',ch).casefold():
                if c.isalnum():s.append(c);pos.append((i,j))
    return ''.join(s),pos

def overlaps(lines):
    a,x=flat(lines['2846']);b,y=flat(lines['S0194'])
    idx=defaultdict(list)
    for i in range(len(a)-14):idx[a[i:i+15]].append(i)
    for j in range(len(b)-14):
        for i in idx.get(b[j:j+15],[]):
            if i and j and a[i-1]==b[j-1]:continue
            n=15
            while i+n<len(a)and j+n<len(b)and a[i+n]==b[j+n]:n+=1
            yield [*x[i],*x[i+n-1],*y[j],*y[j+n-1],n,sha(a[i:i+n])]

def verify(v,p,o):
    if not __debug__:raise SystemExit('请启用断言')
    src=p/'sources'
    prod={r['编号']:r for r in csv.DictReader(io.StringIO(git(p,BASE,'production/list.csv').decode('utf-8-sig')))}
    old=git(o,REF,'data/wikitext/阿贵正传.txt')
    assert sha(old)=='6dd48295b6b95b071060c126cc768f9d31dc4b0fef4697ed635027177b4d531f'
    wiki=old.decode().splitlines()
    assert '波尔布特'in wiki[6]and '2015-10-1'in wiki[19]and '未完结'in wiki[25]
    assert '4068288677'in wiki[10]and '615964'in wiki[7]
    legacy,=[r for r in read(src/'links.csv')if r['编号']=='2846'and r['来源组']=='穿越科普馆及作者']
    assert '女县长'in legacy['依据']and '2015'in legacy['依据']
    previous,=[r for r in read(src/'cloud/pending-review-066.csv')if r['编号']=='2846']
    assert previous['历史实存件数']=='3523'and previous['异号命中件数']=='0'
    assert prod['2846']['可开始制作']=='待核'and prod['S0194']['可开始制作']=='否'
    receipts=v/'records/audio'
    for file in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        assert not re.search('阿贵正传|阿貴正傳|大宋女县长|绍兴府三大案|绍兴府哭庙案|未庄大劫案|532225726|532547909',(receipts/file).read_text(encoding='utf-8-sig'))
    same=[r for r in read(receipts/'底稿对照.csv')if '波尔布特'in r['作者']]
    assert len(same)==55 and {(r['卷号'],r['书目'])for r in same}=={('1001','张岱临高见闻录')}
    out=[['编号','分区','分件序','发文号','整稿行','分件行','起位','长度','说明','分件行SHA256','固定链接']]
    books={}
    for k,(title,source,n,h)in BOOKS.items():
        assert prod[k]['作品']==title and prod[k]['版本指纹']==h[:12]
        assert all(prod[k][key]=='未见'for key in ['已生成音频','已制成视频','已上传B站'])
        root,=v.glob('library/*官坛*/分书/'+k+' '+title)
        body=(root/'02 校读正文.txt').read_bytes()
        assert sha(body)==h
        lines=books[k]=body.decode().splitlines()
        refs=[r for r in read(src/source)if r['编号']==k]
        assert all(r['署名']=='波尔布特'for r in refs)
        parts=[r for r in refs if r['分区']=='正文']
        ann=[r for r in refs if r['分区']!='正文']
        assert len(parts)==n
        def load(r,sub):
            fp,=(root/sub).glob(f"{int(r['顺序']):03} *.txt")
            b=fp.read_bytes()
            assert sha(b)==(r.get('整理后 SHA256')or r['校读分件 SHA-256'])
            return b
        def record(r,i,j,l,key,note):
            url=r.get('原帖位置')or r['阅读地址']
            pid=r.get('发文号')or r['章节号或发文号']
            assert url.endswith('#pid'+pid)and l.count(key)==1,(k,i,j,key)
            out.append([k,r['分区'],r['顺序'],pid,i,j,l.index(key)+1,len(key),note,sha(l),url])
        blobs=[load(r,'分件')for r in parts]
        assert b'\n'.join(blobs)==body
        starts=[1]
        for b in blobs:starts.append(starts[-1]+len(b.splitlines())+1)
        for i,key,note in LOC[k]:
            z,=[z for z in range(n)if starts[z]<=i<starts[z+1]-1]
            j=i-starts[z]+1
            line=blobs[z].decode().splitlines()[j-1]
            assert line==lines[i-1]
            record(parts[z],i,j,line,key,note)
        if k=='2846':
            assert all(r['页面时间'].startswith('2019-11-20')for r in parts)
            assert [r['章节号或发文号']for r in parts]==['532225720','532225722','532225724','532225725','532225726']
            assert lines[174]==wiki[207]
            assert [(i,m.start()+1)for i,l in enumerate(lines,1)for m in re.finditer(r'\*\*',l)]==[(313,23),(543,11),(565,20)]
        else:
            assert len(ann)==7
            notes={int(r['顺序']):(r,load(r,'附录').decode().splitlines())for r in ann}
            assert '第一节'in notes[1][1][2]and '2019年我才重新动笔把《阿贵正传》写完'in notes[1][1][4]
            assert '这段故事就没写入《阿贵正传》'in notes[1][1][4]
            for z,j,key,note in NOTES:
                r,a=notes[z]
                record(r,'',j,a[j-1],key,note)
    x,y=books['2846'],books['S0194']
    assert x[524][14:97]+x[524][106:]==y[982]
    assert x[526][:25]+x[526][29:72]+x[526][73:]+'（注1）'==y[984]
    matches=list(overlaps(books))
    assert [m[8]for m in matches]==[18,74,26,38]
    assert all(m[0]>=519 and m[2]<=527 for m in matches)
    cols=['2846起行','起位','2846止行','止位','S0194起行','起始字位','S0194止行','结束字位','归一字数','归一同文SHA256']
    return {'agui-277.csv':out,'agui-matches-277.csv':[cols]+matches}

if __name__=='__main__':
    for name,rows in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name).open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in rows]
    print('2846与S0194，19正文分件、7附记、32处定位、4段同文、三处遮字及项目记录核验通过')
