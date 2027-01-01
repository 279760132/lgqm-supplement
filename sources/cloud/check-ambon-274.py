"""按原页、项目两版及同署行程核查《安汶笔记》。参数依次为私存根、补遗根、原书库根。"""
import csv
import hashlib
import io
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import quote

BASE='9cb3c91fc39fe2eb7da2153e65242987462c584e'
REV='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
DATA={
 '2324':('088','安汶笔记','e72e78ce06dd36ecf36cdb16c6f0e7a48feb99e4127afa26d5239480b01232fa','5b1dafac5405b82270225c23282d408fe8f9a00ded9bd94b776bb4bb591bac1f'),
 '2257-01':('065','吧城琐记','e7e308a9753f702671af43562ec5ab712bd4bc736d369c32abe2c454a1db1510','023e814b2ba2f2ab0e6a29fd390b70b3945e08ddc9ef569334aea7303c8e928e'),
}
POINTS={
 '2324':[
 (15,0,'官坛署名'),(16,0,'官坛1806入口'),(27,0,'旧页标已完结'),
 (42,0,'作者自述巴达维亚支线，叶白视角，资料笔记体'),
 (48,1,'第一题，维多利亚堡'),(57,3,'1月16日抵巴达维亚，萧合州考察橡胶，叙事者兼翻译'),
 (59,5,'1月20日出发'),(63,9,'2月18日到安汶，提及卫生情况'),
 (77,23,'第一题仅提华人社区'),(83,29,'一处双星'),(85,31,'两处双星'),
 (87,33,'第一题末，次日酒后，音乐场景仅记位置'),
 (89,35,'第二题，李安济'),(93,37,'唯一段为作者说明，橡胶与华人社区留空'),
 (98,39,'第三题，塔斯曼'),(101,41,'唯一段说明留名并回应催更，未承诺独立故事'),
 (106,43,'第四题，香料群岛'),(111,0,'最早写完该段及人物借鉴说明，附录一'),
 (115,45,'第四题开头已考察归来，音乐场景仅记位置'),
 (123,53,'补叙橡胶树长势，非第二题正文'),(129,59,'转述选址与作物比较'),
 (167,97,'夸克穷来函'),(169,99,'萧合州转交请柬'),(173,103,'两处双星'),
 (231,161,'夸克明称对话者叶白'),(247,177,'报告完成'),
 (254,181,'私人便条'),(256,183,'次日送信，夸克已离开'),(260,185,'作者文末标记')],
 '2257-01':[
 (207,3,'1635年1月16日H800到达巴达维亚'),(209,5,'萧合州与薛若望会合'),
 (211,7,'赴摩鹿加考察并指导橡胶种植'),(213,9,'同行叶白，具备翻译能力'),
 (243,39,'叙述预告萧合州在安汶逗留'),(441,231,'两人计划次日前往安汶'),
 (493,283,'薛若望提醒留意卫生'),(505,295,'薛若望目送H800离开')],
}
def sha(b):
    return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()

def git(p,r,file):
    return subprocess.check_output(['git','-C',str(p),'show',r+':'+file])

def table(p):
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))

def selected(p,k):
    return [r for r in table(p)if r['编号']==k]

def verify(v,p,o):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud'
    prod={r['编号']:r for r in csv.DictReader(io.StringIO(git(p,BASE,'production/list.csv').decode('utf-8-sig')))}
    assert prod['2324']['可开始制作']=='待核'
    assert {k for k,r in prod.items()if re.search('安汶|李安济|塔斯曼|吧城琐记',r['作品'])}=={'2324','2257','2257-01','2257-02','S0185'}
    assert {k for k,r in prod.items()if r['版本指纹']==DATA['2324'][3][:12]}=={'2324'}
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        t=(v/'records/audio'/name).read_text(encoding='utf-8-sig')
        assert not re.search('安汶笔记|李安济|塔斯曼|维多利亚堡|香料群岛|xiaoxindehua',t)
    out=[['编号','选本批','旧页行','选本行','总集行','注记分离稿行','历史页双星行','双星起位','说明','旧页行SHA256','选本行SHA256','来源']]
    for k,(batch,title,wfp,bfp)in DATA.items():
        path='data/wikitext/'+title+'.txt'
        src=git(o,REV,path)
        assert sha(src)==wfp
        old=['']+src.decode().splitlines()
        root=v/'cloud'/batch/k
        body=(root/'02 整理正文.txt').read_bytes()
        assert sha(body)==bfp and prod[k]['版本指纹']==bfp[:12]
        assert all(prod[k][key]=='未见'for key in ('已生成音频','已制成视频','已上传B站'))
        a=['']+body.decode().splitlines()
        parts=selected(c/f'chapters-{batch}.csv',k)
        assert len(parts)==4
        data=[]
        for i,row in enumerate(parts,1):
            b=(root/f'分章/{i:03}.txt').read_bytes()
            assert sha(b)==row['SHA256'] and b.decode().splitlines()==a[int(row['起行']):int(row['止行'])+1]
            data.append(b)
        assert b''.join(data)==body
        masks={}
        if k=='2324':
            assert [(r['分件名'],int(r['非空白字符']))for r in parts]==[('维多利亚堡',3615),('李安济',31),('塔斯曼',40),('香料群岛',6659)]
            assert '已完结'in old[27]and old[260]=='【全文完】'
            assert all(key in old[42]for key in ('支线','叶白','一组笔记'))
            assert [(i,l.strip('= '))for i,l in enumerate(old)if l.startswith('==')]==[(48,'维多利亚堡'),(89,'李安济'),(98,'塔斯曼'),(106,'香料群岛')]
            for first,last,single in [(89,98,93),(98,106,101)]:
                assert [i for i in range(first+1,last) if old[i].strip()and not re.fullmatch(r'</?div[^>]*>',old[i].strip())]==[single]
            assert '先空着吧'in old[93]and '橡胶'in old[93]and '华人社区'in old[93]
            assert '拥有名字'in old[101]and '快写完了'in old[101]and '空着'not in old[101]
            assert '选址的考察终于结束'in a[45]and '返回安汶'in a[45]
            assert body.decode().count('李安济')==1 and body.decode().count('塔斯曼')==2
            assert '萧合州'in a[3]and '叶白'in a[161]and '离开安汶'in a[183]
            history,=v.glob('library/*总集/历史底稿/23xx/2324 *.txt')
            draft,=v.glob('library/*复核/续核/校读稿/2324 */04 *.txt')
            assert sha(history.read_bytes())=='4a120af5365b662ab0eece8fdf5ab42458659c5f48530f8375f0870051a12cc3'
            assert sha(draft.read_bytes())=='f09e2637987e362f187603bd96bd3c57f42a638a7372a0c3cc97e5d1f796d6e5'
            for pattern in ['library/*续校/主线可开工/2324 */02 *.txt','library/*编校/主线可开工/2324 */02 *.txt']:
                other,=v.glob(pattern)
                assert other.read_bytes()==history.read_bytes()
            hist=['']+history.read_text(encoding='utf-8').splitlines()
            edit=['']+draft.read_text(encoding='utf-8').splitlines()
            assert hist[41:50]==edit[35:44]==a[35:44]
            annex=selected(c/'annex-088.csv',k)
            assert len(annex)==2
            for r,i in zip(annex,[111,42],strict=True):
                b=(root/'附录'/f"{int(r['顺序']):03}.txt").read_bytes()
                assert sha(b)==r['SHA256']and old[i]in b.decode().splitlines()
            assert [(i,m.start()+1)for i,l in enumerate(a)for m in re.finditer(r'\*\*',l)]==[(29,314),(31,55),(31,114),(103,180),(103,231)]
            masks={int(r['旧页行']):r for r in selected(c/'masked-124.csv',k)}
            assert sorted(masks)==[83,85,173]
        else:
            assert '1635年1月16号'in a[3]and 'H800'in a[3]and 'H800'in a[295]
            assert '萧合州'in a[7]and '橡胶'in a[7]and '叶白'in a[9]and '翻译'in a[9]
            assert '启程前往安汶'in a[231]and '最不卫生'in a[283]
        for n,i,note in POINTS[k]:
            h=d=w=col=''
            s=old[n]
            if i:
                assert a[i]==s.strip('= '),(k,n,i)
                if k=='2324':
                    h=5 if i==1 else i+(6 if i<=43 else 8)
                    d=i+(0 if i<=43 else 2)
                    assert hist[h]==edit[d]==a[i],(k,n,i,h,d)
            if n in masks:
                r=masks[n]
                w=r['历史页行']
                col='、'.join(str(m.start()+1) for m in re.finditer(r'\*\*',s))
                assert col==r['旧页双星起列']and r['旧行SHA256']==r['快照行SHA256']==sha(s)
            url='https://github.com/lzjluzijie/lgqm/blob/'+REV+'/'+quote(path)+'#L'+str(n)
            out.append([k,batch,n,i or '',h,d,w,col,note,sha(s),sha(a[i])if i else'',url])
    return [list(map(str,row))for row in out]

if __name__=='__main__':
    result=verify(*map(Path,sys.argv[1:]))
    with Path(__file__).with_name('ambon-274.csv').open(encoding='utf-8-sig',newline='')as f:
        assert list(csv.reader(f))==result
    print('2324与2257-01共八件、两附录、同源四份、五处遮字、项目七表和37处定位通过')
