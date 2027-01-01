"""2804 只核字形与图位。私存根目录 补遗根目录 [--original 原书库] [--snap 两季回放文件所在目录]。"""
import argparse,csv,io,hashlib,re,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
HERE=Path(__file__).resolve().parent
K='2804'
BASE='ad2aca830102345abdbb1ebbcb5e535b1ae1e366'
WIKI='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def sha(x):return hashlib.sha256(x.encode()if isinstance(x,str)else x).hexdigest()
def get(repo,rev,name):return subprocess.check_output(['git','-C',str(repo),'show',rev+':'+name])
def parse(data):return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))
def verify(v,p,original=None,snap=None):
    def old(name):return get(p,BASE,name)
    def rows(name):return [r for r in parse(old('sources/cloud/'+name+'.csv'))if r['编号']==K]
    cat={r['编号']:r for r in parse(old('sources/cloud/catalog.csv'))}
    jobs={r['编号']:r for r in parse(old('production/list.csv'))}
    assert cat[K]['署名']=='红的领巾' and '红的领巾'in cat['2160']['署名'] and cat[K]['分类']=='B'and jobs[K]['可开始制作']=='待核'
    d=v/'cloud/088'/K
    body=(d/'02 整理正文.txt').read_bytes();a=['']+body.decode().splitlines()
    assert sha(body)==cat[K]['存本SHA256']=='a060008e666ea55f441bd476c377517a8ff8730fe1d318255726a9396faeff32'
    pieces=[(d/f'分章/{i:03}.txt').read_bytes()for i in (1,2)]
    assert body==b''.join(pieces) and [len(''.join(z.decode().split()))for z in pieces]==[16771,10800]
    assert [sha(z)for z in pieces]==[r['SHA256']for r in rows('chapters-088')]
    assert '吞楼'in (d/'附录/004.txt').read_text()and a[167][4:-1].strip()==(d/'附录/003.txt').read_text().strip()
    assert len(a)==308 and a[307].startswith('全剧终')
    other=(v/'cloud/026/2160/02 整理正文.txt').read_bytes()
    assert sha(other)==cat['2160']['存本SHA256']
    b=other.decode().splitlines()[24]
    assert b[651:654]=='正所谓'
    assert a[83][45:48]=='开起门'and a[87][105:107]=='幵门'and a[89][21:24]=='幵幵门'and a[93][4:7]=='开了门'
    assert a[87][13:16]=='鲁智深'and a[89][6:8]=='门外'
    assert a[93][19:26]=='正所请知己知彼'and a[103][22]=='豢' and a[103][36]=='广'
    assert a[191][262:266]==a[197][5:9]=='阿贵老娘'and a[191][269:271]==a[195][18:20]=='讨饭' and a[195][5:11]=='阿贵老年当年'
    assert a[231][17]=='娶'and a[247][28]=='取'
    assert a[21][29:31]=='所长'and a[143][19:22]=='小队长'
    assert a[235][49:51]=='提议'and a[237][9:11]=='伴奏'and a[239][7:9]=='唱完'and a[239][19:21]=='合影'
    assert a[243][19:21]==a[245][25:27]==a[247][10:12]=='鞠躬' and a[247][16:18]=='仪式'
    assert not re.search('如图|图中|见图|下图|参看|上图|图示|这图|附图|图里',body.decode())
    cues=[(87,106,'幵','开','同场动作，第89、93行'),(89,22,'幵','开','叠用前字，第87、93行'),(89,23,'幵','开','叠用后字，第87、93行'),(93,22,'请','谓','只作试校，同署线索2160第25行652至654位，另篇非异本'),(103,23,'豢','','无可靠异文'),(103,37,'广','','无可靠异文'),(195,9,'年','娘','图注试校，第191行回忆、第197行称呼'),(247,29,'取','','第231行娶字旁证婚礼语义，取保留原字')]
    edits=[['编号','088稿行','字位','存字','建议读字','依据及限制','原行SHA256','仅此字试校行SHA256']]
    for i,j,raw,trial,note in cues:
        line=a[i];assert line[j-1]==raw
        edits.append([K,i,j,raw,trial,note,sha(line),sha(line[:j-1]+trial+line[j:])if trial else ''])
    images=rows('zhaogui-124');oldimg=rows('notices-088');versions=rows('huijipages-124')
    assert len(images)==len(oldimg)==27 and [r['修订号']for r in versions]==['32413','12342']
    oldpages={}
    loc={1:[325,331,338,358,432,438,439,440,441,446],2:[479,480,486,489,499,502,510,513,525,530,536,558,559,564,569,570,605]}
    tags={}
    if original:
        for j,r in enumerate(versions,1):
            oldpages[j]=['']+get(original,WIKI,'data/wikitext/'+r['题名']+'.txt').decode().splitlines()
        assert get(original,WIKI,'data/wikitext/众侠闹临高续.txt').decode().splitlines()[415]==b
        for i,j in [(130,233),(132,235),(138,237),(176,239),(183,243),(258,307)]:assert oldpages[2][i]==a[j]
    if snap:
        from lxml import html
        for j,r in enumerate(versions,1):
            raw=(snap/('2804.tmp'if j==1 else '2804-02.tmp')).read_bytes()
            assert sha(raw)==r['页面SHA256']
            doc=html.fromstring(raw.decode())
            tags[j]=doc.xpath('//*[@id="mw-content-text"]//*[contains(@class,"thumbcaption")]')
            assert [e.sourceline for e in tags[j]]==loc[j]
            if j==1:pg={e.sourceline:e.text_content().strip()for e in doc.xpath('//*[@id="mw-content-text"]//p')}
    for i,line,web in [(83,141,374),(87,147,377),(89,149,378),(93,153,380),(103,163,385)]:
        t=a[i]
        if i==93:t=t[:-1]+'"'
        if i==103:t=t[:37]+'‘'+t[38:]
        if original:assert oldpages[1][line]==t
        if snap:assert pg[web]==t
    judgement=['招考消息','人物照片另叙职务','巡逻人物','动作图说','模板占位。升职与住院见141、143','刑场押解','核身','行刑准备','围观及评语','巡逻职务。图注外复述已另存','案件及人物','警员分组','珍珠','店员及新服','母子往事，参191','邻里劝阻','告示','罚单','迎亲','等候迎娶','空题。235提议至237开始','空题。239转合影','空题。同前','合影人物','礼仪第二步，须保留文字','互拜及礼成，须保留文字','结尾城景']
    out=[['编号','季','图序','旧页起行','旧页止行','回放HTML行','087稿行','088稿行','088稿行SHA256','第124批原图回读','叙事作用或相邻证据']]
    for r,w,why in zip(images,oldimg,judgement,strict=True):
        season=int(r['季']);seq=int(r['图序']);start=int(w['旧页起行']);end=int(w['旧页止行'])
        assert int(r['旧页行'])==start and w['来源题名']==versions[season-1]['题名']
        j=int(r['选本行']or 0)
        if j:
            assert a[j].startswith('〔图注 ') and a[j].endswith('〕')
            caption=a[j][4:-1].strip()
        elif season==1:
            assert seq==5 and r['图片SHA256']and '200'in r['回读']
            caption='内容'
        else:
            assert seq in (11,12,13)and '404'in r['回读']
            caption=''
        if original:
            chunk='\n'.join(oldpages[season][start:end+1])+'\n'
            assert sha(chunk)==w['原行段SHA256']
            txt=chunk.partition(']]')[0].partition('thumb|')[2]
            assert re.sub(r'<[^>]+>|\x27','',txt).strip()==caption
        if snap:assert tags[season][seq-1].text_content().strip()==caption
        out.append([K,season,seq,start,end,loc[season][seq-1],w['087存稿行'],j or '',sha(a[j])if j else '',r['回读'],why])
    assert [int(r['选本行'])for r in images if r['选本行']]==[i for i,t in enumerate(a)if t.startswith('〔图注 ')]
    return [('zhaogui-words',edits),('zhaogui-figures',out)]
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ('private','public','--original','--snap'):ap.add_argument(k,type=Path)
    args=ap.parse_args()
    for name,rows in verify(args.private,args.public,args.original,args.snap):
        with (HERE/(name+'-229.csv')).open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in rows]
    print('2804 两季、8字位、27图位核合，B。回放复验',bool(args.snap),'旧库复验',bool(args.original))
