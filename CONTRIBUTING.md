# Working on the IGMP listening site

[Back to the listening site](README.md) · [Design](DESIGN.md) · [Product](PRODUCT.md)

GitHub Pages serves `main` → `/docs`. HTML is pre-rendered and works from a project path. CSS, fonts, imagery, scripts and audio are served locally. Edit the text in `tools/build.py`, run `python tools/build.py` with Python 3.10 or later, and include the regenerated pages in the same commit.

For an interactive local preview, use a server that supports byte ranges for MP3 seeking. The following test starts its own range-capable server.

```sh
uv run --with playwright playwright install chromium
uv run --with playwright python tools/check.py
uv run --with playwright python tools/check.py --url https://ann5t.github.io/igmp-site/
```

## Before opening a pull request

Target `main`. Say what changed for listeners and which checks passed. For a visual change, include narrow and wide screenshots in both languages. Check that the original-demo notice is visible before the first play action and that a shared scene opens without playing audio. Keep game recordings, local paths and access tokens out of public reports.

## Publishing a new app preview

Update the feature descriptions, instructions for existing users and localized app screenshots in both languages. Set `PREVIEW`, package names and sizes in `tools/build.py` using the matching IGMP release. Check each Android button against its APK filename and size. On a narrow screen, both the processor name and the file size should be visible in either language. Regenerate the pages. Keep the current downloads live until the new release is public.

To check a release, set `TAG` to its exact tag and save GitHub’s response outside the checkout. Run the first check before merging the site. After Pages deploys, run the second against the public URL.

```sh
gh release view "$TAG" -R Ann5t/IGMP --json tagName,isDraft,assets > ../igmp-release.json
uv run --with playwright python tools/check.py --release ../igmp-release.json
uv run --with playwright python tools/check.py --release ../igmp-release.json --url https://ann5t.github.io/igmp-site/
```

Also test the public download links without signing in. Check the downloaded files against `SHA256SUMS.txt`. If Pages is behind, fix the site deployment and recheck the same release.

## Sharing a preview

Append `?scene=rain` to the site root or `en.html` to open the rain preview. The player accepts only the scene names listed on that page. An unknown name opens the default lake scene. Verify the title, artwork and selected row. Opening a shared link must not fetch audio. Pressing Play or choosing a row in Scenes starts playback. Seeking before the first play also loads audio but keeps it paused.

## README artwork

Keep repository illustrations in `artwork/`, outside the Pages root. The player and soundscape repositories use a transparent 480 × 120 PNG rendering of [the same pixel mark](artwork/igmp.svg). The [preview](artwork/preview.jpg) shows the Chinese site at 1040 × 565 with `?scene=rain` selected, before playback. Refresh it when the listening controls change. Verify that the screenshot link opens the matching scene and the demo notice is visible on a phone.
