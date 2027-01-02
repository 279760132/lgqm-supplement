"""第411批。补遗库根 私存根 [第I节单行HTML文件]。离线只读，不下载或输出原句。"""
from pathlib import Path
import sys,hashlib,json,csv,re,io,subprocess,html
if not __debug__:raise SystemExit('请启用断言')
BASE='1ca314483491ac47eb913fb5327160e6373c551d'
K='S0897'
RU='https://ilibrary.ru/text/95/p.1/index.html'
S='红的领巾'
def h(x):return hashlib.sha256(x if isinstance(x,bytes)else x.encode('utf-8')).hexdigest()
def table(t):return list(csv.DictReader(io.StringIO(t.decode('utf-8-sig'))))
def git(p,d):return subprocess.check_output(['git','-C',str(p),'show',BASE+':'+d+'.csv'])
def build(p,v,excerpt=None):
    def idx(f):return {r['编号']:r for r in table(git(p,f))}
    def cloud(f):return [r for r in table(git(p,'sources/cloud/'+f))if r['编号']==K]
    jobs=idx('production/list');cat=idx('sources/cloud/catalog')
    j=jobs[K];c=cat[K]
    assert c['分类']=='B'and c['署名']==S and j['可开始制作']=='待核'
    assert all(j[f]=='未见'for f in ('已生成音频','已制成视频','已上传B站'))
    names=re.compile('黄岩[蜜密][桔橘]|安东诺夫卡苹果|5277547577|'+j['版本指纹'])
    assert [k for k,r in jobs.items()if names.search(r['作品']+r['版本指纹'])]==[K]
    rec=v/'records/audio';ff=[f for f in rec.glob('*')if f.suffix in ['.csv','.json']]
    assert len(ff)==7 and jobs['2015']['已生成音频']=='是'
    for f in ff:
        t=f.read_text(encoding='utf-8-sig')
        if f.suffix=='.json':t=json.dumps(json.loads(t),ensure_ascii=False)
        assert not names.search(t)
    d=v/'cloud/151'/K
    b=(d/'02 整理正文.txt').read_bytes()
    assert h(b)==c['存本SHA256']=='12fc7160cb47dd1861eaf623bbb5506e0741ad238f8eefc67f63471599b8047e'
    assert h(b)[:12]==j['版本指纹']
    for folder,file,n in [('分章','chapters-151',4),('附录','annex-151',5)]:
        blocks=[f.read_bytes()for f in sorted((d/folder).glob('*.txt'))]
        assert len(blocks)==n and list(map(h,blocks))==[z['SHA256']for z in cloud(file)]
        if n==4:assert b''.join(blocks)==b
    orig=(d/'原件/16683.csv').read_bytes()
    assert h(orig)=='5d4e927fad27e71ca02e18aa3ffc1be729412c803432c6bda873e5a3b06e905f'
    lines={int(z['页源行']):z['原文净段']for z in table(orig)}
    assert all(z in lines[444]for z in ['改编','蒲宁','安东诺夫卡苹果'])and '黄岩蜜桔'in lines[439]and S in lines[440]
    assert lines[445].startswith('完结')and '高中'in lines[457]and '改'in lines[463]
    held=[int(z['修订16683行'])for z in cloud('orange-reserved-151')]
    assert held==[527,528,558,559,563,564] and not set(held)&set(lines)
    z=lines[477]
    assert z==b.decode().splitlines()[12]and z[195:199]=='近乎**'and b.count(b'**')==1
    raw=(excerpt or v/'cloud/411/bunin-124.html').read_bytes()
    assert h(raw)=='7c79464cc7e6f41d1572852882342538bbf9970590a882792d42bbc2b01f2387'
    r=html.unescape(re.sub('<[^>]*>','',raw.decode())).strip()
    assert h(r)=='2d6423d950e1999f267b1a8ae2fce789f6ea4f5ad0aee44adf2164994bf371b9'and len(r)==656
    data=[['编号','修订16683行','151整理行','首位','长度','对应事项','原作节','源HTML行','原作净段首位','原作长度','判断','改编行SHA256','原作净段SHA256','原作来源']]
    for i,x,key,k,y,ex in [
        (116,'鸡蛋','购物用物',282,'яйцо','实物相应，钱币另改'),
        (161,'肺痨病','病况',333,'чахоточный','人物特征相应'),
        (165,'老管家','身份',344,'мещанин','原作市民称谓已改写，不能逐字倒填'),
        (157,'靴子','衣着',378,'сапогах','同一卖果人'),
        (178,'兄弟','亲属',404,'братом','搭手卖果的兄弟'),
        (191,'口齿不清','言语特征',412,'картавым','具体发音特征的概述'),
        (203,'手脚倒挺麻利','动作特征',422,'шустрым','性状对应，次序移至双星后'),
        (198,'**','双星',430,'полуидиотом','原词指人，与前后兄弟为同一角色。白痴仅备校'),
        (219,'行善','收留缘由',465,'из милости','援助的缘由相应'),
        (182,'做买卖','动作',481,'торгует','改编分句前移'),
        (275,'二胡','乐器',540,'тульской гармонике','类型与产地均改写，非沿用原物'),
        (280,'傍晚','段尾时点',565,'вечера','动作与场景收尾相应')]:
        assert z.startswith(x,i-1)and r.startswith(y,k-1)
        data.append([K,477,13,i,len(x),key,'I',124,k,len(y),ex,h(z),h(r),RU])
    refs=table((rec/'底稿对照.csv').read_bytes())
    book={a[1]:v/'library'/n for n,a in json.loads((v/'inventory/library.json').read_text()).items()if a[2]=='plain'}
    proof=[['编号','范围','行','位置','词例','性质','底本SHA256','原行SHA256','地址']]
    for no,ln,pos,word in [('11',59,47,'白痴'),('14',47,22,'白痴'),('14',7,148,'傻子')]:
        ref,=[q for q in refs if q['卷号']=='2015' and q['分类']=='正文'and q['原序']==no]
        assert ref['作者']==S
        f=book[ref['SHA256']];body=f.read_bytes();a=body.decode().splitlines()[ln-1]
        assert h(body)==ref['SHA256']and a.startswith(word,pos-1)
        proof.append(['2015','正文原序'+no,ln,pos,word,'同署异作，核词汇，不作本篇原字',h(body),h(a),ref['阅读地址']])
    for k,ln,pos,word,ex in [('2804',233,352,'痴呆','同署异作，语境为一时看呆，不能定译'),('2860',183,250,'近乎白痴','异署异作，仅证汉语搭配')]:
        assert (S in cat[k]['署名'])==(k=='2804')
        f=(v/'cloud/088/2804/02 整理正文.txt')if k=='2804'else book[cat[k]['存本SHA256']]
        body=f.read_bytes();a=body.decode().splitlines()[ln-1]
        assert h(body)==cat[k]['存本SHA256']and a.startswith(word,pos-1)
        proof.append([k,'存稿',ln,pos,word,ex,h(body),h(a),cat[k]['来源']])
    trial=b.replace(b'**','白痴'.encode(),1)
    assert trial.decode().splitlines()[12]==z[:197]+'白痴'+z[199:]
    restored=trial.decode().splitlines(keepends=True)
    restored[12]=restored[12][:197]+'**'+restored[12][199:]
    assert ''.join(restored).encode()==b
    edit=[['编号','整理行','原位','原符','备校','性质','原本SHA256','内存试校SHA256','回退SHA256'],[K,13,'198–199','**','白痴','原典语义与同署词例支持，非找回汉字，保留B',h(b),h(trial),h(''.join(restored))]]
    return {'bunin-411':data,'bunin-usage-411':proof,'bunin-trial-411':edit}
if __name__=='__main__':
    for k,rows in build(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(k+'.csv').open(encoding='utf-8-sig')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in rows]
        print(k,len(rows)-1)
