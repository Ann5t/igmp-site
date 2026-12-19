# Working on the IGMP listening site

[Back to the listening site](README.md) · [Design](DESIGN.md) · [Product](PRODUCT.md)

GitHub Pages serves `main` → `/docs`. HTML is pre-rendered and works from a project path. CSS, fonts, imagery, scripts and audio are served locally. Edit the text in `tools/build.py`, run `python tools/build.py` with Python 3.10 or later, and include the regenerated pages in the same commit.

For an interactive local preview, use a server that supports byte ranges for MP3 seeking. The following test starts its own range-capable server.

```sh
uv run --with playwright playwright install chromium
uv run --with playwright python tools/check.py
uv run --with playwright python tools/check.py --url https://ann5t.github.io/igmp-site/
```

## Sharing a preview

Append `?scene=rain` to the site root or `en.html` to open the rain preview. The player accepts only the scene names listed on that page. An unknown name opens the default lake scene. Verify the title, artwork and selected row. The audio request should start only after a listener presses Play.

## README artwork

Keep repository illustrations in `artwork/`, outside the Pages root. The player and soundscape repositories use a transparent 480 × 120 PNG rendering of [the same pixel mark](artwork/igmp.svg). The [preview](artwork/preview.jpg) shows the Chinese homepage at 960 × 510 before playback. Refresh it when the listening controls change.
