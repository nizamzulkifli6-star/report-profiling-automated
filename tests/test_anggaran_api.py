import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app  # noqa: E402
from src import estimator as est  # noqa: E402


from src import auth  # noqa: E402

TEST_PASSWORD = 'ujian-rahsia'


def csrf(c):
    c.get('/masuk-tetapan')  # jana token
    with c.session_transaction() as s:
        return s.get('_csrf')


@pytest.fixture
def anon(tmp_path):
    """Pengguna biasa (belum log masuk Tetapan)."""
    app.config['TESTING'] = True
    app.config['DATABASE'] = str(tmp_path / 'komoditi.db')
    hash_file = tmp_path / 'pw_hash'
    auth.tulis_hash(TEST_PASSWORD, str(hash_file))
    app.config['TETAPAN_PASSWORD_HASH_FILE'] = str(hash_file)
    auth.reset_cubaan()
    return app.test_client()


@pytest.fixture
def client(anon):
    """Pentadbir yang sudah log masuk; token CSRF ditambah secara automatik."""
    r = anon.post('/masuk-tetapan', data={'password': TEST_PASSWORD, '_csrf': csrf(anon)})
    assert r.status_code == 302
    raw_post = anon.post

    def post(url, *a, data=None, **kw):
        if isinstance(data, dict) and '_csrf' not in data:
            with anon.session_transaction() as s:
                data = {**data, '_csrf': s.get('_csrf')}
        return raw_post(url, *a, data=data, **kw)

    anon.post = post
    return anon


# ---------- Kata laluan Tetapan ----------
@pytest.mark.parametrize('url', ['/tetapan', '/tetapan/baru', '/tetapan/1/edit'])
def test_tetapan_requires_password(anon, url):
    r = anon.get(url)
    assert r.status_code == 302 and '/masuk-tetapan' in r.headers['Location']


def test_tetapan_post_blocked_without_login(anon):
    tok = csrf(anon)
    r = anon.post('/tetapan/baru', data={**borang(tahun_5='1'), '_csrf': tok})
    assert r.status_code == 302 and '/masuk-tetapan' in r.headers['Location']
    r = anon.post('/tetapan/1/padam', data={'_csrf': tok})
    assert r.status_code == 302
    assert 'Durian' in anon.get('/anggaran').data.decode()  # tiada yang dipadam


def test_wrong_password_rejected(anon):
    r = anon.post('/masuk-tetapan', data={'password': 'salah', '_csrf': csrf(anon)})
    assert r.status_code == 401 and 'Kata laluan salah' in r.data.decode()
    assert anon.get('/tetapan').status_code == 302


def test_correct_password_then_logout(anon):
    r = anon.post('/masuk-tetapan', data={'password': TEST_PASSWORD, '_csrf': csrf(anon),
                                          'next': '/tetapan/baru'})
    assert r.status_code == 302 and r.headers['Location'].endswith('/tetapan/baru')
    assert anon.get('/tetapan').status_code == 200
    with anon.session_transaction() as s:
        tok = s['_csrf']
    anon.post('/keluar-tetapan', data={'_csrf': tok})
    assert anon.get('/tetapan').status_code == 302


def test_open_redirect_blocked(anon):
    r = anon.post('/masuk-tetapan', data={'password': TEST_PASSWORD, '_csrf': csrf(anon),
                                          'next': 'https://jahat.example'})
    assert r.headers['Location'].endswith('/tetapan')


def test_login_requires_csrf(anon):
    anon.get('/masuk-tetapan')
    r = anon.post('/masuk-tetapan', data={'password': TEST_PASSWORD})
    assert r.status_code == 400 and anon.get('/tetapan').status_code == 302


def test_post_without_csrf_rejected_even_when_logged_in(client):
    # Panggil FlaskClient.post asal (tanpa penambahan token automatik)
    resp = type(client).post(client, '/tetapan/1/padam', data={})
    assert resp.status_code == 400
    assert 'Durian' in client.get('/anggaran').data.decode()


def test_lockout_after_5_wrong_attempts(anon):
    tok = csrf(anon)
    for _ in range(auth.MAX_CUBAAN):
        anon.post('/masuk-tetapan', data={'password': 'salah', '_csrf': tok})
    r = anon.post('/masuk-tetapan', data={'password': TEST_PASSWORD, '_csrf': tok})
    assert r.status_code == 429 and anon.get('/tetapan').status_code == 302


def test_no_hash_configured_blocks_access(anon, tmp_path):
    app.config['TETAPAN_PASSWORD_HASH_FILE'] = str(tmp_path / 'tiada')
    r = anon.post('/masuk-tetapan', data={'password': TEST_PASSWORD, '_csrf': csrf(anon)})
    assert r.status_code == 503 and anon.get('/tetapan').status_code == 302


def test_hash_file_stores_hash_not_plaintext(tmp_path):
    p = tmp_path / 'h'
    auth.tulis_hash('rahsia123', str(p))
    h = p.read_text(encoding='utf-8')
    assert 'rahsia123' not in h and h.startswith(('scrypt:', 'pbkdf2:'))


def kira(client, *lots):
    return client.post('/api/anggaran', json={'lot': list(lots)}).get_json()


def borang(**kw):
    base = {'kategori': 'Buah-Buahan', 'kumpulan': 'Buah-Buahan Bermusim', 'jenis': 'Duku',
            'kepadatan': '60', 'asas': 'umur', 'catatan': ''}
    base.update(kw)
    return base


# ---------- Anggaran ----------
def test_root_goes_straight_to_calculation(client):
    r = client.get('/')
    assert r.status_code == 302 and r.headers['Location'].endswith('/anggaran')


def test_form_page(client):
    html = client.get('/anggaran').data.decode()
    assert 'FAMA Kajian Bekalan dan Pasaran Setempat (Profiling) Peringkat Pengeluar' in html
    assert '>Bayam<' in html and '(semusim)' not in html
    assert 'Maklumat bancian' not in html
    for gone in ('Muat Naik', 'Pustaka Laporan', 'Rekod Bancian'):
        assert gone not in html
    assert 'Dashboard Rujukan' in html and 'Tetapan Komoditi' in html


@pytest.mark.parametrize('url', ['/upload', '/library', '/rekod'])
def test_removed_modules_are_gone(client, url):
    assert client.get(url).status_code == 404


def test_api_matches_excel_reference(client):
    d = kira(client,
             {'komoditi': 'Durian', 'luas': '2', 'unit_luas': 'ekar', 'umur': '5'},
             {'komoditi': 'Bayam', 'luas': '1', 'bil_musim': '4'},
             {'komoditi': 'Bayam', 'luas': 'abc'})
    assert d['lot'][0]['anggaran_kg'] == pytest.approx(2986.58)
    assert d['lot'][1]['anggaran_kg'] == pytest.approx(4 * 6070.28)
    assert d['lot'][2]['ralat']


def test_db_seed_equals_excel(client):
    """Data awal dalam pangkalan data mesti sama dengan Excel rujukan."""
    client.get('/anggaran')
    from src import komoditi_store as store
    conn = store.connect(app.config['DATABASE'])
    db_ref = store.rujukan(conn)
    xl_ref = est.load_reference()
    assert set(db_ref) == set(xl_ref)
    for key, x in xl_ref.items():
        k = db_ref[key]
        assert (k.asas, k.kategori, k.kumpulan, k.kepadatan, k.tahun_akhir, k.hasil_tahun) == \
               (x.asas, x.kategori, x.kumpulan, x.kepadatan, x.tahun_akhir, x.hasil_tahun), key
        assert k.hasil_tahunan == pytest.approx(x.hasil_tahunan), key
    conn.close()


def test_api_mixed_age(client):
    ok = kira(client, {'komoditi': 'Durian', 'luas': '1', 'pecahan_umur': [
        {'umur': '5', 'peratus': '60'}, {'tahun_tanam': '2017', 'peratus': '40'},
        {'umur': '', 'tahun_tanam': '', 'peratus': ''}]})  # baris kosong diabaikan
    h = ok['lot'][0]
    assert not h['ralat'] and len(h['pecahan_umur']) == 2
    lebih = kira(client, {'komoditi': 'Durian', 'luas': '1', 'pecahan_umur': [
        {'umur': '5', 'peratus': '60'}, {'umur': '6', 'peratus': '41'}]})
    assert any('tidak boleh melebihi 100%' in e for e in lebih['lot'][0]['ralat'])
    assert lebih['ringkasan']['jumlah_anggaran_kg'] == 0


def test_form_has_mixed_age_controls(client):
    html = client.get('/anggaran').data.decode()
    assert 'Umur pokok tidak sama' in html and 'pc_peratus' in html


def test_form_has_commodity_picture(client):
    html = client.get('/anggaran').data.decode()
    assert 'komoditi_gambar.js' in html and 'ag-pic-stage' in html
    assert 'data-kumpulan="Buah-Buahan Tidak Bermusim"' in html
    assert client.get('/static/komoditi_gambar.js').status_code == 200


def test_every_reference_commodity_has_its_own_picture():
    import re
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    js = open(os.path.join(root, 'static', 'komoditi_gambar.js'), encoding='utf-8').read()
    peta = js[js.index('const PETA'):]
    kunci = re.findall(r"\['([a-z ]+)',", peta)
    assert len(kunci) > 30
    tiada = [k.nama for k in est.load_reference().values()
             if not any(x in k.nama.lower() for x in kunci)]
    assert tiada == []


def test_api_empty_body(client):
    r = client.post('/api/anggaran', data='x')
    assert r.status_code == 200
    assert r.get_json()['ringkasan']['jumlah_anggaran_kg'] == 0


# ---------- Dashboard ----------
def test_dashboard_groups_and_values(client):
    html = client.get('/dashboard').data.decode()
    assert 'Buah-Buahan Bermusim' in html and 'Sayur Daun' in html and 'Tanaman Kontan' in html
    assert 'data-v="1493.29"' in html          # Durian Tahun 5
    assert 'data-v="6070.28"' in html          # Bayam semusim
    assert 'belum berhasil' in html and 'tamat data' in html


# ---------- Tetapan ----------
def test_tetapan_list(client):
    html = client.get('/tetapan').data.decode()
    assert 'Durian' in html and 'Tambah komoditi' in html


def test_add_age_based_commodity_used_in_calculation(client):
    f = borang(tahun_4='100', tahun_5='1,500', tahun_15='3000')
    r = client.post('/tetapan/baru', data=f)
    assert r.status_code == 302
    assert 'Duku' in client.get('/anggaran').data.decode()
    d = kira(client, {'komoditi': 'Duku', 'luas': '2', 'umur': '5'},
             {'komoditi': 'Duku', 'luas': '1', 'umur': '3'},
             {'komoditi': 'Duku', 'luas': '1', 'umur': '9'},
             {'komoditi': 'Duku', 'luas': '1', 'umur': '20'})
    assert d['lot'][0]['anggaran_kg'] == pytest.approx(3000)
    assert d['lot'][1]['anggaran_kg'] == 0      # belum berhasil
    assert d['lot'][2]['anggaran_kg'] == 0      # kosong sebelum tahun 15 = 0
    assert d['lot'][3]['anggaran_kg'] == pytest.approx(3000)  # >15 guna Tahun 15
    assert d['lot'][0]['kg_per_pokok'] == pytest.approx(1500 / 60)
    assert 'Duku' in client.get('/dashboard').data.decode()


def test_add_seasonal_and_annual(client):
    client.post('/tetapan/baru', data=borang(jenis='Selasih', asas='musim', hasil_tetap='1000',
                                             kepadatan=''))
    client.post('/tetapan/baru', data=borang(jenis='Serai', asas='tahunan', hasil_tetap='5000',
                                             kepadatan=''))
    d = kira(client, {'komoditi': 'Selasih', 'luas': '1', 'bil_musim': '3'},
             {'komoditi': 'Serai', 'luas': '1', 'bil_musim': '3'})
    assert d['lot'][0]['anggaran_kg'] == pytest.approx(3000)
    assert d['lot'][1]['anggaran_kg'] == pytest.approx(5000)


@pytest.mark.parametrize('bad,msg', [
    ({'jenis': ''}, 'Jenis komoditi wajib'),
    ({'jenis': 'durian', 'tahun_5': '100'}, 'sudah wujud'),
    ({'kepadatan': '-5'}, 'tidak boleh negatif'),
    ({'kepadatan': 'abc'}, 'mesti nombor'),
    ({}, 'sekurang-kurangnya satu nilai'),
    ({'asas': 'musim'}, 'Anggaran hasil wajib'),
    ({'asas': 'xx'}, 'Asas pengiraan tidak sah'),
    ({'tahun_3': '-1'}, 'Hasil Tahun 3 tidak boleh negatif'),
])
def test_validation(client, bad, msg):
    r = client.post('/tetapan/baru', data=borang(**bad))
    assert r.status_code == 400
    assert msg in r.data.decode()


def test_validation_keeps_typed_values(client):
    r = client.post('/tetapan/baru', data=borang(jenis='Duku', kepadatan='-5', tahun_4='123.45'))
    html = r.data.decode()
    assert 'value="Duku"' in html and 'value="123.45"' in html


def test_edit_and_delete(client):
    client.get('/tetapan')
    from src import komoditi_store as store
    conn = store.connect(app.config['DATABASE'])
    kid = next(k['id'] for k in store.senarai(conn) if k['jenis'] == 'Bayam')
    conn.close()

    page = client.get(f'/tetapan/{kid}/edit').data.decode()
    assert 'value="6070.28"' in page

    r = client.post(f'/tetapan/{kid}/edit', data=borang(
        kategori='Sayur-Sayuran', kumpulan='Sayur Daun', jenis='Bayam', asas='musim',
        hasil_tetap='7000', kepadatan=''))
    assert r.status_code == 302
    assert kira(client, {'komoditi': 'Bayam', 'luas': '1'})['lot'][0]['anggaran_kg'] == 7000

    # nama sama dengan komoditi lain ditolak
    r = client.post(f'/tetapan/{kid}/edit', data=borang(jenis='Durian', asas='musim', hasil_tetap='1'))
    assert r.status_code == 400

    assert client.post(f'/tetapan/{kid}/padam', data={}).status_code == 302
    assert kira(client, {'komoditi': 'Bayam', 'luas': '1'})['lot'][0]['ralat']
    assert client.get(f'/tetapan/{kid}/edit').status_code == 404


def test_deleting_all_does_not_reseed(client):
    client.get('/tetapan')
    from src import komoditi_store as store
    conn = store.connect(app.config['DATABASE'])
    for k in store.senarai(conn):
        store.padam(conn, k['id'])
    conn.close()
    assert 'Tiada komoditi' in client.get('/tetapan').data.decode()
