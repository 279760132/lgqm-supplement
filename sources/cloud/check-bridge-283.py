"""python3 check-bridge-283.py 私存根 补遗根。只读原件，试读在内存生成并还原。"""
import csv
import hashlib
import io
from pathlib import Path
import re
import subprocess
import sys

K='S0639'
BASE='f3df4eda30ac6bb2be9dd0663adee560ae9704e8'
POINTS=[
 (5,'吴瘸子就是','出场的说书人'),(7,'李德甲','同行竞争起因'),
 (19,'和和','两个材料名之间，试读一处和'),
 (27,'**','首回绳索声，仍缺原字'),(41,'下回','第一回收场'),
 (65,'**','第二回藤条断裂前，仍缺原字'),(71,'下回','第二回收场'),
 (109,'下回','第三回收场'),(129,'在在场','前在跟打，后在属在场，两字均保留'),
 (145,'下回','第四回收场'),(145,'李德甲','回到茶馆与剧场的竞争'),
 (175,'射出','钱水协一方的步枪射击'),(177,'洞**出','下一拨人马入场，仍缺原字'),
 (181,'喷出','叶孟言一方有另一动词'),(187,'洞里','号召攻进山洞'),
 (187,'洞口','冲向洞口'),(189,'洞口','入口镜头'),(189,'洞内','转入洞内'),
 (209,'广州博物馆','说书人预告展览'),(209,'……”','预告收束后话语中断'),
 (211,'没说完','明确上一段说话未完'),(211,'打断','有人入场制止'),
 (211,'假药','带走说书人的案由'),(213,'是是','问报官者，试读一处是'),
 (213,'李德甲','说书人认出对手'),(215,'广州省博物馆','尾声地点，异称照录'),
 (217,'陈馆长','向馆长解释宣传失误'),(219,'做宣传','回扣说书人的任务'),
 (223,'玉碑','后续工作线索'),(227,'陈云轩','尾声明示姓名'),(229,'全文完','第五回末明确结束')]
def sha(s):
    return hashlib.sha256(s if isinstance(s,bytes)else s.encode()).hexdigest()

def select(path,number=K):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return [r for r in csv.DictReader(f)if r['编号']==number]

def verify(v,p):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud'
    data=subprocess.check_output(['git','-C',str(p),'show',BASE+':production/list.csv'])
    jobs={r['编号']:r for r in csv.DictReader(io.StringIO(data.decode('utf-8-sig')))}
    assert jobs[K]['可开始制作']=='待核'and jobs[K]['版本指纹']=='66274af8db87'
    assert {k for k,r in jobs.items()if re.search('探云手|文物猎人|项楚|陈云轩',r['作品'])}=={K,'2455'}
    for k in [K,'2455']:
        assert all(jobs[k][x]=='未见'for x in ['已生成音频','已制成视频','已上传B站'])
    for file in ['全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json']:
        source=(v/'records/audio'/file).read_text(encoding='utf-8-sig')
        assert not re.search('探云手|谢雨晨|文物猎人|项楚|周韦森|陈云轩|532215808|532215813',source)
    root=v/'cloud/078'/K
    body=(root/'02 整理正文.txt').read_bytes()
    assert sha(body)=='66274af8db8755a177cfbd82128fed63b563ae2007e1d1ee56417dabbc16342b'
    lines=body.decode().splitlines()
    ch=select(c/'chapters-078.csv')
    assert len(ch)==5
    chunks=[]
    for i,rec in enumerate(ch,1):
        b=(root/f'分章/{i:03}.txt').read_bytes()
        assert sha(b)==rec['SHA256']
        chunks.append(b)
    assert b''.join(chunks)==body
    rawhome,=v.glob('library/*官坛续收/分书/S0639 *')
    archive=select(p/'sources/continued-parts.csv')
    posts=select(c/'forum-parts-078.csv')
    assert len(archive)==7 and len(posts)==6
    originals=[]
    for r in posts:
        post,=[a for a in archive if a['发文号']==r['发文号']]
        assert post['署名']=='谢雨晨'and post['原帖位置']==r['固定链接']
        old,=(rawhome/'分件').glob(f"{int(r['分件']):03} *.txt")
        b=(root/'对照'/('发文'+post['发文号']+'.txt')).read_bytes()
        assert sha(b)==post['整理后 SHA256']==r['原分件SHA256']and old.read_bytes()==b
        originals.append(b)
    raw=b'\n'.join(originals).decode().splitlines()
    assert len(raw)==len(lines)==229
    assert [i for i,(u,w)in enumerate(zip(raw,lines),1)if u!=w]==[95]
    assert [(i,m.start()+1)for i,l in enumerate(lines,1)for m in re.finditer(r'\*\*',l)]==[(27,60),(65,17),(177,48)]
    assert lines[208][68]=='诗'and lines[208][79:]=='……”'
    assert lines[210][5:8]=='没说完'and lines[210][21:23]=='打断'
    assert lines[128][105:111]=='打在在场众人'
    out=[['编号','选本行','原分件序','原分件行','首位','定位长度','说明','行SHA256','来源']]
    for i,key,note in POINTS:
        r,=[r for r in posts if int(r['起行'])<=i<=int(r['末行'])]
        n=int(r['分件']);j=i-int(r['起行'])+1
        l=lines[i-1]
        assert originals[n-1].decode().splitlines()[j-1]==l and l.count(key)==1,(i,key)
        out.append([K,i,n,j,l.index(key)+1,len(key),note,sha(l),r['固定链接']])
    museum,=[r for r in select(c/'chapters-012.csv','2455')if r['顺序']=='1']
    b=(v/'cloud/012/2455/分章/001.txt').read_bytes()
    assert sha(b)==museum['整理SHA256']
    x=b.decode().splitlines()
    assert x==(c/'text/2455/manuscript.txt').read_text().splitlines()[:33]
    for i,key,note in [(15,'陈云轩','同署另作人名'),(19,'建立澳宋文博院','提议建院'),(23,'文博院长','称谓不同，仅作人物对照')]:
        l=x[i-1]
        assert l.count(key)==1
        out.append(['2455',i,1,i,l.index(key)+1,len(key),note,sha(l),museum['来源']])
    edits=[['编号','选本行','试略位','原字','选本行SHA256','试读行SHA256','单处试读全文SHA256','复原SHA256']]
    s=body.decode()
    for i,pos,char in [(19,39,'和'),(213,43,'是')]:
        line=lines[i-1]
        assert line[pos-2:pos]==char*2
        at=sum(map(len,s.splitlines(keepends=True)[:i-1]))+pos-1
        trial=s[:at]+s[at+1:]
        restored=trial[:at]+char+trial[at:]
        assert restored.encode()==body
        edits.append([K,i,pos,char,sha(line),sha(trial.splitlines()[i-1]),sha(trial),sha(restored)])
    return {'bridge-283.csv':out,'bridge-trials-283.csv':edits}

if __name__=='__main__':
    for name,result in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name).open(encoding='utf-8-sig',newline='')as f:
            assert [list(map(str,row))for row in result]==list(csv.reader(f))
    print('S0639六楼五回、两书34处定位、七份制作记录与两处独立试读回退通过')
