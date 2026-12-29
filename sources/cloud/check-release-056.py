"""核对旧目录去向和论坛发文号。默认只用公库，可另核附录文件。"""
import argparse
import csv
import hashlib
import re
from functools import lru_cache
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE='b38ded90daeb971edfe9643f0894aa37051a94bc'
PREFIX='https://github.com/279760132/lgqm-supplement/blob/'+BASE+'/sources/'

def check(ok,msg):
    if not ok:
        raise ValueError(msg)

def sha(data):
    return hashlib.sha256(data).hexdigest()

@lru_cache(None)
def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))

@lru_cache(None)
def text(path):
    return path.read_text(encoding='utf-8')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cloud',type=Path,default=HERE)
    parser.add_argument('--archive',type=Path)
    parser.add_argument('--library',type=Path)
    parser.add_argument('--sources',nargs=2,metavar=('LGQM','BEICHAO'),help='兼容历批参数，本次只读项目表')
    args=parser.parse_args()
    cloud=args.cloud
    archive=args.archive or (args.library.parent/'cloud' if args.library else None)
    directory=cloud/'ready'
    def evidence(url,digest):
        check(url.startswith(PREFIX),url)
        name,num=url[len(PREFIX):].split('#L')
        path=cloud.parent/name
        line=int(num)
        check(line>=2 and sha((text(path).splitlines()[line-1]+'\n').encode())==digest,url)
        return rows(path)[line-2]
    loc=HERE/'anchors-056.csv'
    fixes=HERE/'release-056.csv'
    check(sha(loc.read_bytes())=='cb70b83c5b4c44679200021aa22de30c3b0797fd87d8f20c05f65b9c8a03d0fe','旧目录快照')
    check(sha(fixes.read_bytes())=='ee96cd13f54c8a43d169d0e0cc149c5b69759bfc34a67060f6c297306a3280ad','原页证据')
    anchors=rows(loc)
    check(len(anchors)==53 and sum(x['处理']=='已有转向' for x in anchors)==4,'旧目录数量')
    for x in anchors:
        old=evidence(x['历史行定位'],x['历史行SHA256'])
        check((old['编号'],old['核稿批次'],old['目录'],old['选本SHA256'])==
              (x['编号'],x['历史批次'],x['历史入口'],x['历史选本SHA256']),x['编号'])
    listing=text(directory/'README.md')
    current=dict(re.findall(r'^\| \[([\w-]+)\]\((\d+)\.md#',listing,re.M))
    catalog={x['编号']:x for x in rows(cloud/'catalog.csv')}
    check(set(current)=={x['编号'] for x in rows(cloud/'ready.csv')},'达标编号')
    seen=set()
    mapped=retired=0
    for source in [cloud/'release-033.csv',*sorted(cloud.glob('release-additions-*.csv'))]:
        for row in rows(source):
            file,anchor=row['目录'].split('#')
            k=row['编号']
            check(k.lower()==anchor.lower() and file=='ready/'+row['核稿批次']+'.md',k)
            page=text(cloud/file)
            match=re.findall(r'^#{2,3} '+re.escape(k)+r'$[^#]*',page,re.M)
            check(len(match)==1,(file,k))
            seen.add((file,k))
            if k in current:
                target=current[k]+'.md'
                check('\n## '+k+'\n' in text(directory/target),k+'现行目录')
                if file!='ready/'+target:
                    check('### '+k+'\n' in page and
                          re.search(r'### '+re.escape(k)+r'\n\n\[[^\n]+\]\('+re.escape(target+'#'+k.lower())+r'\)',page),k+'直接去向')
                    mapped+=1
            else:
                check(catalog[k]['分类']!='A' and '已改列 '+catalog[k]['分类']+' 类' in match[0],k+'改列')
                if k=='2868':
                    check('../review-048.md' in match[0] and '2868' in text(cloud/'review-048.md'),k)
                retired+=1
    check(all(('ready/'+x['历史批次']+'.md',x['编号']) in seen for x in anchors),'旧记录缺失')
    corrected=0
    for x in rows(fixes):
        k=x['编号']
        old=evidence(x['历史表定位'],x['历史行SHA256'])
        part=evidence(x['分章定位'],x['分章行SHA256'])
        origin=evidence(x['原辑定位'],x['原辑行SHA256'])
        check(k==old['编号']==part['编号']==origin['编号'] and
              part['顺序']==x['章节序'] and origin['楼层']==x['楼层'] and
              old['来源']==x['旧地址'] and part['来源']==origin['阅读地址']==x['校正地址'],k)
        a,b=[re.fullmatch(r'https://lgqmonline.top/thread-(\d+)-(\d+)-1.html#pid(\d+)',u)
             for u in [x['旧地址'],x['校正地址']]]
        check(a and b and a[1]==b[1] and a[2]=='1' and b[2]!='1' and
              a[3]==b[3]==x['发文号']==origin['发文号'],k+'发文号')
        if x['类别']=='附录':
            i=x['次序或原行']
            check(old['顺序']==i and old['SHA256']==x['附录SHA256'],k+'原附录')
            if archive:
                f=archive/x['批次']/k/'附录'/f'{int(i):03}.txt'
                check(sha(f.read_bytes())==x['附录SHA256'],k+'存本')
            if current.get(k)==x['批次']:
                section=text(directory/(x['批次']+'.md')).split('\n## '+k+'\n',1)[1].split('\n## ',1)[0]
                line,=[s for s in section.splitlines() if s.startswith('| '+i+' |') and x['附录SHA256'] in s]
                check('(<'+x['校正地址']+'>)' in line and '(<'+x['旧地址']+'>)' not in section,k+'目录页码')
                corrected+=1
        else:
            check(old['原行']==x['次序或原行'] and k=='S0451','校订旁证')
    print(f'056 核对 {len(seen)} 个历史入口，改指当前选本 {mapped} 个，改列 {retired} 个。现行附录核回 {corrected} 条页码，另核 1 条校订旁证。')

if __name__=='__main__':
    main()
