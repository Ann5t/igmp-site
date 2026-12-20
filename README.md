<p align="center">
  <img src="artwork/igmp.svg" width="208" alt="">
</p>

<h1 align="center">IGMP 试听站</h1>

<p align="center">
  <strong>48 秒的雨声，几句钢琴。</strong><br>
  七段原创示例，非游戏原声。
</p>

<p align="center">
  <a href="https://ann5t.github.io/igmp-site/?scene=rain"><strong>试听《山间细雨》</strong></a>　·　<a href="https://ann5t.github.io/igmp-site/en.html?scene=rain">English</a>
</p>

[![试听站的山间细雨。湖对岸的小屋亮着灯，底部显示播放键和原创示例说明。](artwork/preview.jpg)](https://ann5t.github.io/igmp-site/?scene=rain)

无需安装或登录。点图进入网站，再按播放键。片段会循环播放，点「声景」可换曲。想分享某一段，复制下方对应的曲目链接。

## 选一段来听

- **白天**　[清晨初光](https://ann5t.github.io/igmp-site/?scene=dawn)的林间鸟鸣，或[午后晴空](https://ann5t.github.io/igmp-site/?scene=noon)的流水和琴音。
- **等天黑**　[落日湖畔](https://ann5t.github.io/igmp-site/?scene=lake)的水波与远鸟，或[松林月夜](https://ann5t.github.io/igmp-site/?scene=night)的虫鸣和低音。
- **听雨**　[山间细雨](https://ann5t.github.io/igmp-site/?scene=rain)落在近处，[雷雨将至](https://ann5t.github.io/igmp-site/?scene=storm)的雷声在远处。
- **换个节奏**　[霓虹舞台](https://ann5t.github.io/igmp-site/?scene=remix)让旋律、和声与鼓点一起加入。

## 试听与播放器

**想听游戏里的音乐？** 网页不代你接受音源条款，也不会请求游戏录音。打开[原声指南](https://ann5t.github.io/igmp-site/#soundtracks)，可以了解 Minecraft 官方音频如何按需获取，以及强音争霸如何导入你有权使用的分轨。

**想一直听下去？** [下载 Windows、Android 或 Linux 预览版](https://ann5t.github.io/igmp-site/#download)。播放器在本机模拟玩家从矿洞回到营地，或跟随一场八人对局从选秀走到结算。音乐和环境音会随之变化，安装包不含游戏录音。

## 维护网站

这里是 [IGMP 官网](https://ann5t.github.io/igmp-site/)的静态源码。中文和英文页面由同一份 [Python 脚本](tools/build.py)生成，GitHub Pages 发布 `main` 分支下的 `docs/`。

在仓库根目录用 Python 3.10+ 运行下面的命令。第一行生成页面，第二行启动本地服务器。

```sh
python tools/build.py
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

打开 `http://127.0.0.1:8000/?scene=rain`，看到《山间细雨》并停在 0:00 即可。仅打开链接不会请求音频。按播放键或在「声景」列表里选曲都会开始播放。首次播放前拖动进度条也会加载音频，但会保持暂停。

要验证进度跳转，请用[贡献指南](CONTRIBUTING.md)里的测试服务器，它支持音频分段请求。

[视觉设计](DESIGN.md) · [播放器源码](https://github.com/Ann5t/IGMP) · [声景规则](https://github.com/Ann5t/IGMP-Soundscapes) · [隐私说明](https://ann5t.github.io/igmp-site/privacy.html) · [使用条款](https://ann5t.github.io/igmp-site/terms.html)

## English

[Play an original demo](https://ann5t.github.io/igmp-site/en.html?scene=rain) and choose **Scenes** to switch loops. The seven web previews contain no game recordings. [How to hear game audio](https://ann5t.github.io/igmp-site/en.html#soundtracks) · [Download IGMP](https://ann5t.github.io/igmp-site/en.html#download) · [Contribute](CONTRIBUTING.md) · [Privacy](https://ann5t.github.io/igmp-site/privacy-en.html) · [Terms](https://ann5t.github.io/igmp-site/terms-en.html)

## Rights and contact

Original site code and the IGMP Lake title font are provided under [GPL-3.0-only](LICENSE). The illustrations, screenshots, independent recordings and trademarks are separate from the code license.

For feedback or questions about permissions, use [IGMP Issues](https://github.com/Ann5t/IGMP/issues). Reports are public. Leave out personal information and full logs.

Not an official Minecraft product. Not approved by or associated with Mojang or Microsoft.

IGMP isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc.
