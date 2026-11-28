#!/usr/bin/env python3
"""Turn an episode script (markdown) into a shot list for production.

Reads the episode script and the story bible, expands every [TOKEN] into the
character's design prompt, adds the palette and style base, and writes:
  shots.json   - machine-readable shot list (used by make_animatic.py)
  prompts.md   - copy-paste prompts for Draw Things / ComfyUI, in generation order

Usage:
  python3 build_shots.py ../04-episode-01-script.md ep01
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BIBLE = HERE.parent / "01-story-bible.md"

STYLE_BASE = "3D animated film style, stylized 3D render, volumetric lighting, cinematic, highly detailed"
# FLUX ignores negative prompts; this is for SDXL-type models. "3d" removed now that the look is 3D.
NEGATIVE = "photorealistic, photo, extra fingers, deformed hands, text, watermark, blurry, letters, logo, pagoda, chinese architecture"
# Words that make sense on a model sheet but not inside a scene.
SHEET_WORDS = ["character model sheet", "model sheet", "front view", "side view", "back view",
               "white background", "multiple poses", "2D cel-shaded anime"]
# Bible headings to pull design prompts from, for tokens the script defers to the bible.
BIBLE_TOKENS = {"ANAND": "### Anand", "BHOLA": "### Bhola", "DEVIKA": "### Devika",
                "MIRCHI": "### Mirchi", "TARA": "### Tara", "RUDRADEV": "### Commander Rudradev",
                "DHANU BABA": "### Dhanu Baba", "KAALNEMI": "### Acharya Kaalnemi"}

SHOT_RE = re.compile(r"^\*\*([A-Z]{1,2}\d+[a-z]?) · (\d+)s(?: · ([^*]+))?\*\*(.*)$")
LINE_RE = re.compile(r'\*\*([A-Z][A-Z /.\-()]*?)\*\*\s*(?:\(([^)]*)\)\s*)?EN: "(.+?)" · HI: "(.+?)"')
TAG_RE = re.compile(r"\*([A-Z][A-Z\-]+)(?: palette)?(?:[ ,]+([^*]+))?\*")


def clean_sheet(prompt):
    for w in SHEET_WORDS:
        prompt = prompt.replace(w, "")
    for a, b in [("anime boy", "Indian boy"), ("anime girl", "Indian girl"), ("anime man", "Indian man"),
                 ("anime young man", "Indian young man"), ("anime old hermit", "Indian old hermit"),
                 ("cute anime baby yali", "cute baby yali"), ("anime asura", "asura")]:
        prompt = prompt.replace(a, b)
    return re.sub(r"(,\s*)+", ", ", prompt).strip(" ,")


def bible_prompts():
    text = BIBLE.read_text(encoding="utf-8")
    out = {}
    for token, heading in BIBLE_TOKENS.items():
        i = text.find(heading)
        if i < 0:
            continue
        m = re.search(r"\*\*Design prompt:\*\* `([^`]+)`", text[i:])
        if m:
            out[token] = clean_sheet(m.group(1))
    return out


def parse(script_path):
    lines = Path(script_path).read_text(encoding="utf-8").splitlines()

    # Token table and palettes come from the "Production keys" section.
    tokens, palettes = bible_prompts(), {}
    for ln in lines:
        m = re.match(r"\|\s*`\[([A-Z ]+)\]`\s*\|\s*`([^`]+)`\s*\|", ln)
        if m:
            tokens[m.group(1)] = m.group(2)
        m = re.match(r"- \*\*([A-Z][A-Z\-]+):\*\* `([^`]+)`", ln)
        if m:
            palettes[m.group(1)] = m.group(2)

    shots, cur, palette, extra = [], None, None, None
    in_op, op_items, in_panel_block = False, [], False

    def finish():
        if cur:
            shots.append(cur)

    for ln in lines:
        s = ln.strip()
        if s.startswith("## "):
            finish(); cur = None
            in_op = "OPENING TITLE" in s
            m = TAG_RE.search(s)
            if m:
                palette, extra = m.group(1), m.group(2)
            elif any(w in s for w in ("RECIPE", "PREVIEW", "COLD OPEN")):
                palette, extra = None, None
            # otherwise keep the previous scene's palette
            continue
        if in_op:
            m = re.match(r"^(\d)\. (.+)$", s)
            if m:
                op_items.append(m.group(2))
            if op_items and s.startswith("---"):
                in_op = False
                durs = [4, 4, 4, 4, 4, 4, 3, 3]
                for k, item in enumerate(op_items):
                    shots.append({"id": f"OP{k+1}", "dur": durs[k] if k < len(durs) else 4,
                                  "type": "Opening title", "palette": "PRANAVARSHA",
                                  "raw_prompt": item, "motion": "", "panel": "", "lines": [],
                                  "extra": None})
            continue
        m = SHOT_RE.match(s)
        if m:
            finish()
            sid, dur, kind, rest = m.groups()
            tag = TAG_RE.search(rest or "")
            cur = {"id": sid, "dur": int(dur), "type": (kind or "").strip(),
                   "palette": tag.group(1) if tag and tag.group(1) in palettes else palette,
                   "extra": (tag.group(2) if tag else None) or extra,
                   "raw_prompt": None, "motion": "", "panel": "", "lines": []}
            pm = re.search(r"`([^`]+)`", rest or "")
            if pm:
                cur["raw_prompt"] = pm.group(1)
            if "SYSTEM PANEL" in (rest or ""):
                cur["is_panel"] = True
            continue
        if cur is None:
            continue
        if s.startswith("```"):
            in_panel_block = not in_panel_block
            continue
        if in_panel_block:
            cur["panel"] += (s + "\n")
            continue
        if cur["raw_prompt"] is None:
            pm = re.match(r"^- (?:Image: )?`([^`]+)`", s)
            if pm:
                cur["raw_prompt"] = pm.group(1)
                continue
        if s.startswith("- Motion:"):
            cur["motion"] = s[len("- Motion:"):].split("· SFX")[0].strip()
        pm = re.search(r"\*Panel[^*]*:\*\s*(.+)$", s)
        if pm and not cur["panel"]:
            cur["panel"] = re.sub(r"\*\*|\*", "", pm.group(1)).strip()
        for lm in LINE_RE.finditer(s):
            spk, note, en, hi = lm.groups()
            cur["lines"].append({"speaker": spk.strip(), "note": note or "",
                                 "en": en, "hi": hi})
    finish()

    # Expand prompts.
    for sh in shots:
        raw = sh.pop("raw_prompt")
        if not raw:
            sh["prompt"], sh["desc"] = "", ""
            continue
        sh["desc"] = raw  # short version with [TOKENS], for placeholder cards
        p = raw
        for tok, val in tokens.items():
            p = p.replace(f"[{tok}]", val)
        parts = [p]
        if sh["palette"] and sh["palette"] in palettes and not sh["id"].startswith("R"):
            parts.append(palettes[sh["palette"]])
        if sh.get("extra"):
            parts.append(sh["extra"].strip())
        if not sh["id"].startswith("R"):
            parts.append(STYLE_BASE)
        sh["prompt"] = ", ".join(x.strip(" ,") for x in parts if x)
        sh["negative"] = NEGATIVE
    for sh in shots:
        sh.pop("extra", None)
    return shots


def priority(sh):
    """Generation order: no-character shots first, then by character."""
    p = sh["prompt"].lower()
    if not sh["prompt"]:
        return 9
    if "16 years old" in p or "19 years old" in p or "17 years old" in p:
        return 3
    if "24 years old" in p or "70 year old" in p or "teenage boy" in p:
        return 2
    if any(w in p for w in ["man,", "woman", "boy", "girl", "driver", "landlord", "people", "mourners", "priest"]):
        return 4
    return 1


def main():
    script, name = sys.argv[1], sys.argv[2]
    shots = parse(script)
    outdir = HERE / name
    outdir.mkdir(exist_ok=True)
    (outdir / "shots.json").write_text(json.dumps(shots, ensure_ascii=False, indent=1), encoding="utf-8")

    labels = {1: "Group 1: no characters (start here, to lock the art style)",
              2: "Group 2: Rohan (adult), teen Rohan and Aaji",
              3: "Group 3: Anand, Bhola and Devika (need consistent faces)",
              4: "Group 4: supporting characters and crowds",
              9: "No image needed (edit-only)"}
    total = sum(s["dur"] for s in shots)
    md = [f"# {name.upper()} prompts", "",
          f"{len(shots)} shots · {total // 60}:{total % 60:02d} of planned screen time.", "",
          "**Settings:** 16:9 at **1344 × 768**. Save each image as `images/<SHOT ID>.png`, "
          "for example `images/A13.png`.", "",
          f"**Negative prompt (all shots):** `{NEGATIVE}`", ""]
    for g in sorted(labels):
        group = [s for s in shots if priority(s) == g]
        if not group:
            continue
        md += [f"## {labels[g]} · {len(group)} shots", ""]
        for s in group:
            md.append(f"**{s['id']}** · {s['dur']}s · {s['type']}")
            md.append("```")
            md.append(s["prompt"] or "(no image: title card / end screen)")
            md.append("```")
        md.append("")
    (outdir / "prompts.md").write_text("\n".join(md), encoding="utf-8")
    print(f"{len(shots)} shots, {total}s ({total/60:.1f} min) -> {outdir}")


if __name__ == "__main__":
    main()
