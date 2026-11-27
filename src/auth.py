"""Kata laluan untuk modul Tetapan Komoditi.

Kata laluan tidak disimpan dalam kod. Hanya hash (werkzeug/scrypt) disimpan
dalam instance/tetapan_password_hash, atau dalam pemboleh ubah persekitaran
FAMA_TETAPAN_PASSWORD_HASH.

Untuk menukar kata laluan:
    python -m src.auth "kata-laluan-baru"
"""
from __future__ import annotations

import os
import secrets
import sys
import time

from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HASH_FILE = os.path.join(BASE_DIR, 'instance', 'tetapan_password_hash')

MAX_CUBAAN = 5          # cubaan salah berturut-turut sebelum disekat
TEMPOH_SEKAT = 60       # saat

_cubaan: dict[str, list] = {}   # ip -> [bil_salah, masa_sekat_tamat]


def baca_hash(path: str = HASH_FILE) -> str | None:
    env = os.environ.get('FAMA_TETAPAN_PASSWORD_HASH')
    if env:
        return env.strip()
    try:
        with open(path, encoding='utf-8') as f:
            return f.read().strip() or None
    except FileNotFoundError:
        return None


def tulis_hash(password: str, path: str = HASH_FILE) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(generate_password_hash(password))


def baki_sekatan(ip: str) -> int:
    """Saat yang tinggal sebelum boleh cuba lagi (0 jika tidak disekat)."""
    rec = _cubaan.get(ip)
    if not rec:
        return 0
    return max(0, int(rec[1] - time.time() + 0.999))


def semak(ip: str, password: str, hash_: str | None) -> bool:
    if not hash_ or baki_sekatan(ip):
        return False
    if check_password_hash(hash_, password or ''):
        _cubaan.pop(ip, None)
        return True
    rec = _cubaan.setdefault(ip, [0, 0.0])
    rec[0] += 1
    if rec[0] >= MAX_CUBAAN:
        rec[0] = 0
        rec[1] = time.time() + TEMPOH_SEKAT
    return False


def reset_cubaan() -> None:
    _cubaan.clear()


def token_csrf(session) -> str:
    tok = session.get('_csrf')
    if not tok:
        tok = session['_csrf'] = secrets.token_urlsafe(32)
    return tok


def csrf_sah(session, form) -> bool:
    tok = session.get('_csrf')
    return bool(tok) and secrets.compare_digest(tok, form.get('_csrf', ''))


if __name__ == '__main__':
    if len(sys.argv) != 2 or not sys.argv[1]:
        print('Guna: python -m src.auth "kata-laluan-baru"')
        sys.exit(1)
    tulis_hash(sys.argv[1])
    print(f'Kata laluan Tetapan dikemas kini: {HASH_FILE}')
