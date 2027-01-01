# 第185批　春晚小品的发文关系与同版核对

[六处发文](proposal-185.csv) · [四种选本的比对结果](bounds-185.csv) · [复验](check-proposal-185.py)

第184批末 `6a361c1` 有 [129 项仅公开书目](scope-184.csv)，计 378,142 个非空白字符。核查这批选本是否已有同版使用声明，另核 [S0920](ready/184.md#s0920) 的授权对象。未发现可以据此公开全文的新证据。不改开工、分件及署名。

## S0920 的发文次序

北朝214501的题名与两场小品的拟题不同。原始内容字段中可直接核到两条引用关系。

- [3829874](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/214501.md#L112-L166)署 motazra，提出拟名清单。look234 在 [3830999](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/214501.md#L176-L194) 引用该帖后另写两场，维持第188、192、194行的选本。
- motazra 在 [3831389](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/214501.md#L198-L206) 引用小品作答。十分钟后的 [3831452](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/214501.md#L210-L212) 另议征集剧本，无明引发文号。二者均未给出小品续章或跨站转载许可。

按同一发帖账号在北朝原始存档内关联到25个主题、232条记录。按主题和发文号去重后有220次发文，重复记录内容散列一致。核了16个由该账号发起的主题题名，使用声明只见于 [136640《王者之霸》](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/136640.md#L4-L10)。去除引文后查发言中的转载、版权、转发等用语，未发现可扩展到 S0920 的许可。结论以这份存档为限。

## 选本逐一对照

| 既有选本 | 使用条件及范围 | 与129项中任一选本的最长连续同文 | 仅与S0920比较 |
|---|---|---:|---:|
| [2078 东北亚公司的崛起](release-040.md) | 允许转载、改写及使用，希望署名，未完 | 7 | 3 |
| [2237 南琼旧事](review-023.md) | 要求注明出处，另有第三方作品使用问题 | 7 | 3 |
| [2618 王者之霸](release-034.md) | 标题附该作使用声明，未完 | 7 | 2 |
| [2390 弘光笔记](release-033.md) | 注明原帖可转载，按原版七题核对 | 5 | 3 |

按选本散列读取各自的整理正文，作 NFKC 和大小写归一，去掉标点、空白、下划线等非字母数字字符。逐对检查共516组。表中给出一处达到最大值的位置，起点从0计。程序还核对不存在更长一字的共同片段，各书之间不拼接。此项用于辨认是否已有相同底稿，不据短句相同认定同作，不以同署扩展许可。

在有第184批历史的公开库根目录运行 `python3 sources/cloud/check-proposal-185.py . --rendered`。可追加 `--private 私库根目录 --north 北朝镜像目录 --threads 北朝原帖.jsonl.gz` 复验选本、发文内容指纹、原行和引用关系。原行散列按指定起止行以换行符连接，不含末尾换行。程序不发起网络请求。
