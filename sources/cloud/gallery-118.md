# 待核旧稿用图与原书库图库

[原书库1fab7247](https://github.com/lzjluzijie/lgqm/blob/1fab7247114ad0ef1c289fe74b3cd3632863c5aa/pages/%5Baid%5D/%5Bzid%5D.js#L127-L130)开始把相对图址指向 lgqm-tuku。[d0792c9版本](https://github.com/lzjluzijie/lgqm/blob/d0792c9149e555cbb346868e5d5db5d8b63b2bad/src/pages/%5Bvolume%5D/%5Bchapter%5D.astro#L42-L45)也沿用这一处理。这条规则针对书库 Markdown 的相对图址，不能直接拿来拼旧 Wiki 的图片地址。

[图库树清单](https://api.github.com/repos/lzjluzijie/lgqm-tuku/git/trees/66ee646de74267d94f4104b487196950a8d1261f?recursive=1)的9025目录与[北朝存档 img](https://github.com/lzjluzijie/beichao/tree/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/img)同为 Git 树 `c962f1a71f6a7a48eb8a9937b8910d00b8bddfd3`。4,787个文件的路径和对象编号逐一相同。故已核过北朝图片目录的条目无需再下载这一份。余七个卷号目录另有503个文件。

[七项八页图位](gallery-118.csv)共61次文件引用，其中六次为同一页题图与文内复用，共55个文件名。逐一与图库全部5,290个文件的末级名称归一比对，未命中同名图。只核文件名，不能据此否定改名、裁图或其他备份的可能。

- 2159 旧页有22次引用，含502至508行、632及641行的六个编号文件。第22节超出旧页范围。
- 2178 第953行是护甲图，见[原型图版核对](panels-112.md)。2654 第58、96行是流程图和洗涤含量表，不能据此推定图内数值。
- 2804 两页题图及文中共28次引用，仍按[088批](pending-088.md)计正文27个图位。第二季135、171、173行空题未补。2218、2435、2625各两处均为同页复用。

[离线复验](check-gallery-118.py)使用 `python3 -B check-gallery-118.py 原书库 北朝库 图库树清单JSON`。图库清单须为上列完整递归树。部分图名含正文，公开表以文件名去首尾空白后的 UTF-8 字节计算 SHA-256，保留同页首次引用的行号。CSV原行校验值按UTF-8、不含行尾换行计算。未据此增稿、补字或改变制作状态。
