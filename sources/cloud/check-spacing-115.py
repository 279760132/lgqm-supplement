"""离线核查 2479-03 第七件。只读北朝、旧页及可选原始发文和授权整理稿。"""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import unicodedata

if not __debug__:
    raise SystemExit('请勿关闭断言')
BC = 'd8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
WIKI = 'a4f7b3385a6ddd115abd1633f8e205a67c60076f'
MARK = '外＃￥残￥＃内＆＾%忍'
READ = '外残内忍'
ORIGINAL = '6092fad72af56d48a16967d723f0f1336e3bef9159559c869724325cfe272f12'
REVISED = '3da01801d80cb969c2b7b4445763e8b03c0fc66e9b154a96216bc6998a2057b2'
PART = 'a74d3d768b2046a2b8a3897be1af7a91560dec8037b8a5fa192b081c0781934e'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(root, rev, path):
    return [''] + subprocess.check_output(['git','-C',str(root),'show',rev+':'+path]).decode().splitlines()


def verify_words(notes):
    for p in [7149709,7149942,7150287]:
        assert '北美分舵' in notes[p], p
    for p, exact, clear in [(7150751,'北！#美￥分%舵','北美分舵'), (7164239,'大#韩$%民%#国','大韩民国'), (9210801,MARK,READ)]:
        assert exact in notes[p]
        fields = re.split('[！#￥%$＃＆＾]+',exact)
        assert len(fields)==4 and ''.join(fields)==clear and all(len(c)==1 for c in fields)
    assert '无论是别人的还是自己的' in notes[3494494]
    assert READ+'么' in notes[3494737] and READ+'么' in notes[3494789]
    assert '这叫残忍' in notes[3494789]
    assert '伪明无能，'+MARK+'，以致南洋番国' in notes[9210801]


def witnesses(north, orig, threads=None):
    table = Path(__file__).with_name('spacing-115.csv')
    with table.open(encoding='utf-8-sig',newline='') as f:
        records = {int(r['发文号']):r for r in csv.DictReader(f)}
    assert len(records)==9
    source = {r['主题号']:None for r in records.values()}
    for key in source:
        source[key] = git(north,BC,'content/beichao/'+key+'.md')
    notes = {}
    for p,r in records.items():
        a,b = int(r['发文人行']),int(r['核至行'])
        book = source[r['主题号']]
        assert book[a] == r['发文署名']+' 于 '+r['时间']+' 发表了：'
        assert r['发文署名']=={3494494:'称我上帝阿诺德',3494737:'倚山观河',3494789:'barbarrossa'}.get(p,'xuelindiao')
        assert not any(l.endswith(' 发表了：') for l in book[a+1:b+1])
        notes[p] = '\n'.join(book[a+1:b+1])
    verify_words(notes)
    assert MARK in git(orig,WIKI,'data/wikitext/星拳旗下的12个瞬间.txt')[767]
    if threads:
        notes = {}
        uids = set()
        with open(threads,'rb') as f:
            compressed = f.read(2)==b'\x1f\x8b'
        with (gzip.open if compressed else open)(threads,'rt',encoding='utf-8') as f:
            for line in f:
                if not any(key in line for key in source):
                    continue
                topic = json.loads(line)
                if str(topic['tid']) not in source:
                    continue
                for post in topic['posts']:
                    p = post['pid']
                    if p not in records:
                        continue
                    r = records[p]
                    assert p not in notes and str(topic['tid'])==r['主题号'] and post['post_time']==r['时间']
                    notes[p] = post['content']
                    assert sha(notes[p].encode())==r['原发文内容SHA256']
                    if r['发文署名']=='xuelindiao':
                        uids.add(post['uid'])
        assert len(uids)==1 and notes.keys()==records.keys()
        verify_words(notes)
        print('九条原始发文及同一转帖人核验通过。')


def revise(before):
    assert sha(before)==ORIGINAL
    text = before.decode()
    assert text.count(MARK)==1 and MARK in text.splitlines()[256]
    edited = text.replace(MARK,READ)
    assert edited.count(READ)==1 and edited.replace(READ,MARK)==text
    def norm(s):
        return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',s).casefold())
    assert norm(edited)==norm(text)
    assert len(''.join(edited.split()))==10085 and len(text)-len(edited)==7
    after = edited.encode()
    assert sha(after)==REVISED
    return after


def verify_parts(old,new=None):
    before = (old/'02 整理正文.txt').read_bytes()
    revised = revise(before)
    chunks = [(old/'分章'/('%03d.txt'%i)).read_bytes() for i in range(1,8)]
    assert b''.join(chunks)==before and MARK in chunks[-1].decode().splitlines()[16]
    chunks[-1] = chunks[-1].replace(MARK.encode(),READ.encode())
    assert b''.join(chunks)==revised and sha(chunks[-1])==PART
    assert len(''.join(chunks[-1].decode().split()))==1337
    if new:
        assert (new/'02 整理正文.txt').read_bytes()==revised
        assert [(new/'分章'/('%03d.txt'%i)).read_bytes() for i in range(1,8)]==chunks
    print('2479-03 七件可逆合校，非空白字符 10085，SHA-256',REVISED)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ['north','orig']:
        parser.add_argument(field,type=Path)
    for opt in ['--threads','--old','--new']:
        parser.add_argument(opt,type=Path)
    args = parser.parse_args()
    if args.new and not args.old:
        parser.error('--new 需同时提供 --old')
    witnesses(args.north,args.orig,args.threads)
    print('北朝四帖九楼与旧页767行核验通过。')
    if args.old:
        verify_parts(args.old,args.new)
