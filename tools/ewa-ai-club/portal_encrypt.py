"""Encrypts the leaders-portal data, one file per department.

The repo is public, so the plain tasks and the passwords NEVER go in it.
Keep them in a private folder on your computer, with this layout:

    portal-private/
      passwords.json     {"lab": "...", "projects": "...", ..., "admin": "..."}
      depts/lab.json     the department's tasks and file links (see README.md there)
      depts/projects.json ...

Run:
    python3 tools/ewa-ai-club/portal_encrypt.py /path/to/portal-private

It writes ai-club/portal/data/<dept>.json (AES-256-GCM, key from PBKDF2-SHA256 of the
password). Only someone with the department's password can read it. The admin file holds
every department and opens with the admin password.
Needs: pip install cryptography
"""
import base64, json, os, pathlib, sys
from hashlib import pbkdf2_hmac
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ITER = 250_000
OUT = pathlib.Path(__file__).resolve().parent.parent.parent / 'ai-club' / 'portal' / 'data'
DEPTS = ['lab', 'projects', 'visions', 'studio', 'speaker', 'connect']
b64 = lambda b: base64.b64encode(b).decode()


def seal(obj, password):
    salt, iv = os.urandom(16), os.urandom(12)
    key = pbkdf2_hmac('sha256', password.encode('utf-8'), salt, ITER, 32)
    ct = AESGCM(key).encrypt(iv, json.dumps(obj, ensure_ascii=False).encode('utf-8'), None)
    return {'v': 1, 'kdf': 'PBKDF2-SHA256', 'iter': ITER, 'salt': b64(salt), 'iv': b64(iv), 'ct': b64(ct)}


def main(private):
    private = pathlib.Path(private)
    pw = json.loads((private / 'passwords.json').read_text(encoding='utf-8'))
    OUT.mkdir(parents=True, exist_ok=True)
    every = []
    for d in DEPTS:
        data = json.loads((private / 'depts' / f'{d}.json').read_text(encoding='utf-8'))
        every.append(data)
        (OUT / f'{d}.json').write_text(json.dumps(seal(data, pw[d])), encoding='utf-8')
        print('sealed', d, len(data.get('tasks', [])), 'tasks')
    (OUT / 'admin.json').write_text(json.dumps(seal({'admin': True, 'depts': every}, pw['admin'])), encoding='utf-8')
    print('sealed admin')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
