"""TikTok: send finished videos to the owner's TikTok inbox as drafts (Content Posting API, 'Upload to TikTok').
The owner opens TikTok, adds a sound if wanted, and posts. No audit needed for drafts.

Setup (once): config.json "tiktok_client_key", GitHub secret TT_CLIENT_SECRET.
In Telegram: /tiktok -> tap the link, allow, then paste the page address you land on back into the chat.
The refresh token is kept in state.json encrypted with a key derived from TT_CLIENT_SECRET (the repo is public)."""
import base64, hashlib, hmac, json, os, re, secrets, time, urllib.parse
import requests

API = 'https://open.tiktokapis.com'
REDIRECT = 'https://github.com/sumonux26/ten-year-club-studio'
CFG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'config.json')))

def client_key(): return CFG.get('tiktok_client_key') or os.environ.get('TT_CLIENT_KEY', '')
def secret(): return os.environ.get('TT_CLIENT_SECRET', '').strip()
def enabled(): return bool(client_key() and secret())
def connected(st): return enabled() and bool(st.get('tt_rt'))

# ---------------- small authenticated encryption (stdlib only)
def _keys():
    k = hashlib.sha256(('tyc-tiktok|' + secret()).encode()).digest()
    return hashlib.sha256(k + b'enc').digest(), hashlib.sha256(k + b'mac').digest()
def _stream(key, nonce, n):
    out = b''; i = 0
    while len(out) < n: out += hashlib.sha256(key + nonce + i.to_bytes(4, 'big')).digest(); i += 1
    return out[:n]
def seal(text):
    ek, mk = _keys(); nonce = secrets.token_bytes(16); data = text.encode()
    ct = bytes(a ^ b for a, b in zip(data, _stream(ek, nonce, len(data))))
    tag = hmac.new(mk, nonce + ct, hashlib.sha256).digest()
    return base64.urlsafe_b64encode(nonce + tag + ct).decode()
def unseal(blob):
    ek, mk = _keys(); raw = base64.urlsafe_b64decode(blob.encode()); nonce, tag, ct = raw[:16], raw[16:48], raw[48:]
    if not hmac.compare_digest(tag, hmac.new(mk, nonce + ct, hashlib.sha256).digest()): raise ValueError('TikTok token could not be opened (secret changed?)')
    return bytes(a ^ b for a, b in zip(ct, _stream(ek, nonce, len(ct)))).decode()

# ---------------- auth
def auth_link(st):
    st['tt_state'] = secrets.token_urlsafe(12)
    q = {'client_key': client_key(), 'scope': 'user.info.basic,video.upload', 'response_type': 'code', 'redirect_uri': REDIRECT, 'state': st['tt_state']}
    return 'https://www.tiktok.com/v2/auth/authorize/?' + urllib.parse.urlencode(q)

def _token(data):
    r = requests.post(API + '/v2/oauth/token/', data={'client_key': client_key(), 'client_secret': secret(), **data},
                      headers={'Content-Type': 'application/x-www-form-urlencoded'}, timeout=60)
    js = r.json()
    if r.status_code != 200 or 'access_token' not in js: raise RuntimeError(f"tiktok token: {js.get('error') or r.status_code} {js.get('error_description', '')} log_id={js.get('log_id', '')}"[:300])
    return js

def connect(st, text):
    """text: the address the owner landed on after allowing (or just the code). -> display name"""
    m = re.search(r'[?&]code=([^&\s]+)', text); code = urllib.parse.unquote(m.group(1)) if m else text.strip().split()[-1]
    js = _token({'code': code, 'grant_type': 'authorization_code', 'redirect_uri': REDIRECT})
    st['tt_rt'] = seal(js['refresh_token']); st['tt_open_id'] = js.get('open_id'); st.pop('tt_state', None)
    try:
        u = requests.get(API + '/v2/user/info/', params={'fields': 'display_name,username'}, headers={'Authorization': 'Bearer ' + js['access_token']}, timeout=30).json()
        d = (u.get('data') or {}).get('user') or {}
        return d.get('display_name') or d.get('username') or 'TikTok'
    except Exception: return 'TikTok'

def access_token(st):
    js = _token({'grant_type': 'refresh_token', 'refresh_token': unseal(st['tt_rt'])})
    if js.get('refresh_token'): st['tt_rt'] = seal(js['refresh_token'])   # always keep the newest one
    return js['access_token']

# ---------------- upload a draft
def upload_draft(st, path):
    tok = access_token(st); size = os.path.getsize(path)
    if size > 64 * 1024 * 1024: raise RuntimeError('video too big for one chunk')
    r = requests.post(API + '/v2/post/publish/inbox/video/init/', headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json; charset=UTF-8'},
                      json={'source_info': {'source': 'FILE_UPLOAD', 'video_size': size, 'chunk_size': size, 'total_chunk_count': 1}}, timeout=60)
    js = r.json(); err = (js.get('error') or {})
    if err.get('code') not in (None, 'ok'): raise RuntimeError(f"tiktok init: {err.get('code')} {err.get('message', '')}"[:300])
    d = js['data']; url, pid = d['upload_url'], d['publish_id']
    with open(path, 'rb') as f: body = f.read()
    u = requests.put(url, data=body, headers={'Content-Type': 'video/mp4', 'Content-Length': str(size), 'Content-Range': f'bytes 0-{size - 1}/{size}'}, timeout=(30, 600))
    if u.status_code not in (200, 201): raise RuntimeError(f'tiktok upload: {u.status_code} {u.text[:200]}')
    for _ in range(12):   # wait until TikTok has it in the inbox
        time.sleep(5)
        s = requests.post(API + '/v2/post/publish/status/fetch/', headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json; charset=UTF-8'},
                          json={'publish_id': pid}, timeout=30).json()
        status = (s.get('data') or {}).get('status', '')
        if status in ('SEND_TO_USER_INBOX', 'PUBLISH_COMPLETE'): return pid
        if status == 'FAILED': raise RuntimeError('tiktok: ' + str((s.get('data') or {}).get('fail_reason', 'failed')))
    return pid
