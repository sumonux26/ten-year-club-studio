"""Writes one Ten Year Club episode (a scene plan + narration) with Gemini and checks it against what the engine can draw."""
import json, re
import gemini
from acts import ACTS
from race import CARGO
import props as propmod

ACTIVITIES = {
    'spend': 'spends every paycheck on new stuff (gadgets appear, later a DEBT bag grows)',
    'invest': 'invests part of every paycheck (coin piles grow, compounding, a money tree after the twist)',
    'save': 'saves coins in a jar (slow, steady)',
    'scroll': 'sits on the couch scrolling the phone (later tired, a grey cloud)',
    'read': 'reads books every night (book stack grows, a light bulb turns on after the twist)',
    'train': 'lifts weights / exercises (power bar grows, a trophy after the twist)',
    'junk': 'eats junk food on the couch (food boxes pile up, energy bar drains, belly grows)',
    'healthy': 'walks and eats healthy (energy bar rises, a heart after the twist)',
    'procrastinate': 'lies on the couch, says "later" (LATER sticky notes pile on the wall, fall down at the end)',
    'practice': 'practices a skill at a desk with a laptop (level badge LV 1..10, trophy after the twist)',
}
BEHAVIORS = {
    'steady': 'climbs one step at a time, never stops, reaches the top (the winner)',
    'sprint_stop': 'runs up half the stairs fast, then gets tired and stops',
    'rush_fall': 'rushes up fast, then slips back down near the bottom at the twist',
    'late_start': 'starts late (at the twist) but climbs steadily, almost reaches the top',
    'slow': 'climbs slowly and only gets halfway',
    'never_start': 'never starts: sits on the floor scrolling the phone',
}
COLORS = ('gold', 'red', 'orange', 'grey', 'blue', 'green', 'white')

RULES = """You write one episode of ONE YEAR CLUB: a 20-30 second animated YouTube Short / Facebook Reel with white stick figures in a dark room under spotlights.
Every episode compares two choices over ONE YEAR (12 months) and ends with a reveal the viewer could not guess at the start. Audience: international, English, phone viewers 16-40.

Topic: {topic}
Kind: {kind}
{notes}
Rules:
- Time span: exactly ONE YEAR. Use "unit": "MONTH", "steps": 12 and "twist_at" 6-8. Never talk about 10 years or decades. Results must be realistic after 12 months.
- Curiosity first: the first line asks one clear question ("Who's ahead after 1 year?"). The answer stays hidden until the reveal line.
- A twist: before the twist the LOSER looks happy and winning; after it, the truth shows. Make the viewer think "wait, what?".
- Honest numbers: results must be realistic and explainable (e.g. money with plain compound interest). If the result is a number, put the assumption in "note" (max 90 chars, e.g. "illustration: $500/month at 7%/yr vs card debt at 22%/yr"). Never promise returns, never name stocks, coins or real companies.
- Kind and simple: no shaming groups, no stereotypes, no medical claims, no politics, no brands, family-friendly. Simple English a 12-year-old understands.
- Exactly 7 narration lines in "lines" (said by a calm narrator), together 55-75 words:
  1 hook question, 2 what #1 does, 3 what #2 does (and why it looks worse), 4 the twist ("But in month 7, something flips."), 5 what happens after the twist, 6 the reveal, 7 the call to comment ("Which one are you? Comment one, or two.").
- "banners": 7 big on-screen texts for the silent version, one per line, max 32 characters each, UPPERCASE. The first may be "".
  Use #1 and #2 for the two people. Numbers and % are highlighted automatically.
- No emojis anywhere.
"""

FORMAT_SPLIT = """Return ONLY one JSON object (no markdown):
{
 "template": "split",
 "chip": "2-3 words, e.g. MONEY TEST / HABIT TEST / HEALTH TEST",
 "title": "on-screen title, max 18 chars, e.g. SAME SALARY.",
 "question": "on-screen question, max 30 chars, e.g. WHO'S AHEAD IN 1 YEAR?",
 "unit": "MONTH",
 "steps": 12,
 "twist_at": the month where the twist happens (6-8),
 "a": {"label": "#1's role, 1 word, max 11 chars, e.g. SPENDER", "activity": ACTIVITY, "color": "red", "meter": "what we measure, max 14 chars", "result": "final value, max 10 chars, e.g. -$35,525", "wins": false},
 "b": {"label": "#2's role, 1 word, max 11 chars", "activity": ACTIVITY, "color": "gold", "meter": "max 14 chars", "result": "max 10 chars", "wins": true},
 "lines": [7 strings], "banners": [7 strings], "note": "assumption for the numbers or \\"\\"",
 "yt_title": "YouTube title, max 70 chars, a question or contrast, no hashtags",
 "description": "2 short sentences + the assumption",
 "tags": ["8-12 lowercase tags"]
}
ACTIVITY must be one of:
""" + '\n'.join(f'- {k}: {v}' for k, v in ACTIVITIES.items()) + """
#1 is always the one who loses in the end (wins false) and looks happy before the twist. Pick activities that show the topic clearly."""

FORMAT_STAIRS = """Return ONLY one JSON object (no markdown):
{
 "template": "stairs",
 "chip": "MINDSET",
 "title": "on-screen title, max 22 chars, e.g. TALENT VS HARD WORK",
 "question": "max 30 chars, e.g. WHO REACHES THE TOP?",
 "stairs": {"steps": 8, "figures": [ 2 or 3 of {"label": "1-2 words, max 12 chars, UPPERCASE", "behavior": BEHAVIOR, "color": COLOR} ]},
 "lines": [7 strings], "banners": [7 strings],
 "yt_title": "max 70 chars", "description": "2 short sentences", "tags": ["8-12 lowercase tags"]
}
Exactly one figure is "steady" (the winner, color gold). Optionally one "never_start" (color grey).
BEHAVIOR: """ + '; '.join(f'{k} = {v}' for k, v in BEHAVIORS.items()) + """
COLOR: """ + ', '.join(COLORS) + """
Lines: 1 hook question, 2-3 what each figure does, 4 the turning point, 5 what happens next, 6 who reaches the top, 7 "Which one are you?"."""

FORMAT_RACE = """Return ONLY one JSON object (no markdown):
{
 "template": "race",
 "chip": "2-3 words, e.g. MONEY TEST / HABIT TEST / HEALTH TEST",
 "title": "on-screen title, max 18 chars, e.g. SAME SALARY.",
 "question": "on-screen question, max 30 chars, e.g. WHO'S AHEAD IN 1 YEAR?",
 "unit": "MONTH",
 "steps": 12,
 "twist_at": the month where the twist happens (6-8),
 "a": {"label": "#1's role, 1 word, max 9 chars, e.g. SPENDER", "color": "red", "cargo": CARGO, "stops": ["2-4 fun things #1 stops for, 1 word each, max 8 chars, e.g. PHONE, SHOES, TV, SNACKS"], "drag": "the heavy ball #1 drags after the twist, 1 word, max 8 chars, e.g. DEBT / TIRED / STRESS", "meter": "what we measure, max 14 chars", "result": "final value, max 10 chars, e.g. -$12,000", "wins": false},
 "b": {"label": "#2's role, 1 word, max 9 chars", "color": "blue", "cargo": CARGO, "boost": "small boost text that floats up after the twist, max 6 chars, e.g. +7% / +XP / +1 LV", "meter": "max 14 chars", "result": "max 10 chars", "wins": true},
 "lines": [7 strings], "banners": [7 strings], "note": "assumption for the numbers or \\"\\"",
 "yt_title": "YouTube title, max 70 chars, a question or contrast, no hashtags",
 "description": "2 short sentences + the assumption",
 "tags": ["8-12 lowercase tags"]
}
The video: two cars race on one road, seen from behind, a stick figure driving each. #1 (wins false) leads early and stops at shops for fun things (its "stops"); after the twist it drags a heavy "drag" ball and falls back. #2 keeps loading its "cargo" every step, gets "boost" after the twist and overtakes.
CARGO (what piles up in the car) must be one of: """ + ', '.join(CARGO) + """ (coins for money, books for learning, weights for fitness, hearts for health/relationships, stars for skill, bricks for building, apples for food, clocks for time).
Lines 2 and 3 should describe what each driver does, as if they were driving the race."""

FORMAT_VALLEY = """Return ONLY one JSON object (no markdown):
{
 "template": "valley",
 "chip": "2-3 words, e.g. MINDSET TEST / HABIT TEST",
 "title": "on-screen title, max 18 chars, e.g. TWO KINDS OF PAIN",
 "question": "max 30 chars, e.g. WHICH ONE WILL YOU CHOOSE?",
 "unit": "MONTH",
 "steps": 12, "twist_at": 6-8,
 "a": {"label": "#1's choice, 1 word, max 12 chars, e.g. COMFORT", "pit": "the big fire valley #1 falls into after the twist, 2-4 words, max 20 chars, e.g. PAIN OF REGRET", "result": "1-3 words, max 14 chars, e.g. STUCK", "wins": false},
 "b": {"label": "#2's choice, 1 word, max 12 chars, e.g. DISCIPLINE", "pit": "the small fire pit #2 walks through first, 2-4 words, max 20 chars, e.g. PAIN OF DISCIPLINE", "result": "1-3 words, max 14 chars, e.g. AT THE TOP", "wins": true},
 "lines": [7 strings], "banners": [7 strings], "note": "",
 "yt_title": "YouTube title, max 70 chars, a question or contrast, no hashtags",
 "description": "2 short sentences",
 "tags": ["8-12 lowercase tags"]
}
The video: two glowing stick figures on black. #1 walks an easy flat road and looks happy; at the twist the road cracks and breaks and #1 falls into a deep valley of fire ("a.pit"). #2 first walks through a small fire pit ("b.pit": the hard part paid early) that gets smaller every year, then climbs a hill to the top.
Pick topics where paying a small pain early beats an easy start (discipline vs comfort, learning vs scrolling, saving vs spending, training vs skipping, facing fear vs avoiding it).
Lines: 1 hook question, 2 what #1 does (easy), 3 what #2 does (hard, the small pain), 4 the twist ("But in month 7, something flips."), 5 what happens after, 6 the reveal, 7 "Which one are you? Comment one, or two." """

FORMAT_PROP = """Return ONLY one JSON object (no markdown):
{
 "template": "TPL",
 "chip": "2-3 words, e.g. MONEY TEST / HABIT TEST / MINDSET TEST",
 "title": "on-screen title, max 18 chars, e.g. SAME SALARY.",
 "question": "on-screen question, max 30 chars, e.g. WHO'S AHEAD IN 1 YEAR?",
 "unit": "MONTH",
 "steps": 12, "twist_at": 6-8,
 "a": {"label": "#1's role, 1 word, max 12 chars, e.g. SPENDER", "thing": "what makes #1 fail in the picture, 1-3 words, max 18 chars", "result": "final value or 1-3 words, max 14 chars, e.g. -$12,400 / BURNED OUT", "wins": false},
 "b": {"label": "#2's role, 1 word, max 12 chars, e.g. SAVER", "thing": "#2's hidden strength in the picture, 1-3 words, max 18 chars", "result": "max 14 chars, e.g. $86,000 / FULL OF LIFE", "wins": true},
 "lines": [7 strings], "banners": [7 strings], "note": "assumption for the numbers or \\"\\"",
 "yt_title": "YouTube title, max 70 chars, a question or contrast, no hashtags",
 "description": "2 short sentences (+ the assumption if there are numbers)",
 "tags": ["8-12 lowercase tags"]
}
The video is a picture metaphor drawn with two stick figures, one object each: STORY
Write the lines so they fit this picture: line 2 tells what #1 does (looks great early), line 3 what #2 does (looks slow or boring),
line 4 the twist ("But in month 7, something flips."), line 5 what happens in the picture after the twist, line 6 the reveal, line 7 "Which one are you? Comment one, or two."
"thing" labels appear inside the picture, so they must match the object (e.g. for a candle: BURNED OUT / STEADY LIGHT)."""

def _words(s): return len(re.findall(r"[\w'$%]+", s or ''))

def problems(ep, tpl):
    p = []
    try:
        if ep.get('template') != tpl: p.append(f'template must be "{tpl}"')
        lines = ep.get('lines') or []
        if len(lines) != 7: p.append('"lines" must have exactly 7 strings')
        wc = sum(_words(l) for l in lines)
        if not 45 <= wc <= 85: p.append(f'lines total {wc} words; need 55-75')
        if len(ep.get('banners') or []) != 7: p.append('"banners" must have exactly 7 strings')
        for b in ep.get('banners') or []:
            if len(b) > 34: p.append(f'banner too long: {b}')
        if tpl != 'stairs' and (str(ep.get('unit', '')).upper() != 'MONTH' or int(ep.get('steps', 0)) != 12): p.append('one year only: "unit" must be "MONTH" and "steps" 12')
        if re.search(r'\b(10|ten)\s+years?\b|decade', json.dumps(ep).lower()): p.append('never mention 10 years or decades; the story is ONE year')
        for k, n in (('title', 22), ('question', 32), ('yt_title', 72)):
            if not ep.get(k) or len(ep[k]) > n: p.append(f'"{k}" missing or longer than {n}')
        if tpl in propmod.PROPS:
            for side in ('a', 'b'):
                s = ep.get(side) or {}
                if not s.get('label') or len(s['label']) > 13: p.append(f'{side}.label missing or longer than 12')
                if not s.get('thing') or len(s['thing']) > 19: p.append(f'{side}.thing missing or longer than 18')
                if not s.get('result') or len(s['result']) > 15: p.append(f'{side}.result missing or longer than 14')
            if (ep.get('a') or {}).get('wins') is not False or (ep.get('b') or {}).get('wins') is not True: p.append('a.wins must be false and b.wins true')
            st = int(ep.get('steps', 0)); tw = int(ep.get('twist_at', 0))
            if not 4 <= st <= 14: p.append('steps must be 6-12')
            if not 2 <= tw < st: p.append('twist_at must be between 2 and steps-1')
        elif tpl == 'valley':
            for side, n in (('a', 12), ('b', 12)):
                s = ep.get(side) or {}
                if not s.get('label') or len(s['label']) > n + 1: p.append(f'{side}.label missing or longer than {n}')
                if not s.get('pit') or len(s['pit']) > 22: p.append(f'{side}.pit missing or longer than 20')
                if not s.get('result') or len(s['result']) > 16: p.append(f'{side}.result missing or longer than 14')
            if (ep.get('a') or {}).get('wins') is not False or (ep.get('b') or {}).get('wins') is not True: p.append('a.wins must be false and b.wins true')
            st = int(ep.get('steps', 0)); tw = int(ep.get('twist_at', 0))
            if not 4 <= st <= 14: p.append('steps must be 6-12')
            if not 2 <= tw < st: p.append('twist_at must be between 2 and steps-1')
        elif tpl == 'race':
            for side in ('a', 'b'):
                s = ep.get(side) or {}
                if s.get('cargo') not in CARGO: p.append(f'{side}.cargo must be one of {list(CARGO)}')
                if not s.get('label') or len(s['label']) > 10: p.append(f'{side}.label missing or longer than 9')
                if not s.get('result') or len(s['result']) > 11: p.append(f'{side}.result missing or longer than 10')
            if not (ep.get('a') or {}).get('stops'): p.append('a.stops missing')
            if not (ep.get('a') or {}).get('drag') or len(ep['a']['drag']) > 8: p.append('a.drag missing or longer than 8')
            if (ep.get('a') or {}).get('wins') is not False or (ep.get('b') or {}).get('wins') is not True: p.append('a.wins must be false and b.wins true')
            st = int(ep.get('steps', 0)); tw = int(ep.get('twist_at', 0))
            if not 4 <= st <= 14: p.append('steps must be 6-12')
            if not 2 <= tw < st: p.append('twist_at must be between 2 and steps-1')
        elif tpl == 'split':
            for side in ('a', 'b'):
                s = ep.get(side) or {}
                if s.get('activity') not in ACTS: p.append(f'{side}.activity must be one of {list(ACTS)}')
                if not s.get('label') or len(s['label']) > 12: p.append(f'{side}.label missing or too long')
                if not s.get('result') or len(s['result']) > 11: p.append(f'{side}.result missing or longer than 10')
            if (ep.get('a') or {}).get('wins') is not False or (ep.get('b') or {}).get('wins') is not True: p.append('a.wins must be false and b.wins true')
            st = int(ep.get('steps', 0)); tw = int(ep.get('twist_at', 0))
            if not 4 <= st <= 14: p.append('steps must be 6-12')
            if not 2 <= tw < st: p.append('twist_at must be between 2 and steps-1')
        else:
            figs = (ep.get('stairs') or {}).get('figures') or []
            if not 2 <= len(figs) <= 3: p.append('stairs.figures must have 2 or 3 figures')
            if sum(f.get('behavior') == 'steady' for f in figs) != 1: p.append('exactly one figure must be "steady"')
            for f in figs:
                if f.get('behavior') not in BEHAVIORS: p.append(f"behavior must be one of {list(BEHAVIORS)}")
                if len(f.get('label', '')) > 12: p.append('figure label too long')
    except Exception as e:
        p.append(f'bad structure: {e}')
    return p

def write(topic, kind, template, notes=None, previous=None):
    nt = ''
    if notes: nt = f"Owner's change request (follow it): {notes}\nPrevious version: {json.dumps(previous, ensure_ascii=False)[:2500] if previous else ''}\n"
    if template in propmod.PROPS: fmt = FORMAT_PROP.replace('TPL', template).replace('STORY', propmod.PROP_STORY[template])
    else: fmt = {'split': FORMAT_SPLIT, 'race': FORMAT_RACE, 'valley': FORMAT_VALLEY}.get(template, FORMAT_STAIRS)
    base = RULES.format(topic=topic, kind=kind, notes=nt) + '\n' + fmt
    fix = []
    for attempt in range(3):
        prompt = base + ("\n\nYour last answer had these problems, fix them all:\n- " + '\n- '.join(fix) if fix else '')
        try:
            txt, model = gemini.generate(prompt, json_out=True, temperature=0.85)
            ep = gemini.parse_json(txt)
        except gemini.QuotaExhausted: raise
        except Exception as e: fix = [f'answer was not valid JSON ({str(e)[:80]})']; continue
        fix = problems(ep, template)
        if not fix:
            ep['topic'] = topic; ep['kind'] = kind
            for b in ('banners',): ep[b] = [x.upper() for x in ep[b]]
            return ep, model
    raise ValueError('episode failed checks: ' + '; '.join(fix))

def topic_ideas(kind, avoid, n=6):
    txt, _ = gemini.generate(
        f"Give {n} new episode ideas for ONE YEAR CLUB (stick-figure Shorts comparing two choices over ONE year, with a twist and a reveal; the difference must be clear after 12 months). Kind: {kind}.\n"
        "Each idea is one short line like 'Same salary: spend vs invest'. Family-friendly, no brands, no politics.\n"
        f"Do NOT repeat these: {json.dumps(avoid[-80:])}\nReturn ONLY a JSON array of strings.", json_out=True, temperature=1.0)
    return [str(x) for x in gemini.parse_json(txt)][:n]

def as_text(ep):
    out = [ep.get('yt_title', ''), '']
    if ep.get('template') in propmod.PROPS:
        a, b = ep['a'], ep['b']
        out.append(f"{ep['template'].upper()}: #1 {a['label']} ({a.get('thing')}) -> {a.get('result')}   |   #2 {b['label']} ({b.get('thing')}) -> {b.get('result')}")
        out.append(f"{ep.get('steps')} {ep.get('unit', 'MONTH').lower()}s, twist at {ep.get('twist_at')}" + (f" · {ep['note']}" if ep.get('note') else ''))
    elif ep.get('template') == 'valley':
        a, b = ep['a'], ep['b']
        out.append(f"#1 {a['label']} -> falls into {a.get('pit')} ({a.get('result')})   |   #2 {b['label']} -> walks through {b.get('pit')} ({b.get('result')})")
        out.append(f"{ep.get('steps')} {ep.get('unit', 'MONTH').lower()}s, twist at {ep.get('twist_at')}")
    elif ep.get('template') == 'race':
        a, b = ep['a'], ep['b']
        out.append(f"#1 {a['label']} ({a.get('cargo')}, stops: {', '.join(a.get('stops') or [])}, drags {a.get('drag')}) -> {a['result']}   |   #2 {b['label']} ({b.get('cargo')}, {b.get('boost')}) -> {b['result']}")
        out.append(f"{ep.get('steps')} {ep.get('unit', 'MONTH').lower()}s, twist at {ep.get('twist_at')}" + (f" · {ep['note']}" if ep.get('note') else ''))
    elif ep.get('template') == 'split':
        out.append(f"#1 {ep['a']['label']} ({ep['a']['activity']}) -> {ep['a']['result']}   |   #2 {ep['b']['label']} ({ep['b']['activity']}) -> {ep['b']['result']}")
        out.append(f"{ep.get('steps')} {ep.get('unit', 'MONTH').lower()}s, twist at {ep.get('twist_at')}" + (f" · {ep['note']}" if ep.get('note') else ''))
    else:
        out.append(' · '.join(f"{f['label']} ({f['behavior']})" for f in ep['stairs']['figures']))
    out.append('')
    out += [f'{i + 1}. {l}' for i, l in enumerate(ep['lines'])]
    return '\n'.join(out)
