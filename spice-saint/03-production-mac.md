# Production Setup on a Mac

## What a Mac can and can't do
| Task | On your Mac? | Recommendation |
|---|---|---|
| Image generation (characters, keyframes) | ✅ Yes, on Apple Silicon (M1–M4) with 16GB+ RAM | **Draw Things** (free, Mac App Store) for easiest start, or **ComfyUI** for automation |
| Character LoRA training | ⚠️ Possible but slow | Try Draw Things' built-in training first. If it's too slow, use hosted training (fal.ai / Replicate) for a few dollars per character |
| Video generation (image → clip) | ❌ Too slow locally | Hosted services: **Kling**, **Hailuo (MiniMax)**, **Runway**, **Veo**, Luma. Compare quality on Shot 2 and Shot 14 first |
| Voices (EN + HI) | ✅ Via web | **ElevenLabs**: the same voice can speak English and Hindi |
| Music | ✅ Via web | **Suno** / **Udio** for the theme and background music. Check each service's commercial-use terms for your plan |
| Editing + subtitles | ✅ Yes | **CapCut** (easy) or **DaVinci Resolve** (free, professional) |

Intel Mac: use hosted services for images too (Midjourney, or Flux through fal.ai).

## Pipeline per episode
1. **Script + shot list:** Claude (already done for the pilot).
2. **Keyframes:** one image per shot. Generate 3–4 options and pick the best.
   Fix hands and faces with inpainting in Draw Things or ComfyUI.
3. **Animate:** upload each keyframe to the video tool with its "Motion" line as
   the prompt. 5-second clips. Expect 2–3 tries per shot.
4. **Voices:** generate each line in EN and HI and export them as separate files.
5. **Music + SFX:** one theme, two or three background loops, a sizzle library
   (record a real tadka on your phone for an authentic sound).
6. **Edit:** clips, voice, music and SFX, then subtitles. Export two versions: EN and HI.
7. **Publish:** upload both. One option is a single video with multi-language
   audio tracks; the other is separate EN and HI Shorts, which is easier to start.

## Rough first-month budget (prices change; check before buying)
- Video generation subscription: about $10–40
- ElevenLabs: about $5–22
- Music generator: about $10
- Optional Midjourney: about $10
- **Total: roughly $35–80/month** for the pilot plus the first few episodes.

## Order of work (next 2 weeks)
1. Install Draw Things or ComfyUI and test the art style with shots that have no
   characters: food glowing with spice magic, Pranavarsha temple landscapes, the tadka sizzle.
2. Generate model sheets for Anand, Devika, Bhola and Mirchi from the design
   prompts in the story bible, and choose their final looks.
3. Train a LoRA for each main character, starting with Anand.
4. Make the reusable shot bank: the opening title, the chakra lotus power-up, the
   tadka sizzle, the Akshaya Dabba opening.
5. Produce Episode 1 once its full script is written.

## Scale of a 2-hour season (be realistic)
| Item | Per episode (~10 min) | Per season (12 eps, ~2 hr) |
|---|---|---|
| New shots | ~130–150 | ~1,600–1,800 |
| AI video clips (about half the shots; the rest are stills with camera moves, parallax and effects) | ~70 | ~800 |
| Generated video including retries (×2–3) | ~15–20 min | ~3 hours |
| Voice audio (EN + HI) | ~20 min | ~4 hours |

**Rough cost per season** (prices vary widely and change often, so check before you commit):
- Video generation: **about $500–3,000**, the biggest cost. Plans with
  unlimited or relaxed generation can bring this down a lot.
- Voices: a higher ElevenLabs tier, about $22–99/month while producing.
- Images: about free, generated locally on your M4.
- Music: about $10–30/month.

**Time:** for one person, plan on **2–3 weeks per episode** at first, getting
faster once the character LoRAs, the reusable shots and the workflow are set up.

## How to keep it doable
1. **Release weekly as you go.** Don't wait for the full season, and use viewer
   feedback from the early episodes.
2. **Use limited animation.** Anime itself uses many still frames with camera
   pans, effects and lip flaps. Only animate the moments that matter: fights,
   cooking and power-ups.
3. **Build a shot bank of reusable shots** (opening, power-up lotus, tadka
   sizzle, locations).
4. **Let automation do the repetitive work.** Claude can turn each script into
   batch prompt files, generate all the voice lines through the API, and build
   the rough cut automatically with ffmpeg. You spend your time choosing the best
   takes and doing the final edit.
