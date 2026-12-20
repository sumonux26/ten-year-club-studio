"""Ten Year Club studio: topic -> scene plan + narration (Gemini) -> two videos (voice / no voice) -> owner approves in Telegram -> posted at the next slot
(YouTube gets the voice version, Facebook the silent one). Runs on GitHub Actions; every run moves the work forward, saves state/ and exits."""
import datetime as dt, json, os, random, re, shutil, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gemini, writer, voice, engine, telegram as tg, publish, tiktok, props

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
STATE = os.path.join(ROOT, 'state', 'state.json')
WORK = os.path.join(ROOT, 'work')
CFG = json.load(open(os.path.join(ROOT, 'config.json')))
TOPICS = json.load(open(os.path.join(ROOT, 'topics.json')))
SCENES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scenes')

def pick_scene(st):
    """every video is one hand-built scene (studio/scenes/*.py); each scene is used once, never again"""
    used = set(st.setdefault('scenes_used', []))
    left = [s for s in json.load(open(os.path.join(SCENES, 'order.json'))) if s not in used]
    return left[0] if left else None

def publish_hold_days(): return int(os.environ.get('FB_HOLD_DAYS', '10'))

def fb_resched_drafts(st):
    """one time: Facebook drafts made before the 10-day rule become scheduled posts, 3 hours apart"""
    if not DRAFT or st.get('fb_resched_done'): return
    old = [p for p in st.get('posted', []) if p.get('facebook') and p.get('at', '') >= '2026-12-19T11:05']
    base = int(now().timestamp()) + publish_hold_days() * 86400; ok, bad = [], []
    for k, p in enumerate(old):
        err = publish.fb_schedule(p['facebook'], base + k * 3 * 3600)
        (bad if err else ok).append(p.get('title', '')[:45] + (f' -> {err[:120]}' if err else ''))
    st['fb_resched_done'] = True
    if old: say(st, f"📅 Facebook drafts -> scheduled ({len(ok)}/{len(old)}), from " + dt.datetime.utcfromtimestamp(base).strftime('%d %b') + ", 3h apart. App: Content → Reels → Scheduled → Publish now" + ('\n⚠️ failed:\n' + '\n'.join(bad) if bad else ''))

def now(): return dt.datetime.now(dt.timezone.utc)
DRAFT = CFG.get('post_mode', 'draft') == 'draft'   # draft: every finished video goes straight to YouTube (private), Facebook (draft) and TikTok (inbox); the owner publishes by hand
def bd_day(iso): return (dt.datetime.fromisoformat(iso) + dt.timedelta(hours=6)).date()
def made_today(st): return sum(1 for v in st['items'].values() if v.get('created') and v['stage'] != 'dropped' and bd_day(v['created']) == (now() + dt.timedelta(hours=6)).date())
def log(*a): print(now().strftime('%H:%M:%S'), *a, flush=True)

def load():
    if os.path.exists(STATE): return json.load(open(STATE))
    return {'tg_chat': None, 'tg_offset': 0, 'items': {}, 'used_topics': [], 'posted': [], 'paused': False, 'turn': 0}

def save(st):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(st, open(STATE, 'w'), indent=1, ensure_ascii=False)

def say(st, text, rows=None):
    if st.get('tg_chat'):
        try: return tg.send_long(st['tg_chat'], text, rows)
        except Exception as e: log('telegram send failed:', str(e)[:200])

ACTIVE = ('need_script', 'make')
WAITING = ('preview', 'approved')
OPEN = ACTIVE + WAITING

def current_slot():
    n = now(); span = CFG.get('slot_hours', 4)
    for h in sorted(CFG['slots_utc'], reverse=True):
        start = n.replace(hour=h, minute=0, second=0, microsecond=0)
        if start > n: start -= dt.timedelta(days=1)
        if n - start < dt.timedelta(hours=span): return start.strftime('%Y-%m-%dT%H')
    return None

def next_slot_text():
    n = now(); best = None
    for h in CFG['slots_utc']:
        t = n.replace(hour=h, minute=0, second=0, microsecond=0)
        if t <= n: t += dt.timedelta(days=1)
        best = t if best is None or t < best else best
    return (best + dt.timedelta(hours=6)).strftime('%-I:%M %p') + ' Bangladesh time'

def open_items(st, stages=OPEN):
    return sorted([k for k, v in st['items'].items() if v['stage'] in stages])

def due_new_item(st):
    if st['paused'] or open_items(st, ACTIVE): return False
    if DRAFT: return not open_items(st) and made_today(st) < CFG.get('per_day', len(CFG['slots_utc']))
    return len(open_items(st)) < CFG.get('queue', 3)

# ------------------------------------------------------------------ patterns: one object scene per video, never the same pattern twice
ACCENTS = [(0.35, 0.9, 1.0), (0.93, 0.7, 0.29), (0.45, 1.0, 0.55), (1.0, 0.45, 0.65), (1.0, 0.6, 0.25), (0.7, 0.6, 1.0)]
def pick_pattern(st):
    """-> ('prop|layout|world', look) never used before; the same object only comes back after all others were shown"""
    used = st.setdefault('patterns_used', [])
    for old in ('split', 'stairs', 'race', 'valley'):          # the first four patterns are spent
        if old not in used: used.insert(0, old)
    done = set(used)
    cands = [f'{p}|{l}|{w}' for p in props.PROPS for l in props.LAYOUTS for w in props.WORLDS if f'{p}|{l}|{w}' not in done]
    if not cands: return None, {}
    shown = [u.split('|')[0] for u in used if '|' in u]
    recent = shown[-(len(props.PROPS) - 3):]
    pool = [x for x in cands if x.split('|')[0] not in recent] or cands
    left = {}
    for x in pool: left.setdefault(x.split('|')[0], []).append(x)
    pat = random.choice(left[random.choice(sorted(left))])
    last = st.get('last_look') or {}
    def fresh(key, opts): return random.choice([o for o in opts if o != last.get(key)] or list(opts))
    look = dict(layout=pat.split('|')[1], world=pat.split('|')[2], fig=fresh('fig', props.LOOKS), header=fresh('header', ('classic', 'left', 'box', 'stack')),
                ticker=fresh('ticker', ('bar', 'dots', 'big')), accent=fresh('accent', ACCENTS), music=fresh('music', (0, 1, 2, 3)))
    st['last_look'] = look
    return pat, look

def pick_topic(st, user_topic=None):
    sc = pick_scene(st)
    if sc is None:
        if not st.get('scenes_out_warned'): st['scenes_out_warned'] = True; say(st, '⚠️ All scenes are used. New scenes are needed before the next video.')
        return None
    iid = now().strftime('%Y%m%d%H%M%S')
    st['items'][iid] = {'stage': 'make', 'topic': f'scene: {sc}', 'kind': 'scene', 'template': 'scene', 'scene': sc, 'created': now().isoformat()}
    st['scenes_used'].append(sc)
    log('new scene:', sc)
    return iid

def pick_topic_old(st, user_topic=None):
    if user_topic:
        low = user_topic.lower()
        tpl = 'stairs' if re.search(r'\bvs\b.*\bvs\b|mindset|discipline|talent|ego|fear|comfort', low) and not re.search(r'\$|money|salary|pay', low) else 'split'
        kind = 'mindset' if tpl == 'stairs' else ('money' if re.search(r'\$|money|salary|pay|spend|save|invest|debt|rent|car', low) else 'habit')
        topic, tid = user_topic, 'u-' + re.sub(r'\W+', '-', low)[:40]
    else:
        rot = CFG['rotation']; kind = rot[st.get('turn', 0) % len(rot)]; st['turn'] = st.get('turn', 0) + 1
        used = set(st['used_topics'])
        pool = [t for t in TOPICS if t['kind'] == kind and t['id'] not in used]
        if pool: pick = random.choice(pool); topic, tid, tpl = pick['topic'], pick['id'], pick['template']
        else:
            done = [t['topic'] for t in TOPICS] + [p['topic'] for p in st['posted']]
            try: ideas = writer.topic_ideas(kind, done)
            except gemini.QuotaExhausted: log('gemini quota: topic later'); st['turn'] -= 1; return
            ideas = [i for i in ideas if i not in done]
            if not ideas: return
            topic = ideas[0]; tid = 'g-' + re.sub(r'\W+', '-', topic.lower())[:40]; tpl = 'stairs' if kind == 'mindset' else 'split'
    pat, look = pick_pattern(st)
    if pat: tpl = pat.split('|')[0]
    else:
        look = {}
        if not st.get('patterns_out_warned'): st['patterns_out_warned'] = True; say(st, '⚠️ All patterns are used up. New ones are needed, or old ones will repeat.')
    iid = now().strftime('%Y%m%d%H%M%S')
    st['items'][iid] = {'stage': 'need_script', 'topic': topic, 'kind': kind, 'template': tpl, 'created': now().isoformat(), 'pattern': pat, 'look': look}
    if pat: st['patterns_used'].append(pat)
    st['used_topics'].append(tid)
    log('new topic:', kind, pat or tpl, '|', topic)
    return iid

def make_script(st, iid, notes=None):
    it = st['items'][iid]
    try: ep, model = writer.write(it['topic'], it['kind'], it['template'], notes=notes, previous=it.get('script'))
    except gemini.QuotaExhausted as e: log('gemini quota: script later |', str(e)[:300]); return
    except Exception as e:
        log('script failed:', str(e)[:300]); it['script_fail'] = it.get('script_fail', 0) + 1
        if it['script_fail'] >= 3: it['stage'] = 'dropped'; say(st, f"⚠️ Couldn't write a good plan for \"{it['topic']}\". Skipped it.")
        return
    if it.get('look'): ep['look'] = it['look']
    it.update(script=ep, stage='make', script_model=model)
    shutil.rmtree(os.path.join(WORK, iid), ignore_errors=True)

UPL = publish
# ------------------------------------------------------------------ YouTube thumbnails: set a while after upload (a Short takes it only once YouTube has processed it)
def queue_thumb(st, iid, vid, thumb, title=''):
    if not (vid and thumb and os.path.exists(thumb)): return
    jpg = os.path.splitext(thumb)[0] + '_yt.jpg'
    try:
        __import__('subprocess').run(['ffmpeg', '-v', 'error', '-y', '-i', thumb, '-q:v', '2', jpg], check=True)
        url = UPL.public_url(jpg, f'th_{iid}.jpg')
    except Exception as e: log('thumbnail store failed:', str(e)[:200]); return
    st.setdefault('thumb_todo', []).append({'vid': vid, 'url': url, 'at': now().isoformat(), 'tries': 0, 'title': title[:60]})

def do_thumbs(st):
    if not st.get('thumb_todo') or not UPL.yt_enabled(): return
    left = []
    for t in st['thumb_todo']:
        if (now() - dt.datetime.fromisoformat(t['at'])).total_seconds() < 15 * 60: left.append(t); continue
        err = ''
        try:
            r = UPL.requests.get(t['url'], timeout=60)
            if r.status_code != 200: err = f'thumbnail file {r.status_code}'
            else:
                os.makedirs(WORK, exist_ok=True); p = os.path.join(WORK, f"th_{t['vid']}.jpg"); open(p, 'wb').write(r.content)
                err = UPL.yt_set_thumb(t['vid'], p)
        except Exception as e: err = str(e)[:300]
        if not err: log('thumbnail set', t['vid']); continue
        t['tries'] += 1; t['err'] = err; t['at'] = now().isoformat(); log('thumbnail failed', t['vid'], err)
        if t['tries'] >= 5: say(st, f"⚠️ YouTube thumbnail not set: {t.get('title', '')}\n{err[:300]}"); continue
        left.append(t)
    st['thumb_todo'] = left

def cover_file(it):
    """the cover made with the video; the runner's disk is new each run, so draw it again (same look) if it is gone"""
    th = it.get('thumb')
    if it.get('scene') and (not th or not os.path.exists(th)):
        try:
            if SCENES not in sys.path: sys.path.insert(0, SCENES)
            import sk
            th = th or os.path.join(WORK, it['scene'] + '_cover.png'); os.makedirs(os.path.dirname(th), exist_ok=True)
            look = it.get('thumb_look') or 'frame'; sk.COVERS[look](sk.load(it['scene']), th); it['thumb_look'] = look
        except Exception as e: log('cover redraw failed:', str(e)[:200])
    return th

def make_scene(st, iid):
    it = st['items'][iid]; d = os.path.join(WORK, iid); os.makedirs(d, exist_ok=True)
    if SCENES not in sys.path: sys.path.insert(0, SCENES)
    import sk
    meta = sk.load(it['scene']).META
    it['topic'] = meta['topic']; it['script'] = {'yt_title': meta['yt_title'], 'description': meta['description'], 'tags': meta['tags'], 'lines': []}
    log('render scene', it['scene']); res = None
    for attempt in range(2):
        try: res = sk.render(it['scene'], d); break
        except Exception as e: log('render failed:', str(e)[:300])
    if res is None:
        it['render_fail'] = it.get('render_fail', 0) + 1
        if it['render_fail'] >= 3: it['stage'] = 'dropped'; say(st, f"⚠️ Scene {it['scene']} would not render. Skipped it.")
        return
    it.update(stage='preview', video=res['voice'], video_clean=res['clean'], thumb=res.get('thumb'), duration=round(res['seconds'], 1))
    recent = [v.get('thumb_look') for _, v in sorted(st['items'].items()) if v.get('thumb_look') and v is not it][-2:]
    try: th = os.path.join(d, 'cover.png'); it['thumb_look'] = sk.thumbnail(it['scene'], th, recent); it['thumb'] = th   # a different look from the last two covers
    except Exception as e: log('cover failed, plain frame instead:', str(e)[:200])
    try: it['video_url'] = publish.public_url(res['voice'], f'tl_{iid}_v.mp4'); it['clean_url'] = it['video_url']
    except Exception as e: log('could not store video:', str(e)[:200])
    if DRAFT: it['stage'] = 'approved'; return
    cap = f"🎬 {meta['yt_title']}  ({int(res['seconds'])}s)\nPost it? It goes out at the next free slot."
    rows = [[('🚀 Post', f'post:{iid}'), ('🗑 Drop', f'drop:{iid}')]]
    try: it['tg_msg'] = (tg.send_video(st['tg_chat'], res['voice'], cap, rows) or {}).get('message_id')
    except Exception as e: log('preview send failed:', str(e)[:200]); say(st, cap, rows)

def make_video(st, iid):
    it = st['items'][iid]
    if it.get('scene'): return make_scene(st, iid)
    ep = it['script']
    d = os.path.join(WORK, iid); os.makedirs(d, exist_ok=True)
    ep_path = os.path.join(d, 'ep.json'); json.dump(ep, open(ep_path, 'w'), indent=1, ensure_ascii=False)
    vo = os.path.join(d, 'vo')
    log('voice'); speech = voice.synth(ep['lines'], vo, CFG.get('voice'), speed=CFG.get('voice_speed', 0.96))
    if speech > CFG.get('max_speech', 26): voice.synth(ep['lines'], vo, CFG.get('voice'), speed=min(1.12, 0.96 * speech / CFG.get('max_speech', 26)))
    log('render'); res = None
    for attempt in range(2):
        try: res = engine.render(ep_path, vo, d); break
        except Exception as e: log('render failed:', str(e)[:300])
    if res is None:
        it['render_fail'] = it.get('render_fail', 0) + 1
        if it['render_fail'] >= 2: it['stage'] = 'need_script'; it.pop('script', None)
        return
    it.update(stage='preview', video=res['voice'], video_clean=res['clean'], duration=round(res['seconds'], 1))
    try:
        it['video_url'] = publish.public_url(res['voice'], f'tl_{iid}_v.mp4'); it['clean_url'] = publish.public_url(res['clean'], f'tl_{iid}_c.mp4')
    except Exception as e: log('could not store video:', str(e)[:200])
    if DRAFT: it['stage'] = 'approved'; return
    say(st, '📝 Plan (check it):\n\n' + writer.as_text(ep))
    cap = f"🎬 {ep.get('yt_title', it['topic'])}  ({int(res['seconds'])}s · {it['kind']})\nWith voice -> YouTube. Silent version -> Facebook" + (f": {it['clean_url']}" if it.get('clean_url') else '') + "\nPost it? It goes out at the next free slot."
    rows = [[('🚀 Post', f'post:{iid}'), ('✏️ Change', f'fix:{iid}')], [('🗑 Drop', f'drop:{iid}')]]
    try: it['tg_msg'] = (tg.send_video(st['tg_chat'], res['voice'], cap, rows) or {}).get('message_id')
    except Exception as e:
        log('preview send failed:', str(e)[:200]); say(st, cap + (f"\n{it['video_url']}" if it.get('video_url') else ''), rows)

def fetch(path, url):
    if not os.path.exists(path) and url:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        r = publish.requests.get(url, timeout=(30, 600))
        if r.status_code == 200: open(path, 'wb').write(r.content)
    return os.path.exists(path)

def publish_item(st, iid):
    it = st['items'][iid]; ep = it['script']; res = it.setdefault('posted', {})
    ok_v = fetch(it['video'], it.get('video_url')); ok_c = fetch(it.get('video_clean', ''), it.get('clean_url')) if it.get('video_clean') else False
    if not ok_v: log('video file missing, re-render'); it['stage'] = 'make'; return
    dur, nf = engine.probe(it['video'])
    if dur < 10: log('stored video looks cut off, re-render'); it['stage'] = 'make'; return
    title = ep.get('yt_title', it['topic'])[:88] + ' #shorts'
    desc = ep.get('description', '') + '\n\n#oneyearclub #money #mindset #habits #shorts'
    if publish.yt_enabled() and 'youtube' not in res:
        try: res['youtube'] = publish.yt_upload(it['video'], title, desc, ep.get('tags', []), privacy='private' if DRAFT else 'public'); log('youtube', res['youtube']); queue_thumb(st, iid, res['youtube'], cover_file(it), ep.get('yt_title', ''))
        except Exception as e: log('youtube failed:', str(e)[:300])
    if publish.fb_enabled() and 'facebook' not in res:
        try: res['facebook'] = publish.fb_reel(it['video_clean'] if ok_c else it['video'], ep.get('yt_title', '') + '\n\n' + desc, memo=it, draft=DRAFT); log('facebook', res['facebook'])
        except Exception as e: log('facebook failed:', str(e)[:300]); it['last_error'] = 'facebook: ' + str(e)[:300]
    if tiktok.connected(st) and 'tiktok' not in res and it.get('tt_tries', 0) < 2:
        try: res['tiktok'] = tiktok.upload_draft(st, it['video']); log('tiktok draft', res['tiktok'])
        except Exception as e: it['tt_tries'] = it.get('tt_tries', 0) + 1; log('tiktok failed:', str(e)[:300]); it['last_error'] = 'tiktok: ' + str(e)[:300]
    wanted = [k for k, ok in (('youtube', publish.yt_enabled()), ('facebook', publish.fb_enabled())) if ok]
    if wanted and (all(k in res for k in wanted) or it.get('post_tries', 0) >= 2):
        it['stage'] = 'done'; st['last_post_at'] = now().isoformat()
        if it.get('tg_msg'): tg.mark(st['tg_chat'], it.get('tg_msg'), '📥 In drafts' if DRAFT else '✅ Posted')
        st['posted'].append({'id': iid, 'topic': it['topic'], 'kind': it['kind'], 'title': ep.get('yt_title', ''), 'at': now().isoformat(), **res})
        if DRAFT:
            links = [f"YouTube (private): https://studio.youtube.com/video/{res['youtube']}/edit"] if 'youtube' in res else []
            if 'facebook' in res: links.append('Facebook: scheduled ' + (dt.datetime.utcnow() + dt.timedelta(days=publish_hold_days())).strftime('%d %b') + ' (app: Content → Reels → Scheduled → Publish now)')
            if 'tiktok' in res:
                tags = ' '.join('#' + re.sub(r'\W+', '', t.lower()) for t in (ep.get('tags') or [])[:5] if re.sub(r'\W+', '', t))
                links.append('TikTok: draft in your TikTok inbox. Caption to paste:\n\n' + ep.get('yt_title', it['topic']) + ' Comment 1 or 2 👇\n\n#oneyearclub ' + tags + ' #fyp')
        else:
            links = [f"YouTube: https://youtu.be/{res['youtube']}"] if 'youtube' in res else []
            if 'facebook' in res: links.append('Facebook ✅')
            if 'tiktok' in res: links.append('TikTok: draft is in your TikTok inbox, open the app and post it 📲')
        miss = [k for k in wanted if k not in res]
        say(st, (f"📥 Draft ready: {ep.get('yt_title', it['topic'])} ({int(it.get('duration', 0))}s)\n" if DRAFT else f"✅ Posted: {ep.get('yt_title', it['topic'])}\n") + '\n'.join(links) + (f"\n⚠️ Not posted on: {', '.join(miss)}\n{it.get('last_error', '')}" if miss else ''))
        shutil.rmtree(os.path.join(WORK, iid), ignore_errors=True)
    elif not wanted:
        log('no accounts connected yet: video stays approved')
    else:
        it['post_tries'] = it.get('post_tries', 0) + 1

HELP = ("Commands:\n/status - what is in the queue\n/next - make a new video now\n/topic <idea> - your own idea, e.g. /topic Same salary: car loan vs used car\n"
        "/postnow - post the next approved video right now\n/pause, /resume\n/tiktok - connect TikTok (videos go to your TikTok inbox as drafts)\nTo change a video: press ✏️ Change under it, then write what to change.")

def handle(st, ev):
    if st.get('tg_chat') is None:
        if ev['kind'] == 'text' and ev['text'].strip().startswith('/start'):
            st['tg_chat'] = ev['chat']; save(st)
            say(st, "👋 One Year Club studio connected. Every finished video comes here for your OK.\n" + HELP)
        return
    if ev['chat'] != st['tg_chat']: return
    if ev['kind'] == 'button':
        try: tg.answer(ev['cb'])
        except Exception as e: log('answer failed (old tap, fine):', str(e)[:120])
        parts = ev['data'].split(':'); act, iid = parts[0], parts[1] if len(parts) > 1 else None
        it = st['items'].get(iid)
        if not it or it['stage'] in ('done', 'dropped'): return
        if act == 'post' and it['stage'] in ('approved', 'publish'):
            tg.mark(st['tg_chat'], ev.get('msg'), '✅ Approved'); return
        if act == 'post' and it['stage'] == 'preview':
            it['stage'] = 'approved'; it['approved_at'] = now().isoformat()
            it['tg_msg'] = ev.get('msg') or it.get('tg_msg'); tg.mark(st['tg_chat'], ev.get('msg'), '✅ Approved')
            ahead = len(open_items(st, ('approved',))) - 1
            say(st, f"👍 Approved: {it['script'].get('yt_title', it['topic'])}\n⏰ Goes out at {next_slot_text()}" + (f" (after {ahead} other)" if ahead > 0 else '') + '.')
        elif act == 'fix':
            for v in st['items'].values(): v.pop('await_notes', None)
            tg.mark(st['tg_chat'], ev.get('msg'), '✏️ Waiting for your changes…')
            it['await_notes'] = True; say(st, f"✏️ What should change in \"{it.get('topic')}\"? Reply with a message.")
        elif act == 'drop':
            tg.mark(st['tg_chat'], ev.get('msg'), '🗑 Dropped')
            it['stage'] = 'dropped'; say(st, '🗑 Dropped. I will make another one.')
    else:
        txt = ev['text'].strip()
        if txt.startswith('/status'):
            rows = [f"• {v.get('topic', '?')[:60]} - {v['stage']}" for k, v in sorted(st['items'].items()) if v['stage'] in OPEN]
            say(st, f"Paused: {st['paused']}\nPosted so far: {len(st['posted'])}\nNext slot: {next_slot_text()}\nQueue:\n" + ('\n'.join(rows) or '(empty)'))
        elif txt.startswith('/postnow'): st['post_now'] = True; say(st, '🚀 Posting the next approved video now…')
        elif txt.startswith('/pause'): st['paused'] = True; say(st, '⏸ Paused. Nothing new will be made or posted.')
        elif txt.startswith('/resume'): st['paused'] = False; say(st, '▶️ Resumed.')
        elif txt.startswith('/next'):
            iid = pick_topic(st)
            if iid: say(st, f"✍️ Making a new video: {st['items'][iid]['topic']}")
        elif txt.startswith('/topic'):
            t = txt[len('/topic'):].strip()
            iid = pick_topic(st)
            if iid: say(st, f"✍️ Videos now come from the scene list (each one a new world). Making the next one: {st['items'][iid]['scene']}")
        elif txt.startswith('/help') or txt.startswith('/start'): say(st, HELP)
        elif txt.startswith('/tiktok') and 'code=' not in txt:
            if not tiktok.enabled(): say(st, 'TikTok is not set up yet (TT_CLIENT_SECRET secret missing).')
            else: say(st, "📲 Connect TikTok:\n1) Open this link while logged in to the One Year Club TikTok account, press Allow.\n2) You land on a GitHub page. Copy that page's full address and send it here.\n\n" + tiktok.auth_link(st))
        elif ('code=' in txt or 'ten-year-club-studio' in txt or 'tiktok' in txt.lower()) and st.get('tt_state') is not None:
            if 'code=' not in txt:
                say(st, "⚠️ That address has no TikTok code in it (it should contain '?code=...'). Open the /tiktok link again, press Allow/Continue, then copy the full address of the GitHub page you land on.")
            else:
                try: name = tiktok.connect(st, txt); say(st, f"✅ TikTok connected: {name}. Every posted video will also go to your TikTok inbox as a draft.")
                except Exception as e: log('tiktok connect failed:', str(e)[:300]); say(st, f"⚠️ TikTok connect failed: {str(e)[:200]}\nSend /tiktok to try again.")
        else:
            tgt = [k for k, v in st['items'].items() if v.get('await_notes') and v['stage'] in OPEN] or open_items(st, ('preview',))[-1:]
            if tgt:
                it = st['items'][tgt[0]]; it.update(stage='need_script', notes=txt); it.pop('await_notes', None)
                say(st, f"✍️ Remaking \"{it.get('topic')}\" with your notes …")
            else: say(st, HELP)

def main():
    st = load()
    if tg.enabled():
        try:
            evs, st['tg_offset'] = tg.updates(st.get('tg_offset', 0))
            for ev in evs:
                try: handle(st, ev)
                except Exception as e: log('could not handle', ev.get('kind'), str(e)[:200])
            save(st)
        except Exception as e: log('telegram read failed:', str(e)[:200])
    if not st.get('tg_chat'):
        log('waiting for the owner to send /start in Telegram'); save(st); return
    try:
        if not st['paused']: do_thumbs(st); save(st)
        if not st['paused'] and DRAFT:
            fb_resched_drafts(st); save(st)
            for iid in open_items(st, ('preview', 'approved'))[:1]: publish_item(st, iid); save(st)
        if not st['paused']:
            slot = current_slot(); ready = open_items(st, ('approved',))
            if not DRAFT and slot and ready and slot not in st.setdefault('slots_done', []):
                iid = ready[0]; publish_item(st, iid)
                if st['items'][iid]['stage'] == 'done': st['slots_done'] = (st['slots_done'] + [slot])[-20:]
                save(st)
            if st.pop('post_now', False):
                ready = open_items(st, ('approved',))
                if ready: publish_item(st, ready[0]); save(st)
                else: say(st, 'Nothing approved yet. Press 🚀 Post under a video first.')
            if due_new_item(st): pick_topic(st); save(st)
            for iid in open_items(st, ACTIVE)[:1]:
                it = st['items'][iid]
                if it['stage'] == 'need_script': make_script(st, iid, it.pop('notes', None)); save(st)
                if it['stage'] == 'make': make_video(st, iid); save(st)
    except Exception:
        log('error:\n' + traceback.format_exc()[-1500:])
        say(st, '⚠️ Studio error, will retry next run:\n' + traceback.format_exc()[-600:])
    save(st)

if __name__ == '__main__':
    main()
