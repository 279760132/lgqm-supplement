"""只读复验2599船期。依次传原书库、北朝备份、资料库根目录。"""
from hashlib import sha256
from pathlib import Path
import csv,re,subprocess,sys
from urllib.parse import quote

O='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
B='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
D='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
TITLE='灭绝濒危动物的引进和保护同人'
SITES={'原书库':('lgqm',O,'data/wikitext/{}.txt'),
       '北朝':('beichao',B,'content/beichao/{}.md'),
       '镜像':('lgqm-sjk',D,'content/9025/{}.md')}
HEAD='编号 资料库 页或帖号 行数 定位行 复核说明 行SHA256 来源'.split()
CHECKS=[
 ('原书库',TITLE,[273],'原第六节。首批为三月，后批空月数。'),
 ('北朝','762399',[1898,1940,1954],'首处原发，另两处为摘引，后批同缺。'),
 ('镜像','762399',[1706,1744,1758],'对应北朝同一线程，年字前多空格，月数仍缺。'),
 ('原书库','在临高启明同人系列',[1386],'参观愿望，不记船次。'),
 ('原书库','杭州站的新元老',[1390],'另述委托引进，与本船队未见明示关联。'),
 ('原书库','琉球之风',[64],'荷兰人购鸟养殖，与北朝647222对应。'),
 ('北朝','4090',[9012],'保护对象举例。'),
 ('北朝','596713',[1700],'讨论产地。'),
 ('北朝','647222',[30],'《琉球之风》修订帖，荷兰人购鸟养殖。'),
 ('北朝','654788',[14],'元老饮食话题。'),
 ('北朝','656277',[18],'动物灭绝话题。'),
 ('北朝','687942',[13014],'《欧洲行纪》读者建议舰队归航携鸟，不是船期记载。'),
 ('北朝','720794',[152],'同人《帝国的守岛人》帖内读者讨论。'),
 ('北朝','794149',[12],'保护动物问题。')]

def collect(orig,north,mirror):
    repos=dict(zip(SITES,(orig,north,mirror)))
    out=[]
    for site,k,lines,note in CHECKS:
        remote,sha,pattern=SITES[site]
        name=pattern.format(k)
        raw=subprocess.check_output(['git','-C',str(repos[site]),'show',sha+':'+name]).decode().splitlines()
        allmatches=[i for i,t in enumerate(raw,1)if '五艘满载' in t]
        main=k in (TITLE,'762399')
        assert allmatches==(lines if main else []),(k,allmatches)
        if k==TITLE:
            assert raw[308]=='==七=='and raw[320]=='==九=='
            assert not any(x.startswith('==八==')for x in raw)
        for j,i in enumerate(lines):
            s=raw[i-1]
            compact=''.join(s.split())
            if main:
                assert '1637年的月，五艘满载' in compact
                if not j:assert '1637年3月' in compact
            else:assert '渡渡鸟' in compact
            link='https://github.com/lzjluzijie/'+remote+'/blob/'+sha+'/'+quote(name)+'#L'+str(i)
            out.append(['2599',site,k,str(len(raw)),str(i),note,sha256(s.encode()).hexdigest(),link])
    return out

if __name__=='__main__':
    rows=collect(*sys.argv[1:])
    with Path(__file__).with_name('dates-104.csv').open(encoding='utf-8-sig',newline='')as f:
        assert list(csv.reader(f))==[HEAD]+rows
    print('2599船期复验',len(CHECKS),'份材料',len(rows),'处。未见第二船次月份。')
