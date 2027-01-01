"""核对原分件、选本和项目记录。调用 python3 check-readings-268.py 私存根 补遗根。"""
import csv
import hashlib
import io
from pathlib import Path
import re
import subprocess
import sys

if not __debug__:
    raise SystemExit('请启用断言')

BASE='609eef2e299e2c1f9064e52075c3d7361591c5fe'
SPECS={
    'S0600':('079',31,'collection-5-parts.csv','分件 SHA-256','杜易斌'),
    'S0358':('081',34,'forum-chapters.csv','校读分件 SHA-256','潘律'),
}
POINTS={
    'S0600':[
        (1,'说些什么','首段听道长讲话，动词后用“些什么”'),
        (59,'申请入社人员','入社人员择录'),
        (59,'穆敏和午木','计划拜访二人'),
        (69,'芳草地的学生','同一发文中的真学生，保留'),
        (71,'财务人员','午木提议派人管财务'),
        (71,'93学生','指社团经费，数字照录，末字试读社'),
        (71,'断然拒绝','杜易斌拒绝提议'),
        (77,'93学社虽然是民间社团','明指社团名称和性质'),
        (79,'聊写什么','问日常话题，第二字试读些'),
        (79,'后世的名人','以元老视角看后代所知名人，原读'),
        (79,'准备后世','指未通过审查时的后果，可按善后义理解，同音不改'),
        (81,'公务员考试和元老院的施政','答出两个话题'),
        (85,'学社的日常开支','学社承担支出'),
        (85,'会计','记账人员'),
        (85,'民间社团的内部财政','说明社团财政的管辖'),
    ],
    'S0358':[
        (31,'赵曼熊','政保局相关陈述'),
        (783,'加急密电','钱水协发给钱水廷'),
        (789,'赵慢熊','密电中用作类比，不能确定字形，保留原称'),
        (791,'钱水廷','收电人销毁纸张'),
        (1491,'赵慢熊','括注情报系统，视为同音异写供检索'),
        (2029,'帝国之熊','称号及同段姓名'),
        (2029,'赵曼熊','称号与本名同段出现'),
        (2449,'赵曼熊元老，又名','人物传记列别名'),
        (2449,'赵曼熊斯基','传内另载音译名和别称'),
        (2449,'首任第一副局长','交代政治保卫总局职务'),
        (2457,'帝国之熊·赵曼熊传','传记书名'),
        (2619,'赵曼熊办公室','政保总局场景标记'),
    ],
}
TRIALS={(71,117):('生','社'),(79,17):('写','些')}

def sha(x):
    return hashlib.sha256(x if isinstance(x,bytes)else x.encode()).hexdigest()

def verify(v,p):
    def table(path):
        data=subprocess.check_output(['git','-C',str(p),'show',BASE+':'+path])
        return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))
    projects={r['编号']:r for r in table('production/list.csv')}
    index={r['编号']:r for r in table('sources/cloud/catalog.csv')}
    queue={r['编号']for r in table('sources/cloud/queue-266.csv')}
    matches={k for k,r in projects.items() if re.search('艾琳|赵[曼慢]熊|五仙观|(?:69|93|96)学社',r['作品'])}
    assert matches=={'S0600','S0358','S0605'}
    for k in matches:
        assert all(projects[k][key]=='未见' for key in ['已生成音频','已制成视频','已上传B站'])
    evidence=[['编号','批次','发文号','分件','原分件行','原起位','选本行','选本起位','定位字数','作用与编辑判断','原分件行SHA256','选本行SHA256','固定链接']]
    edits=[['编号','选本行','位','原字','独立试读','选本行SHA256','试读行SHA256','独立试读全稿SHA256','回退全稿SHA256']]
    for k,(batch,count,file,field,author)in SPECS.items():
        assert k in queue and projects[k]['可开始制作']=='待核' and index[k]['分类']=='B'
        assert projects[k]['作品']==index[k]['作品'] and index[k]['署名']==author
        root=v/'cloud'/batch/k
        raw=(root/'02 整理正文.txt').read_bytes()
        assert sha(raw)==index[k]['存本SHA256'] and sha(raw)[:12]==projects[k]['版本指纹']
        original=raw.decode()
        lines=['']+original.splitlines()
        stars=[(i,m.start()+1,len(m.group()))for i,l in enumerate(lines)for m in re.finditer(r'\*+',l)]
        if k=='S0600':
            assert stars==[(77,132,2),(77,157,2),(99,18,2),(101,163,2),(103,196,2),(121,5,2),(131,334,2),(149,212,2)]
            assert lines[79].count('后世')==2 and original.count('93学生')==1
            for (i,pos),(before,after) in TRIALS.items():
                assert lines[i][pos-1]==before
                a=sum(map(len,original.splitlines(keepends=True)[:i-1]))+pos-1
                assert original[a]==before
                trial=original[:a]+after+original[a+1:]
                back=trial[:a]+before+trial[a+1:]
                assert back.encode()==raw
                edits.append([k,i,pos,before,after,sha(lines[i]),sha(trial.splitlines()[i-1]),sha(trial),sha(back)])
        else:
            assert stars==[(211,26,3),(447,306,2),(461,36,2),(497,102,2),(685,37,2),(729,104,2),(733,36,2)]
            assert original.count('赵曼熊')==20 and original.count('赵慢熊')==2
            assert '赵慢熊（情报系统）' in lines[1491]
        home,=v.glob('library/*官坛*/分书/'+k+' *')
        posts={int(r['顺序']):r for r in table('sources/'+file) if r['编号']==k and r['分区']=='正文'}
        chapters={int(r['顺序']):r for r in table('sources/cloud/chapters-'+batch+'.csv')if r['编号']==k}
        assert len(posts)==len(chapters)==count
        parts=[]
        old={}
        for n in range(1,count+1):
            rec=chapters[n]
            post=posts[n]
            assert rec['来源']==post['阅读地址'] and post['署名']==author
            chunk=(root/f'分章/{n:03}.txt').read_bytes()
            assert sha(chunk)==rec['SHA256']
            parts.append(chunk)
            path,=home.glob(f'分件/{n:03} *.txt')
            src=path.read_bytes()
            assert sha(src)==post[field]
            old[n]=['']+src.decode().splitlines()
        assert b''.join(parts)==raw
        for i,key,note in POINTS[k]:
            n,=[n for n,r in chapters.items() if int(r['起行'])<=i<=int(r['止行'])]
            rec=chapters[n]
            j=i-int(rec['起行'])+1
            l,r=old[n][j],lines[i]
            assert l.count(key)==r.count(key)==1,(k,i,key)
            assert l.replace('“','').replace('”','')==r.replace('“','').replace('”',''),(k,i)
            if i in (71,79,789,1491):
                assert l==r
            link=rec['来源']
            pid=link.split('#pid')[-1]
            assert pid== (posts[n].get('发文号')or posts[n]['章节号或发文号'])
            evidence.append([k,batch,pid,n,j,l.index(key)+1,i,r.index(key)+1,len(key),note,sha(l),sha(r),link])
    return {'readings-268.csv':evidence,'trials-268.csv':edits}

if __name__=='__main__':
    outputs=verify(*map(Path,sys.argv[1:]))
    for file,rows in outputs.items():
        with Path(__file__).with_name(file).open(encoding='utf-8-sig',newline='') as f:
            assert list(csv.reader(f))==[list(map(str,row))for row in rows]
    print('项目第266批、65件、27个位置和两处独立试读回退均通过。')
