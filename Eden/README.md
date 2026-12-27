# 风的间隙 · 《eden*》图像与声音

**2,393 张剧情、事件和场景图　·　52 张透明立绘　·　5,053 条日语语音**

[下载离线浏览器和完整清单](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Album.zip)　/　[文件校验表](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/SHA256.txt)　/　[52 组动态立绘](https://github.com/Daoge622/sion-puppet-animation/blob/main/catalog/README.md)

### 第一次使用

1. 先下载上面的浏览器包，再选下面想看的素材包。想先听诗音，可以只加诗音语音包。
2. 把选中的 ZIP **全部解压到同一个目录**，合并同名 Eden 文件夹。重复的 NOTICE.txt 内容相同，保留任意一份即可。每个 ZIP 都能独立解压。
3. 用新版 Edge 或 Chrome 打开 `Eden/index.html`。在搜索框输入 `诗音 C005`，点试听。要找表情差分，点“事件”，输入 `ev093`，点击缩略图查看原尺寸。
4. 要剪辑，请从文件夹直接使用原始 PNG 或 OGG。查单个文件的 SHA-256、尺寸或时长，请打开 `Inventory.csv`。素材名称沿用原文件名，剧情有剧透。

### 下载全部素材

总计约 2.14 GB，解压后另需约 2.14 GB。可以在一个空目录下用 GitHub CLI 一次下载。只需要部分素材，请直接使用下方链接。

```powershell
gh release download eden-gallery-v1 -R Daoge622/sion-puppet-animation
Get-Content -LiteralPath .\SHA256.txt | ForEach-Object {
    $expected, $file = $_ -split '  ', 2
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256 -ErrorAction Stop).Hash -ne $expected) {
        throw "Checksum mismatch: $file"
    }
}
```

### 静态图像

剧情图按原章节分包，事件图按文件名排序分包。同一构图的表情差分各计一张。透明立绘是原动态工程对应的静态源图，包含手部等局部素材。其余图片多为已合成背景的完整画面。

| 下载 | 张数 | 大小 | 看图选包（有剧透） |
|---|---:|---:|---|
| [透明立绘](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Portraits.zip) | 52 | 40.9 MB | [预览 52 张](Portraits/README.md) |
| [剧情 · A](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Scenes-A.zip) | 9 | 6.7 MB | [预览 9 张](Scenes-A/README.md) |
| [剧情 · B-01](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Scenes-B-01.zip) | 273 | 184.9 MB | [预览 273 张](Scenes-B-01/README.md) |
| [剧情 · B-02](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Scenes-B-02.zip) | 193 | 133.7 MB | [预览 193 张](Scenes-B-02/README.md) |
| [剧情 · C-01](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Scenes-C-01.zip) | 221 | 184.6 MB | [预览 221 张](Scenes-C-01/README.md) |
| [剧情 · C-02](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Scenes-C-02.zip) | 206 | 184.6 MB | [预览 206 张](Scenes-C-02/README.md) |
| [剧情 · C-03](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Scenes-C-03.zip) | 220 | 184.9 MB | [预览 220 张](Scenes-C-03/README.md) |
| [剧情 · C-04](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Scenes-C-04.zip) | 119 | 96.2 MB | [预览 119 张](Scenes-C-04/README.md) |
| [事件 CG · 01](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Events-01.zip) | 212 | 184.8 MB | [预览 212 张](Events-01/README.md) |
| [事件 CG · 02](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Events-02.zip) | 234 | 184.4 MB | [预览 234 张](Events-02/README.md) |
| [事件 CG · 03](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Events-03.zip) | 235 | 184.7 MB | [预览 235 张](Events-03/README.md) |
| [事件 CG · 04](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Events-04.zip) | 226 | 184.7 MB | [预览 226 张](Events-04/README.md) |
| [事件 CG · 05](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Events-05.zip) | 124 | 99.6 MB | [预览 124 张](Events-05/README.md) |
| [场景与过场](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Scenery.zip) | 121 | 100.8 MB | [预览 121 张](Scenery/README.md) |

### 日语原声

按角色和章节分目录。保留游戏录音，未做变声或重编码，不含配乐、语音模型或视频解说。

| 下载 | 条数 | 时长 | 大小 | 查找录音 |
|---|---:|---:|---:|---|
| [亮 · ryo](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Voice-ryo.zip) | 1,902 | 90 分 59 秒 | 55.0 MB | [亮分章目录](Voice/Voice-ryo.md) |
| [诗音 · sio](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Voice-sio.zip) | 1,348 | 80 分 30 秒 | 45.4 MB | [诗音分章目录](Voice/Voice-sio.md) |
| [真夜 · may](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Voice-may.zip) | 527 | 34 分 30 秒 | 20.2 MB | [真夜分章目录](Voice/Voice-may.md) |
| [艾丽卡 · eri](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Voice-eri.zip) | 497 | 40 分 23 秒 | 23.0 MB | [艾丽卡分章目录](Voice/Voice-eri.md) |
| [拉维 · rav](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Voice-rav.zip) | 367 | 29 分 58 秒 | 16.8 MB | [拉维分章目录](Voice/Voice-rav.md) |
| [稻叶 · ina](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Voice-ina.zip) | 284 | 23 分 02 秒 | 13.0 MB | [稻叶分章目录](Voice/Voice-ina.md) |
| [夏目 · nat](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Voice-nat.zip) | 91 | 9 分 00 秒 | 5.0 MB | [夏目分章目录](Voice/Voice-nat.md) |
| [其他角色 · etc](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Voice-etc.zip) | 37 | 3 分 08 秒 | 1.6 MB | [其他分章目录](Voice/Voice-etc.md) |

### 收录范围

本次整理以 A 至 D 主线脚本和原文件名交叉核对，排除 H、附加成人剧情、洗浴画面及部分相关台词和特写。另收录逐项试听的 31 条 D002 录音，以及检查过缩略图的未引用事件差分和场景。主线仍有战斗、受伤和悲伤情节。未收录游戏程序、剧情脚本、背景音乐与音效。

### 署名与使用范围

《eden*》风的间隙 · Daoge622 同人整理与二次创作
本项目允许非商业公开分享、交流与学习。借用请注明原作《eden*》、美术版权方 minori、同人制作及整理 Daoge622，并保留出处。
严禁商用。原作美术版权归 minori，原声等权利归各自权利人。本项目的使用说明仅适用于发布者有权许可的部分，不代表原权利方作出了额外授权。
如有侵权，请通过下方仓库的 Issues 联系，核实后删除。
https://github.com/Daoge622/sion-puppet-animation
