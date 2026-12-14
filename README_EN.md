[中文](README.md) · [Release files](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0) · [Shot list](docs/storyboard/) · [Credits](CREDITS.md)

# West Lake Snow

[![A skiff on the lake at first watch](gallery/huxin/1610.jpg)](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_1080p.mp4)

## Watching Snow at the Mid-Lake Pavilion · 湖心亭看雪

After three days of snow, a man slips out onto Hangzhou’s West Lake in the first watch of the night. He thinks he has the lake to himself. Under the eaves of the pavilion, two strangers are already warming wine.

A three-minute adaptation of a prose miniature by Zhang Dai. The 37 shots include a 35-second rising camera move, three individually staged cups of wine and a boatman's parting remark. The five characters are original animated designs. Three synthesized Mandarin voices carry the story. The pavilion, journey and costumes are interpretations informed by historical sources.

[1080p film](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_1080p.mp4) · [4K film](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_4K.mp4) · [10-second scene](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_Guest_Revised.mp4) · [Clean 10-bit video, no audio](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_ImageMaster_444_10bit.mp4)

![Sixteen stills from the film](gallery/huxin/storyboard.jpg)

## West Lake After Snow · 湖山霁雪

[![The causeway at sunrise](gallery/westlake/panorama.jpg)](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/WestLake_1080p.mp4)

A single 30-second virtual flight starts at water level near Broken Bridge and climbs over the Bai Causeway. Its shoreline, mountains and lake became the foundation of the longer film.

[1080p film](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/WestLake_1080p.mp4) · [4K film](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/WestLake_4K.mp4) · [Editable scene and reconstruction kit](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/WestLake_Project.zip)

## Make a working copy

Open [the compact render kit](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_Render.zip) in Blender 4.5.6 LTS. The file `Film.blend` opens on frame 2458. Use scene 00 for the edit, 01 for frames 1–480 and 02 for frames 481–4320. Both films use Cycles at 3840 × 2160, 24 fps.

From a checkout with Python 3.9+, choose **render**, **studio** or **westlake** and use the same name for both commands.

```bash
python tools/download.py render
python tools/workspace.py render
python workspace/render/prepare.py --offline
```

The **studio** option downloads and verifies four volumes, joins them into one ZIP and extracts the full production workspace with the second command. Allow 26 GB free for the parts, combined ZIP and extracted files. Open `workspace/studio/Huxin/湖心亭看雪.html` for the offline film book. For manual downloads, put all four parts in `downloads` and run `python tools/download.py studio --offline`.

[Source layout](tools/layout.json) maps the scripts in this repository to their production locations. The workspace command overlays the source files onto a new extraction. Pass `--original` for the exact release. For encoding, install FFmpeg with libx264, libass and zscale, plus ffprobe. The optional speech service uses separate model weights. The films have Mandarin audio and Chinese subtitles.

[Project software](LICENSE) is distributed under GPL-3.0-or-later. [Original artwork and documentation](LICENSE-ART.md) are available under CC BY 4.0. Preserve the [third-party credits and data notices](NOTICE.md). [Contributions](CONTRIBUTING.md) welcome.
