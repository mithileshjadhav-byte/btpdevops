# Production Kit — make the Episode 1 animatic on your Mac

An **animatic** is the episode as a timed slideshow: one still image per shot,
shown for that shot's length with a slow camera move, plus scratch voices and
subtitles. Studios make one before animating anything. It shows the look and
the pacing, and what to change, **before** you spend money on AI video.

You can build it at any stage. Shots you haven't drawn yet appear as text cards,
so the animatic fills in as you go.

## Files
| File | What it is |
|---|---|
| `ep01/prompts.md` | **Every image prompt for Episode 1**, grouped in the order to generate them |
| `ep01/shots.json` | The shot list the animatic script reads (generated, don't edit) |
| `build_shots.py` | Rebuilds `prompts.md` and `shots.json` after the episode script changes |
| `make_animatic.py` | Builds the animatic video |

## One-time setup (Mac)
1. Install Homebrew if you don't have it (instructions at brew.sh), then ffmpeg:
   ```bash
   brew install ffmpeg
   ```
2. Get the project onto your Mac:
   ```bash
   git clone -b claude/exciting-faraday-vy7cma https://github.com/mithileshjadhav-byte/btpdevops.git
   ```
   ```bash
   cd btpdevops/spice-saint/production
   ```
3. *(Optional, better scratch voices)* In **System Settings → Accessibility →
   Spoken Content → System Voice → Manage Voices**, download **Rishi**
   (English, India), **Veena** or **Isha** (English, India) and **Lekha** (Hindi).

## Step 1: Generate the images
1. Open `ep01/prompts.md`.
2. In **Draw Things**, set the size to **1344 × 768** and paste the negative prompt.
3. Work through the prompts **in group order**:
   - **Group 1, no characters:** landscapes, food, fire, objects. These lock the
     art style. Get these looking right first.
   - **Group 2, Rohan and Aaji:** make their model sheets, pick a look, then
     keep their faces the same (LoRA or reference image).
   - **Group 3, Anand, Bhola and Devika:** same approach.
   - **Group 4, supporting cast and crowds.**
4. Save each image into `ep01/images/` and **name it after the shot ID**, for
   example `ep01/images/A13.png`. `.png`, `.jpg` and `.webp` all work.

## Step 2: Build the animatic
```bash
python3 make_animatic.py ep01
```
```bash
python3 make_animatic.py ep01 --lang hi
```
- Output: `ep01/out/ep01_animatic_en.mp4` (and `_hi`), plus an `.srt` subtitle file.
- Quick test of one part only: `python3 make_animatic.py ep01 --only A` (or `--only B25,B26`).
- Missing images show as text cards. Shots with no image of their own (System
  panel moments) reuse the previous shot's image.
- At the end it lists **shots where the dialogue runs longer than planned**.
  Those shots are lengthened automatically, and they're the places to fix the
  timing in the script.

## Step 3: Watch it and note what to change
While watching, write down:
- Shots where the **style or character looks wrong**: regenerate those images.
- Places that **drag or feel rushed**: change the shot durations in the script.
- **Missing beats**: places that need an extra shot or a line.
- Moments that clearly **need real motion** (fights, the flood, the pyre): those
  are the shots to spend AI video credits on later.

Send the notes to Claude and the script and prompts get updated.

## After the script changes
```bash
python3 build_shots.py ../04-episode-01-script.md ep01
```
Then run `make_animatic.py` again. Your images are kept, as long as the shot IDs stay the same.
