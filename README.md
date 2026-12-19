# IGMP · Immersive Game Music Player

[中文官网](https://ann5t.github.io/igmp-site/) · [English](https://ann5t.github.io/igmp-site/en.html) · [Set 10 walkthrough](https://ann5t.github.io/igmp-site/en.html#tft)

IGMP is a background audio player for work and rest. The Windows and Android prototypes are in testing. This repository contains the website, seven original listening previews, the guide and product policies. The [app source and build instructions](https://github.com/Ann5t/IGMP) are available under GPL-3.0-only. There is no public installer yet.

## Listening

Press play to loop the selected sample. Open Scenes to move from the lakeside to a new time of day, rainy weather or the stage. Previous and next preserve the current playback state. In fullscreen the controls recede while you listen. Move the pointer or tap the artwork to bring them back. The website does not request game audio or require a player account.

## Site maintenance

GitHub Pages serves `main` → `/docs`. HTML is pre-rendered and works from a project path. CSS, fonts, imagery, scripts and audio are served locally. Edit the text in `tools/build.py`, run `python tools/build.py` with Python 3.10 or later, and include the regenerated pages in the same commit.

For an interactive local preview, use a server that supports byte ranges for MP3 seeking. The following test starts its own range-capable server.

```sh
uv run --with playwright playwright install chromium
uv run --with playwright python tools/check.py
uv run --with playwright python tools/check.py --url https://ann5t.github.io/igmp-site/
```

## Rights and contact

Original site code and the IGMP Lake title font are provided under [GPL-3.0-only](LICENSE). The illustrations, screenshots, independent recordings and trademarks are separate from the code license. The website hosts no game recordings.

For feedback or questions about permissions, use [IGMP Issues](https://github.com/Ann5t/IGMP/issues). Reports are public. Leave out personal information and full logs.

Not an official Minecraft product. Not approved by or associated with Mojang or Microsoft.

IGMP isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc.
