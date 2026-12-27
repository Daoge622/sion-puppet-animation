# 风的间隙 · 《eden*》诗音同人作品与素材集

在 [52 组动态立绘](catalog/README.md) 里看发梢随风摆动，也可以翻看 [静态画册](Eden/README.md) 或听听诗音说“早上好”。

| 想找什么 | 从这里开始 |
|---|---|
| 动态立绘 | [52 组透明动画与网格预览](https://github.com/Daoge622/sion-puppet-animation/releases/tag/films-v1) · [拆层与工程](https://github.com/Daoge622/sion-puppet-animation/releases/tag/workshop-v1) |
| 2,393 张静态图 | [按包看图与下载](Eden/README.md#静态图像) · [表情差分示例](Eden/Events-03/README.md) · [场景](Eden/Scenery/README.md) |
| 52 张透明立绘 | [查看缩略图](Eden/Portraits/README.md) · [下载 PNG 合集](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Portraits.zip) |
| 5,053 条日语原声 | [按角色选包](Eden/README.md#日语原声) · [诗音分章目录](Eden/Voice/Voice-sio.md) · [下载诗音语音](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Voice-sio.zip) |

**[离线浏览器](https://github.com/Daoge622/sion-puppet-animation/releases/download/eden-gallery-v1/Eden-Album.zip)** 和 [素材包](https://github.com/Daoge622/sion-puppet-animation/releases/tag/eden-gallery-v1) 解压到同一目录，打开 `Eden/index.html`。试试搜索 `诗音 C005`，播放 `sio-C005-0003.ogg`。只下载源码 ZIP 不包含这些录音。

**非商业同人交流学习，借用请署名，严禁商用。** 美术版权归 minori。新增素材已筛除成人剧情，含主线剧透。详见[收录与使用说明](Eden/README.md#收录范围)。

## 诗音二维木偶动画

52 组透明循环动画与可编辑工程，包括原画、拆层、逐镜绑定、曲线、渲染器和制作记录。每镜 **10.10 秒 · 60 fps · 606 帧**，固定机位，无附加背景和声音。以长发、眼睑与裙褶为主，动作从发根、关节、手背和袖口等支撑位置出发。

| [20 长风](Studio/20) | [44 回环](Studio/44) | [52 笑意](Studio/52) |
|:---:|:---:|:---:|
| ![长风](Review/20_ev221b02_mugai_a2/cover.webp) | ![回环](Review/44_shion_15_bow/cover.webp) | ![笑意](Review/52_shion_26_sit/cover.webp) |
| [透明预览](https://github.com/Daoge622/sion-puppet-animation/releases/download/films-v1/20_ev221b02_mugai_a2_watch.webm) | [透明预览](https://github.com/Daoge622/sion-puppet-animation/releases/download/films-v1/44_shion_15_bow_watch.webm) | [透明预览](https://github.com/Daoge622/sion-puppet-animation/releases/download/films-v1/52_shion_26_sit_watch.webm) |

**[52 镜逐项索引](catalog/README.md)**　·　[下载与校验](下载与校验.md)　·　[制作流程](制作流程.md)　·　[操作手册](使用说明.md)　·　[验收与局限](验收记录.md)

### 从哪里开始

- **看片**　[全部透明预览和网格片](https://github.com/Daoge622/sion-puppet-animation/releases/tag/films-v1)。每镜一对 WebM。选集与同帧对照页还需要完整离线包中的视频和检查图，单独下载仓库 ZIP 只有页面及部分素材。
- **调整已有动画**　[下载 52 镜 Studio](https://github.com/Daoge622/sion-puppet-animation/releases/download/workshop-v1/Sion_Studio_52.zip)，也可直接使用仓库中的 [Studio](Studio)。保留编号目录的相对位置，42 的局部校色会读取 43。
- **换一组画**　[查看 52 套分层](Layers) · [下载原始分层包合集](https://github.com/Daoge622/sion-puppet-animation/releases/download/workshop-v1/Layer_Packages_52.zip) · [换图模板](https://github.com/Daoge622/sion-puppet-animation/releases/download/workshop-v1/Sion_Next.zip) · [完整诗音工作流](https://github.com/Daoge622/sion-puppet-animation/releases/download/workshop-v1/sion-puppet.zip)。
- **剪辑合成**　[HD 母版](https://github.com/Daoge622/sion-puppet-animation/releases/tag/masters-hd-v1) 和 [4K 母版](https://github.com/Daoge622/sion-puppet-animation/releases/tag/masters-4k-v1) 分卷发布。每镜的 `.mov.json` 在其全部分卷通过校验后出现。按直通 Alpha 解释还原后的 QuickTime Animation MOV。大尺寸从原有笔触重采样，51 是竖幅特例。
- **追踪迭代**　[原型](prototypes) · [拆层与补画工具](preproduction) · [制作和检查脚本](Work) · [镜头数据](Review) · [历史包和参考片](https://github.com/Daoge622/sion-puppet-animation/releases/tag/workshop-v1)。原始 `SHA256.txt` 记录了三个交付 ZIP 的文件指纹。

### 按编号下载

从仓库根目录运行以下命令。例如取回第 03 镜的 HD 透明母版，或直接下载 52 镜的离线选集。

```powershell
python -m pip install zstandard
python tools/fetch.py hd 03
python tools/fetch.py preview52
```

输出在 `downloads` 目录，程序会验证分卷和原件 SHA-256。解压离线选集后，打开里面的 `index.html`。更多命令见[下载与校验](下载与校验.md)。

### 打开编辑器

本项目在 Windows、Python 3.13、Tk、OpenGL 3.3 和 FFmpeg 环境制作。将 ffmpeg 与 ffprobe 加入 PATH，确保支持 qtrle 和 libvpx-vp9。以下命令从仓库根目录执行。

```powershell
cd Studio
python -m pip install -r requirements.txt
python editor.py 20
```

在仓库根目录运行 `python tools/check_frames.py` 可复核 52 组的 520 个抽样帧，详见[还原验证](制作流程.md)。

编辑器会把试调保存到单独的 Takes 目录。重新渲染前先看[详细命令和覆盖选项](使用说明.md)。现成工程的编辑和导出可在本地完成，无需申请拆层服务密钥。

### 素材与使用范围

本项目为同人二次创作与素材整理，允许非商业公开分享、交流和学习。**借用请署名，严禁商用。**

建议署名为「原作《eden*》及美术版权归 minori，同人制作与整理 Daoge622」，并附[项目链接](https://github.com/Daoge622/sion-puppet-animation)。

原声等权利归各自权利人。以上说明适用于发布者有权许可的部分，不代表原权利方作出额外授权。如有侵权，请通过 [Issues](https://github.com/Daoge622/sion-puppet-animation/issues) 联系，核实后删除。
