"""Encrypts the leaders-portal data and files.

The repo is public, so the plain tasks, files and passwords NEVER go in it.
Keep them in a private folder on your computer, with this layout:

    portal-private/
      passwords.json      {"lab": "...", "projects": "...", ..., "admin": "..."}
      depts/<dept>.json   the department's tasks, weekly plan, file links and candidate plans
      club.json           leadership tasks (shown to the admin only)
      files.json + files/ club files shared with every department
      plans/<dept>/       the department's candidate plans (listed in depts/<dept>.json)
      keys/               file keys (made on the first run; keep them with the folder)
      visions.json        {"pin": "...", "links": {project id: url}} for the locked Visions project links

Run:
    python3 tools/ewa-ai-club/portal_encrypt.py /path/to/portal-private

It writes ai-club/portal/data/<dept>.json (AES-256-GCM, key from PBKDF2-SHA256 of the password)
and ai-club/portal/files/<id>.bin (each file encrypted with a random key; the key sits inside the
encrypted department data, so only someone with the password can open it). The admin file opens
every department and the leadership tasks.
Needs: pip install cryptography
"""
import base64, hashlib, hmac, json, os, pathlib, secrets, sys
from hashlib import pbkdf2_hmac
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ITER = 250_000
SITE = pathlib.Path(__file__).resolve().parent.parent.parent / 'ai-club' / 'portal'
DEPTS = ['lab', 'projects', 'visions', 'studio', 'speaker', 'connect']
b64 = lambda b: base64.b64encode(b).decode()


def seal(obj, password, iterations=ITER):
    salt, iv = os.urandom(16), os.urandom(12)
    key = pbkdf2_hmac('sha256', password.encode('utf-8'), salt, iterations, 32)
    ct = AESGCM(key).encrypt(iv, json.dumps(obj, ensure_ascii=False).encode('utf-8'), None)
    return {'v': 1, 'kdf': 'PBKDF2-SHA256', 'iter': iterations, 'salt': b64(salt), 'iv': b64(iv), 'ct': b64(ct)}


def key_for(private, name):
    p = private / 'keys' / f'{name}.key'
    if not p.exists():
        p.parent.mkdir(exist_ok=True)
        p.write_text(b64(secrets.token_bytes(32)))
    return base64.b64decode(p.read_text())


def seal_file(src, fid, key, out):
    data = src.read_bytes()
    iv = hmac.new(key, data, hashlib.sha256).digest()[:12]   # same file → same output, so git doesn't churn
    blob = iv + AESGCM(key).encrypt(iv, data, None)
    dst = out / f'{fid}.bin'
    if not dst.exists() or dst.read_bytes() != blob:
        dst.write_bytes(blob)
    return len(data)


def main(private):
    private = pathlib.Path(private)
    pw = json.loads((private / 'passwords.json').read_text(encoding='utf-8'))
    (SITE / 'data').mkdir(parents=True, exist_ok=True)
    out = SITE / 'files'; out.mkdir(parents=True, exist_ok=True)
    used = set()
    # shared club files
    skey = key_for(private, 'shared')
    shared = []
    for f in json.loads((private / 'files.json').read_text(encoding='utf-8')):
        size = seal_file(private / 'files' / f['src'], f['id'], skey, out); used.add(f['id'])
        shared.append({k: v for k, v in f.items() if k != 'src'} | {'size': size, 'name': f['src']})
    shared_box = {'key': b64(skey), 'files': shared}
    every = []
    for d in DEPTS:
        data = json.loads((private / 'depts' / f'{d}.json').read_text(encoding='utf-8'))
        dkey = key_for(private, d)
        plans = []
        for p in data.get('plans', []):
            size = seal_file(private / 'plans' / d / p['src'], p['id'], dkey, out); used.add(p['id'])
            plans.append({k: v for k, v in p.items() if k != 'src'} | {'size': size, 'name': p['src']})
        data['plans'] = plans
        data['docs_key'] = b64(dkey)
        data['shared'] = shared_box
        every.append(data)
        (SITE / 'data' / f'{d}.json').write_text(json.dumps(seal(data, pw[d])), encoding='utf-8')
        print('sealed', d, len(data.get('tasks', [])), 'tasks,', len(plans), 'plans')
    club = json.loads((private / 'club.json').read_text(encoding='utf-8')) if (private / 'club.json').exists() else None
    if club:
        club['shared'] = shared_box
        every.insert(0, club)
    (SITE / 'data' / 'admin.json').write_text(json.dumps(seal({'admin': True, 'depts': every}, pw['admin'])), encoding='utf-8')
    for stale in out.glob('*.bin'):
        if stale.stem not in used:
            stale.unlink()
    print('sealed admin ·', len(shared), 'shared files')
    # Visions project links: the public cards show the idea; opening a project needs the PIN
    vis = private / 'visions.json'
    if vis.exists():
        v = json.loads(vis.read_text(encoding='utf-8'))
        (SITE.parent / 'data' / 'visions-lock.json').write_text(json.dumps(seal(v['links'], v['pin'], 600_000)), encoding='utf-8')
        print('sealed', len(v['links']), 'Visions links')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
