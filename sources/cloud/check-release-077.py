"""第077批同词、异稿和星号校勘证据复验。"""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from urllib.parse import unquote
from functools import lru_cache
from collections import Counter
import csv,re,subprocess

here=Path(__file__).resolve().parent
digest='6c399e9e1e01d15b0c0748c5f35324f48ec3b0f93c38b32dc4196b7c4f7c3317'
def check(value,label):
    if not value:raise ValueError(label)
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def h(x):return sha256(x).hexdigest()
def hu(x):return h(x.encode())
@lru_cache(None)
def source(repo,ref,path):
    return subprocess.check_output(['git','-C',repo,'show',ref+':'+path]).decode().splitlines()
def verify_sources(args,rows):
    repos={'lgqm':args.sources[0],'beichao':args.sources[1],'lgqm-sjk':args.sjk}
    refs={}
    for x in rows:
        if not x['来源行SHA256']:continue
        url=x['出处']
        name,ref,path,i=re.fullmatch(r'https://github.com/lzjluzijie/(lgqm|beichao)/blob/([0-9a-f]{40})/([^#]+)#L(\d+)',url).groups()
        lines=source(repos[name],ref,unquote(path))
        i=int(i)
        t=lines[i-1]
        check(hu(t)==x['来源行SHA256'],url)
        refs[x['待核编号'],i]=t
        if name=='beichao':
            nr=ref
            if x['署名或账号']!='按条目核题':
                header=next((s.split(' 于 ')[0]for s in reversed(lines[:i])if s.endswith('发表了：')and' 于 'in s),None)
                check(header==x['署名或账号'],url+' 发言署名')
    for k,i in [('2144',229),('2904',198)]:
        check(refs[k,i][44]=='*'and refs[k,i].count('*')==1,k+' 单星')
    check('弹药。配备'in refs['2144',1762]and'弹药**'in refs['2144',254],'跨句与双星')
    check('\\*你奶奶'in refs['2904',18],'原帖转义单星')
    check('安插的奸细'in refs['S0308',2066]and'安排在'in refs['S0308',1534],'同署两词')
    hits=subprocess.check_output(['git','-C',repos['beichao'],'grep','-niE','^(plhsj|命运选中的人) 于 .*发表了',nr,'--','content/beichao']).decode().splitlines()
    docs=set(); matches=[]
    for rec in hits:
        _,file,ln,head=rec.split(':',3)
        check(head.lower().startswith('plhsj 于 '),'同署发言统计')
        docs.add(file)
        lines=source(repos['beichao'],nr,file)
        for j in range(int(ln),len(lines)):
            if lines[j]=='---------':break
            if lines[j].startswith('>'):continue
            for _ in range(lines[j].count('你奶奶')):matches.append((Path(file).stem,j+1))
    check((len(docs),len(hits),matches)==(35,77,[('709625',18)]),'同署称谓')
    print('北朝同署35帖77次发言，称谓仅见原单星一处')
    if args.sjk:
        sj='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
        text=source(args.sjk,sj,'content/9025/709625.md')
        check(any('*你奶奶'in t.replace('\\*','*')for t in text),'2904 镜像')
    print('固定原始页面行证据',len(refs),'处通过')
def verify_archive(args,rows):
    data={};count=0
    for x in rows:
        k=x['对照编号']
        if not k:continue
        if k not in data:
            if x['存档批次']=='续校':
                if not args.library:continue
                p=next(args.library.glob('*续校/*/'+k+' */02 正文.txt'))
            else:
                if not args.archive:continue
                p=args.archive/x['存档批次']/k/'02 整理正文.txt'
            raw=p.read_bytes()
            check(h(raw)==x['选本SHA256'],k+' 选本指纹')
            data[k]=raw.decode().splitlines()
        line=data[k][int(x['选本行'])-1]
        check(hu(line)==x['选本行SHA256'],k+' 选行')
        if x['核查范围']=='待核点':
            check(('*'if k in ('2144','2904')else'**')in line,k+' 原标记')
        count+=1
    if args.archive:
        check(data['2144'][182][44]=='*','2144')
        a,b=data['S0600'],data['S0605']
        labels=['96学社','93学社','69学社','六九学社','**']
        check([''.join(a).count(x)for x in labels]==[6,19,30,1,8],'S0600 学社异写')
        check([''.join(b).count(x)for x in labels]==[52,0,0,0,0],'S0605 学社名称')
        check('93学社'in a[142]and'69学社'in a[152]and a[330].count('96学社')==5,'入社与末段')
        check('广州市政府'in b[2]and all('市政府门口'in b[x-1]for x in [37,39]),'市名及简称')
        check('代课的元老老师'in data['S0443'][208]and '兼职还是全职'in data['S0404'][16],'S0638他作用词')
        check('企划院瞎搞'in data['S0359'][6920]and'企划院瞎**规划'in data['S0601'][472],'S0601他作用词')
    if args.library:check(data['2904'][88][44]=='*','2904')
    print('私存稿',len(data),'份',count,'处通过')
def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--cloud',type=Path,default=here)
    p.add_argument('--sources',type=Path,nargs=2,metavar=('LGQM','BEICHAO'))
    p.add_argument('--sjk',type=Path)
    p.add_argument('--library',type=Path)
    p.add_argument('--archive',type=Path)
    args=p.parse_args()
    if args.sjk and not args.sources:p.error('--sjk 与 --sources 一起使用')
    table=here/'release-077.csv'
    check(h(table.read_bytes())==digest,'证据表指纹')
    rows=read(table)
    check(Counter(x['待核编号']for x in rows)=={'2144':9,'2904':8,'S0308':7,'S0638':5,'S0601':5,'S0600':25},'逐号行数')
    print('公开证据表通过，共',len(rows),'行')
    if args.sources:verify_sources(args,rows)
    if args.archive or args.library:verify_archive(args,rows)
if __name__=='__main__':main()
