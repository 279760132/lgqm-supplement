# S0883《抓鸟》与 S0783 第二期第 7 则

[第 110 批制作表](https://github.com/279760132/lgqm-supplement/blob/9df216b94733202a8593920ff8c958b63aa9bfde/production/list.csv)中，S0785 五则有项目音频，S0883 与 S0783 均未见项目音频。此次补核另一组相近情节，确认两篇改写采用相同笑话结构，各自文本、人物和结尾不同。

| 见证 | 情节差异及定位 |
| --- | --- |
| [1997 年 6 月流传的英文笑话](https://github.com/Famicoman/cypherpunks-mailing-list-archives/blob/8b5351749866ae8ffe947b93ad7f42c9ccce3490/cypherpunks.venona.com/date/1997/06/msg00631.html#L45-L59) | 三方进林找兔。第 54 至 56 行第二组烧林，第 58 至 59 行第三组带回自认是兔的熊。可证这一结构早于两篇同人，不据此推定哪一稿直接译自此处。 |
| [S0883，北朝 74770 第 796 至 798 行](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/74770.md#L796-L798) | nangi，2012 年 10 月 16 日，发文 1650547。崇祯、洪台吉和文德斯打猎，先后派人寻鸟。第二组报告烧林，最后见河獭自称小鸟。 |
| [S0783，北朝 743722 第 110 至 116 行](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/743722.md#L110-L116) | 火星后继者。文德嗣出题，三机构找兔，最后是浣熊。北朝连编号 17 与[分期表](early-items-058.csv)第二期第 7 则对应，058 稿第 125 至 131 行只差题号和一个开引号。 |
| [另一中文见证，第 147 行](https://github.com/LambdaYH/MigangBot/blob/ecb64c83c586fd5beee27af1db8d69b028d5e551/migang/plugins/joke/jokes.json#L147) | 此处为美国执法机构、兔子和浣熊版。与 S0783 的烧林段有长串同文。只取数据行作比对，未运行外部程序，不判定版本先后。 |

仅保留 U+4E00 至 U+9FA5 字符，求最长连续同文。S0883 与 S0783 为 4 字，与另一中文见证为 3 字。S0783 与另一中文见证则为 64 字，分别从归一后的第 115、127 位开始。不能将 S0783 第二期第 7 则作为 S0883 的另一存本或成品。

S0883 第 1 行第 139 位为“步”。其余三种见证只叙述烧林及后果，没有这一句台词。原稿若读作否定句会改变说话人的断言，缺少同句实证，仍存原字、列 B。

[复核程序](check-hunt-114.py)运行方式为 `python3 -B check-hunt-114.py 授权稿库 补遗库 北朝库 --en 英文存档.html --cn 中文条目.json`。两个外部文件可分别省略。也可分别传英文第 45 至 59 行按 LF 连接的片段、中文第 147 行按 JSON 字符串解析后的文本，两者均不追加换行。外证只留链接、位置和指纹。
