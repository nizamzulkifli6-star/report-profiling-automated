"""
FAMA Kajian Bekalan dan Pasaran Setempat (Profiling) Peringkat Pengeluar
=========================================================================
Portal anggaran pengeluaran kebun berdasarkan luas bertanam dan usia pokok.

Modul:
  * Anggaran Pengeluaran  - pengiraan untuk pembanci
  * Dashboard Rujukan     - jadual anggaran hasil mengikut kategori/kumpulan/jenis
  * Tetapan Komoditi      - tambah/edit/padam jadual rujukan komoditi

Versi lama (Dashboard laporan, Muat Naik, Pustaka Laporan, Rekod Bancian)
disimpan dalam arkib/app_report_generator.py.
"""
import os
import sys
from datetime import datetime

from flask import (Flask, render_template, request, redirect, url_for, jsonify,
                   flash, g, abort, session)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src import estimator, komoditi_store as store, auth  # noqa: E402

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)
app.secret_key = os.environ.get('FAMA_SECRET_KEY') or os.urandom(24)
app.config.setdefault('DATABASE', os.path.join(BASE_DIR, 'instance', 'komoditi.db'))
app.config.setdefault('TETAPAN_PASSWORD_HASH_FILE', auth.HASH_FILE)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax')

MAX_LOT = 200


# ------------------------------------------------------------
# Kata laluan Tetapan Komoditi
# ------------------------------------------------------------
@app.context_processor
def _csrf_ctx():
    return {'csrf_token': lambda: auth.token_csrf(session),
            'tetapan_masuk': bool(session.get('tetapan_ok'))}


@app.before_request
def _lindungi_tetapan():
    ep = request.endpoint or ''
    if not ep.startswith('tetapan'):
        return None
    if not session.get('tetapan_ok'):
        return redirect(url_for('masuk_tetapan', next=request.path))
    if request.method == 'POST' and not auth.csrf_sah(session, request.form):
        abort(400, 'Token keselamatan tidak sah. Sila muat semula halaman.')
    return None


def _next_selamat(v):
    # Hanya benarkan laluan dalaman di bawah /tetapan (elak open redirect)
    return v if isinstance(v, str) and v.startswith('/tetapan') and '//' not in v \
        else url_for('tetapan')


@app.route('/masuk-tetapan', methods=['GET', 'POST'])
def masuk_tetapan():
    nxt = _next_selamat(request.values.get('next'))
    if session.get('tetapan_ok'):
        return redirect(nxt)
    ralat = None
    status = 200
    hash_ = auth.baca_hash(app.config['TETAPAN_PASSWORD_HASH_FILE'])
    if not hash_:
        ralat = 'Kata laluan Tetapan belum ditetapkan. Hubungi pentadbir.'
        status = 503
    elif request.method == 'POST':
        ip = request.remote_addr or '-'
        if not auth.csrf_sah(session, request.form):
            ralat, status = 'Sesi tamat. Sila cuba lagi.', 400
        elif auth.baki_sekatan(ip):
            ralat = f'Terlalu banyak cubaan salah. Cuba lagi dalam {auth.baki_sekatan(ip)} saat.'
            status = 429
        elif auth.semak(ip, request.form.get('password', ''), hash_):
            session.clear()           # elak session fixation
            session['tetapan_ok'] = True
            auth.token_csrf(session)  # token CSRF baru untuk sesi baru
            flash('Log masuk Tetapan berjaya.', 'success')
            return redirect(nxt)
        else:
            tunggu = auth.baki_sekatan(ip)
            ralat = (f'Terlalu banyak cubaan salah. Cuba lagi dalam {tunggu} saat.'
                     if tunggu else 'Kata laluan salah.')
            status = 401
    return render_template('masuk_tetapan.html', ralat=ralat, next=nxt), status


@app.route('/keluar-tetapan', methods=['POST'])
def keluar_tetapan():
    if auth.csrf_sah(session, request.form):
        session.pop('tetapan_ok', None)
        flash('Anda telah log keluar daripada Tetapan.', 'success')
    return redirect(url_for('anggaran'))


# ------------------------------------------------------------
# Pangkalan data
# ------------------------------------------------------------
def get_db():
    if 'db' not in g:
        os.makedirs(os.path.dirname(app.config['DATABASE']), exist_ok=True)
        g.db = store.connect(app.config['DATABASE'])
        store.init_db(g.db)
    return g.db


@app.teardown_appcontext
def _close_db(exc):
    conn = g.pop('db', None)
    if conn is not None:
        conn.close()


# ------------------------------------------------------------
# Anggaran pengeluaran
# ------------------------------------------------------------
def _to_float(v):
    try:
        return float(v) if v not in (None, '') else None
    except (TypeError, ValueError):
        return None


def _to_int(v):
    f = _to_float(v)
    return int(f) if f is not None and f == int(f) else None


def _parse_lots(raw):
    lots = []
    for l in (raw or [])[:MAX_LOT]:
        if not isinstance(l, dict):
            continue
        lots.append(estimator.Lot(
            komoditi=str(l.get('komoditi') or '').strip(),
            luas=_to_float(l.get('luas')),
            unit_luas=str(l.get('unit_luas') or 'ekar'),
            umur=_to_int(l.get('umur')),
            tahun_tanam=_to_int(l.get('tahun_tanam')),
            bil_pokok=_to_int(l.get('bil_pokok')),
            bil_musim=_to_int(l.get('bil_musim')),
            pecahan_umur=_parse_pecahan(l.get('pecahan_umur')),
        ))
    return lots


def _parse_pecahan(raw):
    out = []
    if not isinstance(raw, list):
        return out
    for p in raw[:estimator.MAX_PECAHAN_UMUR]:
        if not isinstance(p, dict):
            continue
        item = estimator.PecahanUmur(peratus=_to_float(p.get('peratus')),
                                     umur=_to_int(p.get('umur')),
                                     tahun_tanam=_to_int(p.get('tahun_tanam')))
        # Baris kosong sepenuhnya diabaikan
        if item.peratus is None and item.umur is None and item.tahun_tanam is None:
            continue
        out.append(item)
    return out


@app.route('/')
def index():
    return redirect(url_for('anggaran'))


@app.route('/anggaran')
def anggaran():
    return render_template('anggaran.html',
                           komoditi=estimator.senarai_komoditi(store.rujukan(get_db())))


@app.route('/api/anggaran', methods=['POST'])
def api_anggaran():
    data = request.get_json(silent=True) or {}
    # Umur daripada tahun tanam dikira berbanding tahun semasa
    return jsonify(estimator.kira_rekod(_parse_lots(data.get('lot')), datetime.now().year,
                                        store.rujukan(get_db())))


# ------------------------------------------------------------
# Dashboard rujukan
# ------------------------------------------------------------
@app.route('/dashboard')
def dashboard():
    ref = sorted(store.rujukan(get_db()).values(),
                 key=lambda k: (k.kategori.lower(), k.kumpulan.lower(), k.nama.lower()))
    return render_template('rujukan.html', komoditi=ref, MAX_YEAR=estimator.MAX_YEAR,
                           EKAR_PER_HEKTAR=estimator.EKAR_PER_HEKTAR)


# ------------------------------------------------------------
# Tetapan komoditi
# ------------------------------------------------------------
def _borang(data, kid=None, ralat=None, status=200):
    conn = get_db()
    return render_template('tetapan_borang.html', d=data, kid=kid, ralat=ralat or [],
                           asas_label=estimator.ASAS_LABEL, MAX_YEAR=estimator.MAX_YEAR,
                           kategori=store.nilai_unik(conn, 'kategori'),
                           kumpulan=store.nilai_unik(conn, 'kumpulan')), status


def _input_borang():
    """Nilai seperti ditaip pengguna, untuk dipaparkan semula jika ada ralat."""
    f = request.form
    d = {k: f.get(k, '') for k in ('kategori', 'kumpulan', 'jenis', 'kepadatan', 'asas',
                                   'hasil_tetap', 'catatan')}
    d['hasil_tahun'] = [f.get(f'tahun_{i}', '') for i in range(1, estimator.MAX_YEAR + 1)]
    return d


@app.template_filter('nilai')
def _nilai(v):
    """Paparan nombor dalam medan input tanpa kehilangan ketepatan."""
    if v is None:
        return ''
    if isinstance(v, (int, float)):
        return ('%.4f' % v).rstrip('0').rstrip('.')
    return v


@app.route('/tetapan')
def tetapan():
    return render_template('tetapan.html', komoditi=store.senarai(get_db()),
                           asas_label=estimator.ASAS_LABEL)


@app.route('/tetapan/baru', methods=['GET', 'POST'])
def tetapan_baru():
    if request.method == 'GET':
        return _borang({'asas': estimator.ASAS_UMUR, 'hasil_tahun': [None] * estimator.MAX_YEAR})
    d, ralat = store.sahkan(request.form)
    if not ralat:
        kid, ralat = store.simpan(get_db(), d)
        if not ralat:
            flash(f"Komoditi '{d['jenis']}' telah ditambah.", 'success')
            return redirect(url_for('tetapan'))
    return _borang(_input_borang(), ralat=ralat, status=400)


@app.route('/tetapan/<int:kid>/edit', methods=['GET', 'POST'])
def tetapan_edit(kid):
    conn = get_db()
    asal = store.dapatkan(conn, kid)
    if asal is None:
        abort(404)
    if request.method == 'GET':
        return _borang(asal, kid)
    d, ralat = store.sahkan(request.form)
    if not ralat:
        _, ralat = store.simpan(conn, d, kid)
        if not ralat:
            flash(f"Komoditi '{d['jenis']}' telah dikemas kini.", 'success')
            return redirect(url_for('tetapan'))
    return _borang(_input_borang(), kid, ralat, 400)


@app.route('/tetapan/<int:kid>/padam', methods=['POST'])
def tetapan_padam(kid):
    conn = get_db()
    asal = store.dapatkan(conn, kid)
    if asal and store.padam(conn, kid):
        flash(f"Komoditi '{asal['jenis']}' telah dipadam.", 'success')
    else:
        flash('Komoditi tidak dijumpai.', 'error')
    return redirect(url_for('tetapan'))


if __name__ == '__main__':
    print("=" * 60)
    print("FAMA Kajian Bekalan dan Pasaran Setempat (Profiling) Peringkat Pengeluar")
    print("Buka: http://127.0.0.1:5000")
    print("=" * 60)
    app.run(debug=True, port=5000)
