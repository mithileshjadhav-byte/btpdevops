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
1. Install Draw Things or ComfyUI and test the style with Shots 1, 2 and 14 (no characters needed).
2. Generate the Asha model sheet with the design prompt and choose a final look.
3. Train or prepare the Asha reference images and generate Shots 8, 10 and 13.
4. Animate all 14 shots, add voices, and edit the 60-second pilot.
5. Post the pilot as a Short in both languages and watch the comments.
