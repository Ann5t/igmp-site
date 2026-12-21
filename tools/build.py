"""Render self-contained, linkable English and Chinese pages. Python 3.10+, no packages."""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'docs'
REPO = 'https://github.com/Ann5t/igmp-site'
APP_REPO = 'https://github.com/Ann5t/IGMP'
PREVIEW = '0.1.24-preview.1'
RELEASE = f'{APP_REPO}/releases/tag/v{PREVIEW}'
DOWNLOAD = f'{APP_REPO}/releases/download/v{PREVIEW}'
PACKAGE = f"IGMP-{PREVIEW.split('-')[0]}"
MINECRAFT_ALBUM = 'https://c418.bandcamp.com/album/minecraft-volume-alpha'
SET10_ALBUM = 'https://music.apple.com/us/album/remix-rumble-original-soundtrack-from-teamfight-tactics/1834244806'
SITE = 'https://ann5t.github.io/igmp-site/'
GROUP = 'Immersive Game Music Player'
SCENES = [
    ('lake','Golden Hour','落日湖畔','钢琴、水波与远处的鸟鸣','Piano, ripples and distant birds'),
    ('night','Nightfall','松林月夜','虫鸣与低声部钢琴','Crickets and low piano notes'),
    ('rain','Soft Rain','山间细雨','近处的雨滴与断续琴声','Raindrops and a sparse melody'),
    ('storm','Far Thunder','雷雨将至','雨幕、远雷与低音','Steady rain and distant thunder'),
    ('dawn','First Light','清晨初光','林间鸟鸣与轻柔和弦','Birdsong and soft chords'),
    ('noon','High Noon','午后晴空','流水、鸟鸣与明亮琴音','Running water and bright piano'),
    ('remix','Neon Stage','霓虹舞台','旋律、和声与鼓点','Lead, chords and drums'),
]
PATHS = {
    'download':'M7 1h2v7h2V6h2v3h-2v2H9v2H7v-2H5V9H3V6h2v2h2zM1 11h2v3h10v-3h2v5H1z',
    'grid':'M1 1h6v6H1zM9 1h6v6H9zM1 9h6v6H1zM9 9h6v6H9z',
    'back':'M2 2h2v12H2zM12 2h2v12h-2v-2h-2v-2H8V9H6V7h2V6h2V4h2z',
    'next':'M12 2h2v12h-2zM2 2h2v2h2v2h2v1h2v2H8v1H6v2H4v2H2z',
    'play':'M3 1h2v1h2v2h3v2h3v1h2v2h-2v1h-3v2H7v2H5v1H3z',
    'pause':'M3 2h4v12H3zM9 2h4v12H9z',
    'sound':'M0 6h3V5h1V4h1V3h1V2h2v12H6v-1H5v-1H4v-1H3v-1H0zM10 5h2v6h-2zM14 3h2v10h-2z',
    'mute':'M0 6h3V5h1V4h1V3h1V2h2v12H6v-1H5v-1H4v-1H3v-1H0zM10 5h2v2h2V5h2v2h-2v2h2v2h-2V9h-2v2h-2V9h2V7h-2z',
    'expand':'M1 1h5v2H3v3H1zM10 1h5v5h-2V3h-3zM1 10h2v3h3v2H1zM13 10h2v5h-5v-2h3z',
    'shrink':'M4 1h2v5H1V4h3zM10 1h2v3h3v2h-5zM1 10h5v5H4v-3H1zM10 10h5v2h-3v3h-2z',
    'down':'M1 5h2v2h2v2h2v2h2V9h2V7h2V5h2v2h-2v2h-2v2H9v2H7v-2H5V9H3V7H1z',
    'up':'M1 11h2V9h2V7h2V5h2v2h2v2h2v2h2V9h-2V7h-2V5H9V3H7v2H5v2H3v2H1z',
    'close':'M2 2h2v2h2v2h4V4h2V2h2v2h-2v2h-2v4h2v2h2v2h-2v-2h-2v-2H6v2H4v2H2v-2h2v-2h2V6H4V4H2z',
    'lake':'M5 1h6v2H5zM3 3h10v3h2v3H1V6h2zM0 10h16v2H0zM4 13h8v2H4z',
    'night':'M5 1h4v2H7v5h2v2h5v2h-2v2H5v-2H3v-2H1V5h2V3h2z',
    'dawn':'M7 0h2v3H7zM2 3h2v2H2zM12 3h2v2h-2zM5 5h6v2h2v3H3V7h2zM0 11h16v2H0zM5 14h6v2H5z',
    'noon':'M7 0h2v3H7zM7 13h2v3H7zM0 7h3v2H0zM13 7h3v2h-3zM4 5h1V4h6v1h1v6h-1v1H5v-1H4zM2 2h2v2H2zM12 2h2v2h-2zM2 12h2v2H2zM12 12h2v2h-2z',
    'rain':'M5 1h6v2h2v2h2v4H1V5h2V3h2zM3 10h2v3H3zM7 12h2v4H7zM11 10h2v3h-2z',
    'storm':'M6 0h7L9 6h4L4 16l3-7H3z',
    'remix':'M1 5h2v7H1zM5 1h2v14H5zM9 4h2v9H9zM13 7h2v3h-2z',
}
def icon(name):
    return f'<svg class="icon i-{name}" width="20" height="20" viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="{PATHS[name]}"/></svg>'

def artwork(name):
    return f'<picture><source media="(max-aspect-ratio: 6/5)" srcset="media/{name}-tall.webp"><img src="media/{name}.webp" alt="" fetchpriority="high"></picture>'

def build(en):
    def t(zh,eng): return eng if en else zh
    lang=t('zh-CN','en')
    home=t('index.html','en.html')
    suffix=t('','-en')
    other_suffix=t('-en','')
    def filename(p):
        return home if not p else f'{p}{suffix}.html'
    def nav(p):
        other=t('en.html','index.html') if not p else f'{p}{other_suffix}.html'
        brand=f'<a class="brand" href="{home if p else "#listen"}" aria-label="IGMP"><img src="icon.svg" width="36" height="36" alt="">IGMP</a>'
        sections=f'<a href="{home if p else ""}#guide">{t("使用指南","Guide")}</a><a href="{home if p else ""}#about">{t("关于项目","About")}</a>'
        sections+=f'<a class="get-app" href="{home if p else ""}#download">{icon("download")}{t("下载","Download")}</a>'
        menu='' if p else f'<button type="button" class="scenes js" id="open-list" aria-haspopup="dialog" aria-controls="list">{icon("grid")}{t("声景","Scenes")}</button>'
        return f"""<header class="mast">
        <div class="identity">{brand}<span>{t('沉浸式游戏音乐播放器',GROUP)}</span></div>
        <nav aria-label="{t('主导航','Main')}">{menu}{sections}<a href="{other}" class="lang" lang="{t('en','zh-CN')}" hreflang="{t('en','zh-CN')}" aria-label="{t('English','切换中文')}">{t('EN','中文')}</a></nav></header>"""
    def footer():
        return f"""<footer class="wrap">
        <div class="links"><strong>IGMP</strong><a href="{filename('privacy')}">{t('隐私政策','Privacy Policy')}</a>
        <a href="{filename('terms')}">{t('使用条款','Terms of Use')}</a><a href="{REPO}">{t('网站源码','Website source')}</a>
        <a class="return" href="#top" aria-label="{t('回到顶部','Back to top')}">{icon('up')}</a></div>
        <p>{t('由','Created by')} <a href="https://github.com/Ann5t">Ann5t</a>{t(' 独立开发。','. ')}<a href="{APP_REPO}/issues">{t('在 GitHub 反馈问题','Give feedback on GitHub')}</a>{t('。内容公开，请勿附上个人信息或完整日志。','. Reports are public. Leave out personal information and full logs.')}</p>
        <p lang="en">Not an official Minecraft product. Not approved by or associated with Mojang or Microsoft.</p>
        <p lang="en">IGMP isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc.</p>
        </footer>"""
    def page(p,title,description,body):
        html=f"""<!doctype html>
<html lang="{lang}" id="top">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#161715">
<meta name="referrer" content="no-referrer">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<link rel="alternate" hreflang="zh-CN" href="{SITE}{p+'.html' if p else ''}">
<link rel="alternate" hreflang="en" href="{SITE}{p+'-en.html' if p else 'en.html'}">
<link rel="icon" href="icon.svg" type="image/svg+xml">
<link rel="preload" href="media/lake.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="style.css">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:image" content="{SITE}media/lake.webp">
{'' if p else '<script src="player.js" defer></script>'}
</head>
<body class="{'legal' if p else 'front'}">
<a class="skip" href="#{'text' if p else 'guide'}">{t('跳到正文','Skip to content')}</a>
{body}
{footer()}
</body>
</html>"""
        (ROOT/filename(p)).write_text(html+'\n',encoding='utf-8',newline='\n')

    def scene_row(i,s):
        key,title,cn,sub,eng=s
        text=eng if en else cn+' · '+sub
        duration=36 if key=='remix' else 48
        return f"""<button class="row" type="button" data-scene="{key}" aria-pressed="{'true' if not i else 'false'}">
        <img loading="lazy" width="82" height="46" src="media/{key}-thumb.webp" alt="">
        <span><b lang="en">{title}</b><small>{text}</small></span>
        <span class="duration">0:{duration}</span>{icon(key)}</button>"""
    def control(key,label,icons,attrs=''):
        return f'<button id="{key}" type="button" aria-label="{label}" title="{label}" {attrs}>'+''.join(map(icon,icons))+'</button>'
    demo_notice = t("原创示例，非游戏原声", "Original demo · No game audio")
    preview=f"""
    <section class="hero" id="listen" aria-label="{t('原创声景试听','Original soundscape previews')}" data-scene="lake">
      <div class="art" aria-hidden="true">{artwork('lake')}</div>
      {nav('')}
      <div class="hud">
        <div class="deck">
          <div class="track" aria-live="polite" aria-atomic="true">
            <span id="mark">{icon('lake')}</span>
            <div><strong id="song" lang="en">Golden Hour</strong><span id="details">{t('落日湖畔 · 钢琴、水波与远处的鸟鸣','Piano, ripples and distant birds')}</span></div>
          </div>
          <div class="transport js">
            {control('prev',t('上一段','Previous scene'),['back'])}
            {control('play',t('播放试听','Play preview'),['play','pause'],'aria-describedby="demo-note"')}
            {control('next',t('下一段','Next scene'),['next'])}
          </div>
          <div class="options js">
            {control('mute',t('静音','Mute'),['sound','mute'])}
            <input id="volume" aria-label="{t('音量','Volume')}" type="range" min="0" max="100" value="65">
            {control('full',t('全屏','Enter fullscreen'),['expand','shrink'])}
          </div>
        </div>
        <div class="source-note">
          <span id="demo-note">{demo_notice}</span>
          <a href="#soundtracks">{t("原声在哪听？","Soundtracks")}</a>
        </div>
        <div class="scrub js"><time id="time">0:00</time><input id="position" type="range" min="0" max="48" step=".1" value="0" aria-label="{t('播放进度','Seek')}"><time id="length">0:48</time></div>
        <p id="message" role="status"></p>
        <audio id="audio" aria-describedby="demo-note" preload="none" src="media/lake.mp3" controls loop></audio>
      </div>
      <a class="reveal" href="#guide" aria-label="{t('向下查看使用指南','Scroll to the guide')}">{icon('down')}</a>
      <dialog id="list" aria-labelledby="list-name">
        <div class="list-head"><div><h2 id="list-name">{t('声景试听','Soundscapes')}</h2><small>{demo_notice}</small></div>
        {control('close', t('关闭','Close'),['close'])}</div>
        <div class="tracks">{''.join(scene_row(i,s) for i,s in enumerate(SCENES))}</div>
        <p>{t('选择一段，循环播放。','Choose a scene to loop it.')}</p>
      </dialog>
    </section>"""
    desc=t('跟随 Minecraft 玩家走回营地，或听完一场云顶之弈 S10 八人模拟对局。试听七段原创示例，下载 Android、Windows 或 Linux 预览版。','Follow a simulated Minecraft player home or listen to an eight-player TFT Set 10 match. Try seven original demos and download IGMP for Android, Windows or Linux.')
    def package_link(suffix, label, platform, size):
        return (f'<a href="{DOWNLOAD}/{PACKAGE}-{suffix}" class="package" '
                f'aria-label="{t("下载","Download")} {platform} · {label} · {size} MiB">'
                f'{icon("download")}<span>{label}</span><small>{size} MiB</small></a>')
    guide=f"""
    <main id="guide" class="wrap">
      <section class="chapter lake">
        <div class="text">
          <h1>{t("按下播放，回到手头的事。","Press play and get back to your day.")}</h1>
          <p>{t("切出游戏去工作，耳边还留着湖水和风声。过了一阵，音乐才轻轻响起。IGMP 想留住的就是这段时间。","You switch away from a game to get some work done. The water keeps moving. A while later, the music comes back. That quiet stretch of time inspired IGMP.")}</p>
          <p>{t("在「本机声景库」播放 Minecraft Java 版，跟着一名模拟玩家采木、探洞，黄昏时往营地走。曲名下写着他在哪儿、在做什么。两首曲子之间，还听得见雨声和流水。","Play Minecraft Java in the Local library. Follow a simulated player gathering wood, exploring caves and heading home at dusk. The line below the track shows where they are and what they’re doing. Between tracks, you can still hear the rain and the river.")}</p>
          <p>{t("想只听音乐和环境声？在「设置 → 自动世界」选择「仅漫游」。","For music and nature sounds alone, choose Settings → Auto world → Ambience only.")}</p>
          <a href="#listen" class="listen-link" data-demo="rain">{icon("rain")}{t("试听原创示例《山间细雨》","Play the Soft Rain demo")}</a>
        </div>
        <figure><img width="740" height="360" loading="lazy" src="media/player{suffix}.webp" alt="{t("湖畔日落，曲名下显示玩家正走回营地","At sunset, the line below the track says the player is heading home")}"></figure>
      </section>
      <section id="tft" class="chapter stage">
        <div class="text">
          <h2>{t("换一局，换一种节奏。","A new mix with every match.")}</h2>
          <p>{t("在《云顶之弈》S10 强音争霸的模拟对局里，八名玩家从同一个卡池买牌。你跟随其中一人，听旋律、和声与鼓点随阵容变化。","In this simulation of Teamfight Tactics Set 10, Remix Rumble, eight players draft from the same champion pool. Follow one of them and hear the melody, chords and drums change with their lineup.")}</p>
          <p>{t("回合旁会显示选秀排在第几批。轮到你时，音乐从轻声恢复到原来的音量。一局结束，名次留在屏幕上，伴奏淡出，稍停片刻再开下一局。","The round display shows your carousel group. The music swells as your turn comes up. At the end, your placement stays on screen as the music fades. After a short pause, a new match begins.")}</p>
          <ol>
            <li>{t("首次打开应用就能看到「本机声景库」。正在听其他声景时，点「设置 → 更换声景」。","The app opens to Local library on first use. If another soundscape is playing, go to Settings → Soundscapes.")}</li>
            <li>{t("点「云顶之弈 S10 · 强音争霸」旁的「播放」。","Tap Play next to TFT Set 10 · Remix Rumble to hear the opening theme.")}</li>
            <li>{t("轻触画面唤出控件。点「设置 → 下一局」换一组搭配。","Tap the artwork to reveal the controls. Choose Next match in Settings to start a fresh mix.")}</li>
          </ol>
          <a href="#listen" class="listen-link" data-demo="remix">{icon("remix")}{t("试听原创示例《霓虹舞台》","Play the Neon Stage demo")}</a>
        </div>
        <figure><img width="390" height="844" loading="lazy" alt="{t("本机声景库列出 Minecraft 的下载量和强音争霸的合成示例说明","Local library showing the Minecraft download size and the synth demo notice for Set 10")}" src="media/library-{t("zh","en")}.png"><img width="390" height="844" loading="lazy" alt="{t("第 3-4 回合选秀，第二批即将入场","Round 3-4, the second carousel group is up next")}" src="media/stage-player{suffix}.webp"></figure>
      </section>
      <section class="about" id="soundtracks" aria-labelledby="soundtracks-title">
        <h2 id="soundtracks-title">{t("想听游戏原声？","Looking for the soundtracks?")}</h2>
        <div>
          <p>{t("原声专辑可以去音乐平台听。想让音乐随天气和对局变化，可以用 IGMP 播放器。","Listen to the albums on music services. Use IGMP for music that changes with the weather or a simulated match.")}</p>
          <p><strong>{t("Minecraft Java 版","Minecraft Java Edition")}</strong><br>
          <a href="{MINECRAFT_ALBUM}" rel="noreferrer">{t("C418《Volume Alpha》· Bandcamp","C418 · Volume Alpha on Bandcamp")}</a><br>
          {t("选择 Minecraft，阅读资源说明，确认有权使用后点「同意并播放」。播放器先用已有音频，再从官方服务器按需补齐。默认世界的音频约 400 MiB，准备期间可能先听到合成示例。","Read the resource notice and choose Agree and play if you have permission. IGMP uses local files first and fetches missing audio from the official server. The default world uses about 400 MiB of audio. You may hear a synth demo while the first track loads.")}</p>
          <p><strong>{t("云顶之弈 S10 · 强音争霸","TFT Set 10 · Remix Rumble")}</strong><br>
          <a href="{SET10_ALBUM}" rel="noreferrer">{t("《REMIX RUMBLE》· Apple Music","REMIX RUMBLE on Apple Music")}</a><br>
          {t("默认在本机按乐谱合成原创分轨，离线也能播放。可导入你有权使用的立体声 WAV 分轨，也兼容旧版 PCM 文件。在线专辑不能直接用作分轨。","Original synth parts play offline. You can import stereo WAV stems you have permission to use. Older PCM stems still work. An album stream cannot be imported as stems.")} <a href="{APP_REPO}/blob/v{PREVIEW}/docs/S10使用与验证.md#本地分轨">{t("分轨导入方法","Stem import guide (Chinese)")}</a></p>
          <p><a href="#download">{t("下载播放器","Download IGMP")}</a> · <a href="{APP_REPO}#在源码工作区运行">{t("从源码构建","Build from source")}</a></p>
          <p>{t("专辑由外部平台提供，能否播放取决于地区和账号。","Album availability depends on your region and account.")}</p>
          <p>{t("各音源有自己的使用条款，打开网页不会替你同意。本站只用七段原创示例展示氛围，不下载或播放游戏录音。","You choose whether to accept each audio provider’s terms. This site only plays seven original demos. It never downloads or plays game recordings.")}</p>
          <a href="#listen" class="listen-link">{t("返回试听","Back to previews")}</a>
        </div>
      </section>
      <section class="about" id="download" aria-labelledby="download-title">
        <div class="release-intro">
          <h2 id="download-title">{t("下载 IGMP","Download IGMP")}</h2>
          <p class="edition">{t("预览版","Preview")} · {PREVIEW}</p>
          <p>{t("S10 的原创分轨现在边播边合成，离线也能听。安装包不含游戏录音。Minecraft 经你确认后才按需下载音频，默认世界约 400 MiB。","Set 10 now synthesizes its original parts as you listen, even offline. No game recordings are included. Minecraft downloads audio after you agree, about 400 MiB for the default world.")}</p>
          <p>{t("Android 只需下载一个 APK。大多数 64 位手机和平板选 ARM64。使用 x86_64 设备或模拟器时选 x86_64。","On Android, download one APK. Choose ARM64 for most 64-bit phones and tablets. Choose x86_64 for devices and emulators that use it.")}</p>
        </div>
        <div>
          <div class="platform"><div><h3>Android</h3><small>8.0+</small></div>
            {package_link("Android-arm64-v8a.apk","ARM64 APK","Android","19.7")}
            {package_link("Android-x86_64.apk","x86_64 APK","Android","20.2")}
          </div>
          <div class="platform"><div><h3>Windows</h3><small>10+ · x64</small></div>
            {package_link("Windows-x64-Setup.exe",t("安装程序","Setup"),"Windows","18.9")}
            {package_link("Windows-x64.zip",t("便携 ZIP","Portable ZIP"),"Windows","18.6")}
          </div>
          <div class="platform"><div><h3>Linux</h3><small>x86_64 · glibc 2.35+</small></div>
            {package_link("Linux-amd64.deb","DEB","Linux","18.3")}
            {package_link("Linux-x86_64.tar.gz","tar.gz","Linux","21.3")}
          </div>
          <p class="release-info">{t("文件由 GitHub 提供。Windows 版未签名。","Files are hosted on GitHub. The Windows build is unsigned.")} <a href="{RELEASE}">{t("版本说明","Release notes")}</a> · <a href="{DOWNLOAD}/{PACKAGE}-Source.zip">{t("配套源码","Source bundle")}</a> · <a href="{DOWNLOAD}/SHA256SUMS.txt">SHA-256</a></p>
          <p><strong>{t("从旧版升级","Upgrading IGMP")}</strong><br>{t("从 0.1.21 至 0.1.23 升级时直接覆盖安装，便携版解压到新文件夹。缓存、设置和导入的分轨可以沿用。要切换到 r13，在「本机声景库」分别点「更新 → 确认并播放」。","Install over versions 0.1.21 through 0.1.23, or unpack the portable build into a new folder. Your cache, settings and imported stems carry over. To switch to r13, choose Update → Confirm and play for each soundscape in Local library.")}</p>
        </div>
      </section>
      <section class="about" id="about">
        <h2>{t("关于 IGMP","About IGMP")}</h2>
        <div>
        <p>{t("IGMP（Immersive Game Music Player）是一款免费的独立播放器。可在 Android、Windows 和 Linux 上使用。","IGMP stands for Immersive Game Music Player. The free preview runs on Android, Windows and Linux.")} <a href="{APP_REPO}">{t("查看应用源码与构建说明","View the app source and build instructions")}</a> · GPL-3.0-only</p>
        <p>{t("应用会实时调度音乐与环境声。请阅读所选声景的资源说明，只使用有权播放的音频。","The app schedules music and ambient sounds in real time. Read any notice for your selected soundscape and only use audio you have the right to play.")}</p>
        <details><summary>{t("舞台模式使用哪些数据？","What data does the stage use?")}</summary>
        <p>{t("开局节奏参考了对局录像。之后由本机模拟买牌、配对、战斗和选秀，战斗简化计算，不逐个模拟棋子的走位和施法。应用不含原视频或玩家档案，不连接游戏客户端，不调用 Riot API，也不提供实战建议。","The opening pace draws on observations of recorded matches. IGMP then simulates purchases, pairings, combat and the carousel locally. It estimates combat outcomes without modeling each unit’s movement or spells. It includes no videos or player profiles, does not connect to the game client or Riot APIs, and offers no live advice.")}</p></details>
        <details><summary>{t("应用需要联网吗？","Does the app need an internet connection?")}</summary>
        <p>{t("只听 S10 可以离线播放。它使用随附的原创合成分轨，不会请求 Minecraft 音频。选择 Minecraft 并同意该声景的资源说明后，应用才会在联网时按需下载缺少的音频。桌面版可加 --offline 启动，关闭下载。","Set 10 plays the included original synth tracks offline. If you only play Set 10, the app never requests Minecraft audio. It can download missing Minecraft audio only after you choose Minecraft and accept its notice. On desktop, start with --offline to disable downloads.")}</p></details>
        </div>
      </section>
    </main>"""
    page('',t('IGMP · 沉浸式游戏音乐播放器','IGMP · '+GROUP),desc,preview+guide)
    policies(en,nav,page,filename,t)


def policies(en,nav,page,filename,t):
    for name,title,sections in (
        ('privacy',t('隐私政策','Privacy Policy'),[
         (t('官网试听','Website previews'),t('本站不要求登录，不设置分析或广告追踪。试听文件、字体与图片均从本站加载。播放器状态只保留在当前页面内，浏览器可能缓存静态资源。','No login is required. We do not use analytics or advertising trackers. This site serves its own audio, fonts and images. Player state lasts for the current page only. Your browser may cache static files.')),
         ('GitHub Pages',t('GitHub Pages 托管本站。为保障安全，GitHub 会记录访问者的 IP 地址。打开外部链接后，对方网站的隐私政策适用。','GitHub Pages hosts this site. GitHub logs visitor IP addresses for security. External links are covered by the destination site’s privacy policy.')+' <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">'+t('GitHub 隐私声明','GitHub Privacy Statement')+'</a>'),
         (t('应用预览版','App preview'),t('应用无需账号。本机保存播放偏好、模拟状态、资源缓存和诊断记录，包括本地安装与会话标识、事件时间、资源编号和错误状态。诊断记录用于排查播放问题，会跨会话留存，不会自动上传。请勿在公开反馈中附上个人信息或完整日志。','The app requires no account. Preferences, simulation state, cached audio and diagnostics stay on the device. For troubleshooting, logs retain local installation and session identifiers, event times, resource identifiers and errors across sessions. The app does not automatically upload diagnostics. Please keep personal details and full logs out of public reports.')),
         (t('联网与清理','Network access and deletion'),t('只听 S10 不会请求 Minecraft 音频。选择 Minecraft 并同意该声景的资源说明后，应用可在联网时向官方资源服务器请求缺少的音频。服务端会收到 IP 地址和所请求的资源标识。桌面版可用 --offline 关闭下载。Windows 用户请先从系统托盘退出原先运行的 IGMP。清除应用数据会移除保存在其中的偏好、记录和缓存。操作前请备份自行放入的音频。','If you only play Set 10, the app never requests Minecraft audio. Once you choose Minecraft and accept its notice, the app can request missing audio from the official resource servers. Those servers receive your IP address and requested asset identifiers. On desktop, --offline disables these requests. On Windows, quit any running copy of IGMP from the system tray first. Clearing app data removes local preferences, logs and caches from that storage. Back up any audio you have placed there first.'))]),
        ('terms',t('使用条款','Terms of Use'),[
         (t('试听与测试','Preview access'),t('本站提供原创片段供个人试听，并链接到 GitHub 上的应用预览版。预览版的功能和可用性可能变化，安装包不含游戏录音。','This site offers original demos for personal listening and links to preview builds on GitHub. Features and availability may change. The packages contain no game recordings.')),
         (t('音频与权利','Audio and rights'),t('仅使用你有权使用的录音和分轨。使用本产品不会赋予你获取、再分发或改编第三方内容的权利。相关录音、游戏名称和商标属于各自权利人。','Use only recordings and stems you have permission to use. This product does not grant rights to acquire, redistribute or adapt third-party content. Recordings, game names and trademarks belong to their respective owners.')),
         (t('代码许可','Code license'),t('本站自有代码采用 GPL-3.0-only。该许可不涵盖独立的插画、试听录音、商标或游戏素材。应用源码与本站源码分开管理。','The original website code is licensed under GPL-3.0-only. This license does not cover the separate illustrations, audio previews, trademarks or game assets. The app and website source are maintained separately.')+f' <a href="{REPO}/blob/main/LICENSE">GPL-3.0-only</a>'),
         (t('独立项目','Independent project'),t('IGMP 由 Ann5t 独立开发。产品未获 Mojang、Microsoft 或 Riot Games 赞助、认可或背书。舞台模式只用于听音乐，不提供对局分析、操作建议或赛事服务。','Ann5t develops IGMP independently. Mojang, Microsoft and Riot Games do not sponsor or endorse it. The stage is for listening only. It provides no match analysis, gameplay advice or tournament services.'))])
    ):
        article=''.join(f'<section><h2>{heading}</h2><p>{text}</p></section>' for heading,text in sections)
        day = 20 if name == "privacy" else 19
        updated = t(f'更新于 2026 年 12 月 {day} 日', f'Updated December {day}, 2026')
        page(name,title+' · IGMP',title+' · '+GROUP,nav(name)+f'<main id="text" class="policy wrap"><h1>{title}</h1><p>{updated}</p>{article}<a class="listen-link" href="{filename("")}">{t("返回试听","Back to listening")}</a></main>')


if __name__ == '__main__':
    for english in (False, True):
        build(english)
