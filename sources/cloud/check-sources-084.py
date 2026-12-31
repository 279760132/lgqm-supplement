"""按参数提供的原书库、北朝备份本地路径，读取固定提交，核验两卷行段。"""
import csv
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from functools import lru_cache
from urllib.parse import unquote

repos = {
    'lgqm': (sys.argv[1], 'a4f7b3385a6ddd115abd1633f8e205a67c60076f'),
    'beichao': (sys.argv[2], 'd8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa')
}

def rows(name):
    with Path(__file__).with_name(name + '-084.csv').open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

@lru_cache(None)
def lines(repo, ref, path):
    folder, fixed = repos[repo]
    if fixed != ref or not path.startswith(('data/wikitext/', 'content/beichao/')):
        raise ValueError(path)
    return subprocess.check_output(['git','-C',folder,'show',fixed+':'+path]).decode().splitlines()

def check(row, link, key, field):
    url, pos = row[link].split('#L')
    repo, action, ref, path = url.split('https://github.com/lzjluzijie/')[1].split('/',3)
    if action!='blob' or pos!=row[key] or int(pos)<1:
        raise ValueError(row[link])
    s = lines(repo,ref,unquote(path))[int(pos)-1]
    if sha256(s.encode()).hexdigest()!=row[field]:
        raise ValueError(row[link])

for r in rows('hai-case'):
    check(r,'来源','Wiki行','Wiki行SHA256')
for r in rows('li-origins'):
    check(r,'Wiki链接','Wiki行','Wiki行SHA256')
    if r['北朝行']:
        check(r,'北朝链接','北朝行','北朝行SHA256')
for r in rows('li-evidence'):
    check(r,'来源','北朝行','行SHA256')
for r in rows('scope')+rows('points'):
    check(r,'旧页链接','Wiki行','Wiki行SHA256')
print('四稿旧页和北朝逐行证据通过')
