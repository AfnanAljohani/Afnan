"""Encrypts the leaders-portal data and files.

The repo is public, so the plain tasks, files and passwords NEVER go in it.
Keep them in a private folder on your computer, with this layout:

    portal-private/
      passwords.json      {"lab": "...", ..., "admin": "...", "vp": "...", "advisor": "..."}
      depts/<dept>.json   the department's tasks, weekly plan, file links and candidate plans
      club.json           leadership tasks (shown to the admin only)
      files.json + files/ club files shared with every department
      plans/<dept>/       the department's candidate plans (listed in depts/<dept>.json)
      docs/<dept>/        the department's own files (listed as docs in depts/<dept>.json)
      meetings.json       club meetings (notes files live in files/)
      news.json           announcements for every department (each depts/<dept>.json can add its own 'news')
      lead.json + lead/      «ملفات قيادة النادي»: the president, the VP and the advisor (not Eng. Ammar or any department)
      secret.json + secret/  confidential files for the club president only (not the VP, the advisor or any department)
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
# view-only leadership roles: every department, but only the approved plans (other candidates' plans stay with the admin)
ROLES = {'vp': ('نائبة الرئيسة', 'سارة الشمراني'), 'advisor': ('مستشار النادي', 'فهد اليامي'), 'ammar': ('يتابع كل الأقسام', 'م. عمار الجهني')}
# departments shown as one: their data is merged, and each leader's own password opens the merged department
LEAD_ROLES = {'vp', 'advisor'}
MERGED = {'pv': (('projects', 'المشاريع'), ('visions', 'الرؤى'))}
PV_META = {'dept': 'pv', 'name': 'Projects · Visions', 'ar': 'المشاريع والرؤى', 'color': '#e7b85c'}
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


def seal_dept(data, logins, pw):
    """Each login (department password) gets its own sealed copy of the same department data."""
    for name in logins:
        (SITE / 'data' / f'{name}.json').write_text(json.dumps(seal(data, pw[name])), encoding='utf-8')
    print('sealed', data['dept'], '(' + ', '.join(logins) + ')', len(data.get('tasks', [])), 'tasks,', len(data.get('plans', [])), 'plans')


def merge_depts(key, parts):
    """Visions + Projects as one department: tasks, weekly plan (items labelled by part), plans, files, news."""
    first = parts[0][0]
    m = dict(PV_META) if key == 'pv' else {'dept': key}
    m['leader'] = ' · '.join(p.get('leader', '') for p, _ in parts if p.get('leader'))
    m['updated'] = max(p.get('updated', '') for p, _ in parts)
    for f in ('tasks', 'files', 'plans', 'docs', 'news'):
        m[f] = [x for p, _ in parts for x in p.get(f, [])]
    m['shared'] = first['shared']
    if first.get('plans_link'):
        m['plans_link'] = first['plans_link']
    W = [p.get('weekly') for p, _ in parts]
    if all(W):
        periods = []
        for pi, per in enumerate(W[0]['periods']):
            weeks = []
            for wi, wk in enumerate(per['weeks']):
                items = []
                for (p, label), w in zip(parts, W):
                    try:
                        items += [f'{label}: {it}' for it in w['periods'][pi]['weeks'][wi]['items']]
                    except (IndexError, KeyError):
                        pass
                weeks.append(wk | {'items': items})
            periods.append(per | {'weeks': weeks})
        m['weekly'] = W[0] | {'periods': periods}
    else:
        m['weekly'] = next((w for w in W if w), None)
    return m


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
    meetings = []
    mpath = private / 'meetings.json'
    for m in (json.loads(mpath.read_text(encoding='utf-8')) if mpath.exists() else []):
        files = []
        for f in m.get('files', []):
            size = seal_file(private / 'files' / f['src'], f['id'], skey, out); used.add(f['id'])
            files.append({k: v for k, v in f.items() if k != 'src'} | {'size': size, 'name': f['src']})
        meetings.append(m | {'files': files})
    npath = private / 'news.json'
    news = json.loads(npath.read_text(encoding='utf-8')) if npath.exists() else []
    shared_box = {'key': b64(skey), 'files': shared, 'meetings': meetings, 'news': news}
    every, built = [], {}
    for d in DEPTS:
        data = json.loads((private / 'depts' / f'{d}.json').read_text(encoding='utf-8'))
        ckey, akey = key_for(private, d), key_for(private, f'{d}-approved')   # candidates vs approved plan
        plans = []
        for p in data.get('plans', []):
            k = akey if p.get('selected') else ckey
            size = seal_file(private / 'plans' / d / p['src'], p['id'], k, out); used.add(p['id'])
            plans.append({kk: v for kk, v in p.items() if kk != 'src'} | {'size': size, 'name': p['src'], 'key': b64(k)})
        data['plans'] = plans
        docs = []   # the department's own files (not candidate plans): visible to the view-only roles too
        for f in data.get('docs', []):
            size = seal_file(private / 'docs' / d / f['src'], f['id'], akey, out); used.add(f['id'])
            docs.append({k: v for k, v in f.items() if k != 'src'} | {'size': size, 'name': f['src'], 'key': b64(akey)})
        data['docs'] = docs
        data['shared'] = shared_box
        built[d] = data
    owner = {src: key for key, parts in MERGED.items() for src, _ in parts}
    done = set()
    for d in DEPTS:   # keep the department order; a merged department takes the place of its first part
        key = owner.get(d)
        if key is None:
            every.append(built[d]); seal_dept(built[d], [d], pw)
        elif key not in done:
            done.add(key)
            m = merge_depts(key, [(built[src], label) for src, label in MERGED[key]])
            every.append(m); seal_dept(m, [src for src, _ in MERGED[key]], pw)
    club = json.loads((private / 'club.json').read_text(encoding='utf-8')) if (private / 'club.json').exists() else None
    if club:
        club['shared'] = shared_box
        every.insert(0, club)
    # confidential files: the president's login only (never in the VP, advisor or department boxes)
    secret = None
    spath = private / 'secret.json'
    if spath.exists():
        xkey = key_for(private, 'secret')
        sfiles = []
        for f in json.loads(spath.read_text(encoding='utf-8')):
            size = seal_file(private / 'secret' / f['src'], f['id'], xkey, out); used.add(f['id'])
            sfiles.append({k: v for k, v in f.items() if k != 'src'} | {'size': size, 'name': f['src']})
        secret = {'key': b64(xkey), 'files': sfiles}
    # leadership files: president + VP + advisor
    leadbox = None
    lpath = private / 'lead.json'
    if lpath.exists():
        lkey = key_for(private, 'lead')
        lfiles = []
        for f in json.loads(lpath.read_text(encoding='utf-8')):
            size = seal_file(private / 'lead' / f['src'], f['id'], lkey, out); used.add(f['id'])
            lfiles.append({k: v for k, v in f.items() if k != 'src'} | {'size': size, 'name': f['src']})
        leadbox = {'key': b64(lkey), 'files': lfiles}
    admin_box = {'admin': True, 'role': 'admin', 'depts': every} | ({'secret': secret} if secret else {}) | ({'lead': leadbox} if leadbox else {})
    (SITE / 'data' / 'admin.json').write_text(json.dumps(seal(admin_box, pw['admin'])), encoding='utf-8')
    for role, (title, person) in ROLES.items():
        if role not in pw:
            continue
        limited = [x | {'plans': [p for p in x.get('plans', []) if p.get('selected')]} for x in every]
        box = {'admin': True, 'role': role, 'role_title': title, 'person': person, 'depts': limited}
        if leadbox and role in LEAD_ROLES:   # «ملفات قيادة النادي»: the VP and the advisor, not Eng. Ammar
            box['lead'] = leadbox
        (SITE / 'data' / f'{role}.json').write_text(json.dumps(seal(box, pw[role])), encoding='utf-8')
        print('sealed', role)
    for stale in out.glob('*.bin'):
        if stale.stem not in used:
            stale.unlink()
    print('sealed admin ·', len(shared), 'shared files ·', len(leadbox['files']) if leadbox else 0, 'leadership files ·', len(secret['files']) if secret else 0, 'president-only files')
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
