"""Writes a new Comicsofy gag as a comic spec: a rotating cast, many places, never a repeated premise."""
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

import yaml

from pipeline.write import generate
from strips.art import PROPS, ROOMS, SIZE, X
from strips.cast import ENSEMBLE, EXTRA_LOOKS, GUESTS, MOODS
from strips.sets import FX, SHOTS

ROOT = Path(__file__).resolve().parent.parent
DASHES = re.compile(r"[‒-―]")
RECENT = []   # specs written in this run, so a week's batch also rotates

CAST = "\n".join(f"- {v}" for v in ENSEMBLE.values())

SYSTEM = f"""You are the head writer of Comicsofy, an Instagram comic with a rotating ensemble. Your bar is the
funniest four-panel strips online: a gag people screenshot and send to the group chat. Specific, sharp,
quotable, a little savage, with heart underneath.

The ensemble (pick exactly 2 per strip; a third only if the joke needs a witness; Pim and Soot mostly appear on
warm days):
{CAST}
Use ensemble characters by their exact names above, never as extras. You may add ONE one-off extra per strip (a
barista, a date, a doctor, a delivery driver, a gym bro...) only when no ensemble character fits. List it in
"extras" with a short name (e.g. "Barista", "The Date") and the closest look.

Clarity rules (a stranger scrolling past must get the joke in 3 seconds):
- Assume the reader has never seen Comicsofy. The joke must work with zero backstory. Never mention or rely on a
  character who is not on screen ("Uncle Dev", "your manager"), and never rely on lore about the cast.
- "hook": the scroll-stopper shown above the comic and at the top of the Reel. Under 10 words, says the situation
  in plain words, no character names. Good: "When the Grim Reaper audits your office plant". Bad: "Corporate Downsizing".
- Panel 1 sets up the whole situation in one line. Every later panel pushes the SAME situation one step further.
  No side plots, no new topic, no new characters after panel 2.
- One place for the whole strip. Do not change room unless the cut itself is the joke.
- The last panel is the punchline: a surprising turn that reframes the setup, said by one character, with a
  visible reaction (shocked, panic, smug, deadpan). It must not repeat or mirror an earlier line.
- One speaker per panel. In a Reel a panel may hold a quick two-line exchange.

Comedy rules:
- Brainstorm 8 premises across different worlds (office, dating, family, money, health, fitness, city life,
  roommates, holidays, the internet). Score each 1 to 10 for how hard it lands with adults, then write the best.
- Comic engines that work: a misdirect where the last line reframes everything; escalation to an absurd
  extreme; a character answering with brutal literal honesty; a dark twist (mortality, burnout, rent, bad
  dates) delivered casually; a wholesome reversal that still gets a real laugh.
- The punchline must be a turn, not a reaction. Banned endings: "Never!", "Typical.", "Classic X", "Nope",
  "Oh no", "Worth it", someone just sighing or agreeing, or a line that repeats the setup.
- Banned premise shape: "X tries to do Y and it goes wrong." Find an angle a stand-up comedian would use.
- Write in each character's voice. Real, specific details beat generic ones ("my 401k is a vibe" beats
  "I have no money"). Under 10 words per line. At most 2 lines per panel.
- Family friendly enough for Instagram: no slurs, no sex, no gore, no real people, brands, or other creators'
  characters. No em or en dashes.

Visual rules:
- Each panel picks a "shot": medium, close or extreme_close (wide only for the opening when the place matters).
  Use close or extreme_close on reactions and the punchline.
- Props must be the actual object in the joke. If the object the joke is about is not in the prop list, the
  dialogue names it and nobody holds a stand-in.
- "fx" (optional list) adds drama: speed_lines (shock), impact (a big reveal), spotlight (a dramatic
  confession), gloom (despair), sparkles (fake glamour or joy), hearts, flashback.
- "sfx" (optional) is a short sound word drawn big, like SLAM, DING, CRUNCH, BZZT.
- "narration" (optional) is a caption box: "Meanwhile", "3 hours later", "Day 47 of my 5am routine".
- A line can have "style": shout (big jagged bubble) or thought (cloud bubble). Silent panels are allowed.
- Moods carry the acting. Give characters the mood the moment needs, and vary it between panels.
- Only the listed rooms, props, moods, positions and sizes can be drawn. Never rely on an action the art cannot
  show; the dialogue, moods, shots and fx carry the comedy. Characters in one panel need different positions.
- "caption": one or two short, funny lines for Instagram, no hashtags.
- "hashtags": 5 hashtags for this gag's audience, each starting with #.
Return JSON only."""


# Some days nice, some days naughty. Each strip gets one tone; the mix over any week is about
# three warm, two satire, two dark.
TONES = {
    "cozy": (3, "TODAY IS A NICE DAY: warm and cozy. The laugh comes from affection, small kindnesses and gentle "
                "absurdity. Nobody is the butt of the joke. No cynicism, no bleak twist. It should leave a smile. "
                "Pim, Soot, Biscuit, Nana June, Lottie and Fern suit this best."),
    "satire": (2, "TODAY IS A NAUGHTY DAY: satire. Aim at a system or habit everyone recognises: hustle culture, "
                  "corporate speak, landlords and fees, subscriptions, self-optimisation, AI hype, wellness trends, "
                  "dating apps. Exaggerate it one step past real. Punch up at the system, never at people who are "
                  "struggling. Brenda, Ravi, Mr. Okafor, Mira, Gus and Dev suit this best."),
    "dark": (2, "TODAY IS A VERY NAUGHTY DAY: dark satire. A bleak subject (mortality, burnout, rent, bureaucracy, "
                "doom, being replaced) delivered cheerfully, as if it were completely normal. Bleak premise, light "
                "delivery, and the darkest line gets the calmest face. No gore, no cruelty toward victims, and "
                "nothing based on a real event, tragedy or person. Mort, Nana June, Mr. Okafor, Dev and Fern suit "
                "this best."),
}


def pick_tone(recent):
    """The tone furthest below its share of the last 14 strips, never the same as the strip before."""
    toned = [ep["tone"] for ep in recent if ep.get("tone") in TONES][-14:]   # strips from before the mix don't count
    seen = Counter(toned)
    prev = toned[-1] if toned else None
    total = sum(w for w, _ in TONES.values())
    need = {t: w / total - seen[t] / max(1, len(toned)) for t, (w, _) in TONES.items() if t != prev}
    return max(need, key=need.get)


def schema(n_panels):
    S, A = {"type": "STRING"}, lambda t, **k: {"type": "ARRAY", "items": t, **k}
    E = lambda vals: {"type": "STRING", "enum": list(vals)}
    member = {"type": "OBJECT", "properties": {
        "who": S, "mood": E(MOODS), "pos": E(list(X)), "size": E(list(SIZE)),
        "flip": {"type": "BOOLEAN"}, "holding": E(PROPS)}, "required": ["who", "mood", "pos", "size"]}
    line = {"type": "OBJECT", "properties": {"who": S, "text": S, "style": E(["normal", "shout", "thought"])},
            "required": ["who", "text"]}
    prop = {"type": "OBJECT", "properties": {"name": E(PROPS), "spot": E(["left", "center", "right"])}, "required": ["name", "spot"]}
    panel = {"type": "OBJECT", "properties": {
        "room": E(list(ROOMS)), "shot": E(list(SHOTS)), "focus": S, "fx": A(E(FX)), "sfx": S, "narration": S,
        "props": A(prop), "cast": A(member, minItems=1), "lines": A(line)},
        "required": ["room", "shot", "cast", "lines"]}
    extra = {"type": "OBJECT", "properties": {"name": S, "look": E(list(EXTRA_LOOKS)), "who_they_are": S},
             "required": ["name", "look"]}
    cand = {"type": "OBJECT", "properties": {"premise": S, "score": {"type": "INTEGER"}}, "required": ["premise", "score"]}
    return {"type": "OBJECT", "properties": {
        "candidates": A(cand), "title": S, "hook": S, "premise": S, "stranger_test": S, "why_its_funny": S, "extras": A(extra), "caption": S,
        "hashtags": A(S), "panels": A(panel, minItems=n_panels[0], maxItems=n_panels[1])},
        "required": ["candidates", "title", "hook", "premise", "stranger_test", "why_its_funny", "caption", "hashtags", "panels"]}


def history(slug):
    """Earlier specs, oldest first: premises to avoid, and the casts and rooms to rotate away from."""
    out = []
    for f in sorted((ROOT / "channels" / slug / "episodes").glob("*.yaml"))[-120:]:
        try:
            out.append(yaml.safe_load(f.read_text()) or {})
        except Exception:
            pass
    return out + RECENT


def used_premises(slug):
    return [p for p in ((ep.get("premise") or ep.get("title")) for ep in history(slug)) if p]


def cast_of(ep):
    return {c["who"] for p in ep.get("panels") or [] for c in p.get("cast", [])}


def main_room(ep):
    rooms = [p.get("room") for p in ep.get("panels") or []]
    return Counter(rooms).most_common(1)[0][0] if rooms else None


def norm(name):
    return re.sub(r"[^a-z]", "", name.lower())


def check(spec, n_panels, recent=(), kind="image"):
    errs = []
    ps = spec.get("panels") or []
    extras = {e["name"] for e in spec.get("extras") or []}
    known = {norm(n) for n in ENSEMBLE}
    for e in extras:
        if norm(e) in known:
            errs.append(f"{e} is an ensemble character; use the exact ensemble name, not an extra.")
    allowed = set(ENSEMBLE) | extras
    if len(extras) > 1:
        errs.append("Use at most one extra.")
    if not n_panels[0] <= len(ps) <= n_panels[1]:
        errs.append(f"Need {n_panels[0]} to {n_panels[1]} panels, got {len(ps)}.")
    hook = (spec.get("hook") or "").strip()
    if not hook or len(hook.split()) > 10:
        errs.append("hook must be under 10 words and say the situation plainly.")
    elif any(norm(w) in known for w in hook.split()):
        errs.append("hook must not use character names.")
    max_lines = 1 if kind == "image" else 2
    for i, p in enumerate(ps):
        names = [c["who"] for c in p.get("cast", [])]
        for n in names:
            if n not in allowed:
                errs.append(f"Panel {i + 1}: {n} is not in the ensemble or extras.")
        if len(set(names)) != len(names):
            errs.append(f"Panel {i + 1} lists a character twice.")
        if len(names) > 3:
            errs.append(f"Panel {i + 1} has more than 3 characters.")
        pos = [c.get("pos") for c in p.get("cast", [])]
        if len(set(pos)) != len(pos):
            errs.append(f"Panel {i + 1} puts two characters in the same position.")
        if len(p.get("lines", [])) > max_lines:
            errs.append(f"Panel {i + 1} has more than {max_lines} line(s); one speaker per panel.")
        for ln in p.get("lines", []):
            if ln["who"] not in names:
                errs.append(f"Panel {i + 1}: {ln['who']} speaks but is not in the panel.")
            if len(ln["text"].split()) > 12:
                errs.append(f"Panel {i + 1}: a line is longer than 10 words.")
            words = set(re.findall(r"[a-z]+", ln["text"].lower()))
            offstage = [n for n in ENSEMBLE if n not in cast_of(spec) and n.split()[-1].lower() in words]
            if offstage:
                errs.append(f"Panel {i + 1}: a line mentions {offstage[0]}, who is not on screen.")
        if p.get("sfx") and len(p["sfx"]) > 10:
            errs.append(f"Panel {i + 1}: sfx must be one short sound word.")
        if p.get("narration") and len(p["narration"].split()) > 7:
            errs.append(f"Panel {i + 1}: narration must be at most 7 words.")
    if not any(p.get("lines") for p in ps):
        errs.append("Nobody speaks.")
    if ps and not ps[-1].get("lines"):
        errs.append("The last panel must hold the punchline line.")
    cast = cast_of(spec)
    if len(cast) > 3:
        errs.append("Use 2 characters, 3 at most, across the whole strip.")
    if len({p.get("room") for p in ps}) > 2:
        errs.append("Keep the strip in one place.")
    if ps and len(ps) > 1 and ps[0].get("room") != ps[-1].get("room") and not any(p.get("narration") for p in ps):
        errs.append("The strip changes place without a narration cut; keep it in one place.")
    regulars = cast & (set(ENSEMBLE) - GUESTS)
    rest = 1 if spec.get("tone") == "cozy" else 4      # Pim and Soot come back sooner on warm days
    if cast & GUESTS and any(cast_of(ep) & GUESTS for ep in recent[-rest:]):
        errs.append(f"Pim and Soot appeared in the last {rest} strip(s); leave them out this time.")
    if not regulars and not (cast & GUESTS):
        errs.append("Use at least one ensemble character.")
    return errs


def brief(recent):
    """What the last few strips used, so the writer rotates."""
    last = [sorted(cast_of(ep)) for ep in recent[-2:]]
    return ("Pairs used in the last two strips (choose a different pair): "
            + ("; ".join(" and ".join(c) for c in last if c) or "none") + ".")


def instagram_caption(brand, text, gag_tags=()):
    """Caption, dotted spacer, then the account's hashtag block. Instagram allows 30 hashtags."""
    tail = brand.get("caption_tail") or []
    lines, used = [], 0
    for row in tail:
        if row and not str(row[0]).startswith("#"):
            lines.append(" | ".join(row))
        else:
            lines.append(" ".join(row))
            used += len(row)
    have = set(" ".join(lines).lower().split())
    extra = []
    for h in list(brand.get("hashtags", [])) + list(gag_tags):
        if h.lower() not in have:
            have.add(h.lower())
            extra.append(h)
    extra = extra[:max(0, 30 - used)]
    if extra:
        lines[-1] = (lines[-1] + " " + " ".join(extra)).strip()
    return text.strip() + "\n.\n.\n.\n" + "\n".join(lines)


def write_strip(brand, rec):
    kind = rec.get("kind", "image")
    n_panels = (4, 4) if kind == "image" else (3, 5)
    recent = history(brand["slug"])
    used = used_premises(brand["slug"]) + list(rec.get("avoid", []))
    tone = rec.get("tone") if rec.get("tone") in TONES else pick_tone(recent)
    user = (f"{TONES[tone][1]}\n\nToday is {date.today():%A %d %B %Y}. Write today's "
            f"{'four-panel comic' if kind == 'image' else 'animated Reel episode (3 to 5 panels, it plays with voices)'}.\n"
            f"{brief(recent)}\n"
            f"Already used premises (do not repeat or echo):\n- " + "\n- ".join(used[-80:] or ["none yet"]))
    errs = []
    for attempt in range(4):
        prompt = user + ("\n\nYour last answer had these problems, fix them:\n- " + "\n- ".join(errs) if errs else "")
        spec = generate(SYSTEM, prompt, schema(n_panels))
        spec["tone"] = tone
        errs = check(spec, n_panels, recent, kind)
        if not errs:
            break
        print(f"  strip check failed ({rec['id']}):", "; ".join(errs[:4]), flush=True)
    if errs:
        return None, "; ".join(errs[:4])
    for p in spec["panels"]:
        p.setdefault("props", [])
        for k in ("sfx", "narration", "focus"):
            if not p.get(k):
                p.pop(k, None)
        if not p.get("fx"):
            p.pop("fx", None)
        for ln in p["lines"]:
            ln["text"] = DASHES.sub(", ", ln["text"]).strip()
            if ln.get("style") in (None, "", "normal"):
                ln.pop("style", None)
        if p.get("narration"):
            p["narration"] = DASHES.sub(", ", p["narration"]).strip()
    tags = [h if h.startswith("#") else "#" + h for h in spec.get("hashtags", [])][:5]
    caption = DASHES.sub(", ", spec["caption"]).strip()
    ep = {
        "format": "strip", "kind": kind, "tone": tone, "title": spec["title"], "hook": DASHES.sub(", ", spec["hook"]).strip(),
        "premise": spec["premise"],
        "extras": [{"name": e["name"], "look": e["look"]} for e in spec.get("extras") or []],
        "panels": spec["panels"],
        "caption": instagram_caption(brand, caption, tags),
        "description": {"summary": caption},
    }
    if not ep["extras"]:
        ep.pop("extras")
    RECENT.append(ep)
    return ep, None
