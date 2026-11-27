"""
Report generator for Pemasar (Marketer) profiling report.
Generates Word (.docx) document following FAMA official template design.
"""
from collections import defaultdict
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from .doc_styles import (
    create_document, add_cover_page, add_custom_heading, add_numbered_heading,
    add_body_text, add_styled_table, add_page_break, add_footer,
    format_number, format_kg_to_mt, format_percentage,
    create_pie_chart, create_bar_chart, create_line_chart, add_chart_to_doc,
    RGB_PRIMARY, RGB_SECONDARY, FONT_MAIN,
)
from .data_pemasar import process_pemasar


# Map jenis pemasar to bahagian letter
BAHAGIAN_MAP = {
    'Peruncit - Outlet Peruncitan': 'C',
    'Peruncit - Pasar Awam/PTK': 'C',
    'Peruncit - Pasaraya': 'C',
    'Pemborong': 'D',
    'Pengendali PPL': 'E',
    'Pengumpul/Peraih': 'F',
    'Pengangkut': 'G',
    'Pengeksport': 'H',
    'Pengimport': 'I',
}

BAHAGIAN_NAMES = {
    'C': 'Peruncit',
    'D': 'Pemborong',
    'E': 'Pengendali PPL',
    'F': 'Pengumpul/Peraih',
    'G': 'Pengangkut',
    'H': 'Pengeksport',
    'I': 'Pengimport',
}


def generate_report(filepath, output_path=None):
    """Generate the Pemasar profiling report."""
    data = process_pemasar(filepath)

    daerah = data['daerah']
    negeri = data['negeri']
    tahun = data['tahun']

    if not output_path:
        output_path = f'Laporan Profiling Pemasar {daerah} {tahun}.docx'

    doc = create_document()
    add_footer(doc, daerah, negeri, tahun, 'pemasar')

    # === COVER PAGE ===
    add_cover_page(doc, 'pemasar', daerah, negeri, tahun)

    # === Page 3: Perutusan FAMA ===
    _page_perutusan_fama(doc, daerah, negeri, tahun)

    # === Page 4: Hakcipta ===
    _page_hakcipta(doc)

    # === Page 5: Kata Pengantar ===
    _page_kata_pengantar(doc)

    # === Page 7: Isi Kandungan ===
    _page_isi_kandungan(doc)

    # === 1.0 PENGENALAN ===
    _section_pengenalan(doc, daerah, negeri)

    # === 3.0 RINGKASAN PENEMUAN ===
    _section_ringkasan(doc, data)

    # === 4.0 DAPATAN KAJIAN ===
    _section_dapatan(doc, data)

    # === 5.0 RUMUSAN ===
    _section_rumusan(doc, data)

    doc.save(output_path)
    return output_path


# ================================================================
# TEMPLATE PAGES (Perutusan, Hakcipta, Kata Pengantar, Isi Kandungan)
# ================================================================

def _page_perutusan_fama(doc, daerah, negeri, tahun):
    """Official FAMA statement page."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f'LAPORAN KAJIAN BEKALAN DAN PASARAN SETEMPAT\n'
                    f'(PROFILING) PERINGKAT PEMASAR\n'
                    f'DAERAH {daerah.upper()}, {negeri.upper()}\n'
                    f'TAHUN {tahun}')
    run.font.size = Pt(14)
    run.font.bold = True
    run.font.color.rgb = RGB_PRIMARY
    run.font.name = FONT_MAIN

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('LEMBAGA PEMASARAN PERTANIAN PERSEKUTUAN\n(FAMA)')
    run.font.size = Pt(12)
    run.font.bold = True
    run.font.name = FONT_MAIN
    doc.add_paragraph()

    add_body_text(doc,
        'Lembaga Pemasaran Pertanian Persekutuan (FAMA) melalui Bahagian Risikan dan '
        'Pemodenan Pasaran telah berjaya melaksanakan Kajian Bekalan dan Pasaran Setempat '
        '(Profiling) secara berperingkat dan in-house sepanjang tempoh Rancangan Malaysia Ke-'
        '12 (RMK-12). Dilaksanakan bermula fasa pertama pada tahun 2021 sehinggalah fasa '
        'terakhir pada tahun 2025, sasaran liputan di sembilan puluh lima (95) buah daerah di '
        'seluruh negara telah berjaya dilaksanakan sepenuhnya dengan melibatkan pengeluar, '
        'penternak, dan pemasar komoditi agromakanan segar sebagai kumpulan sasar.')
    add_body_text(doc,
        'Rentetan daripada kejayaan dan impak positif tersebut, kajian ini diteruskan lagi dalam '
        'Rancangan Malaysia Ke-13 (RMK-13) di bawah Projek Kajian Pemerkasaan Maklumat '
        'Pasaran Agromakanan. Bagi fasa baharu ini, kajian ini diperkukuhkan dengan nilai '
        'pelaburan sebanyak RM5.6 Juta bagi membolehkan transformasi maklumat dilaksanakan '
        'dengan lebih menyeluruh, sekali gus memperkasakan lagi keupayaan analisis strategik '
        'agensi dalam mendepani cabaran sektor agromakanan masa hadapan.')
    add_body_text(doc,
        'Akhir kata, Lembaga Pemasaran Pertanian Persekutuan (FAMA) ingin merakamkan '
        'setinggi-tinggi penghargaan kepada semua pihak yang telah bekerjasama dan '
        'memberikan komitmen sepanjang kajian ini dilaksanakan. Semoga segala input yang '
        'dimuatkan dalam laporan ini dapat menjadi rujukan yang berguna dalam menyokong '
        'aspirasi dan hala tuju pembangunan agromakanan negara secara berterusan.')
    add_page_break(doc)


def _page_hakcipta(doc):
    """Copyright notice page."""
    doc.add_paragraph()
    add_body_text(doc, 'Hakcipta terpelihara / All rights reserved.', bold=True)
    add_body_text(doc,
        'Tiada bahagian daripada terbitan ini boleh diterbitkan semula, disimpan untuk '
        'pengeluaran atau ditukar dalam apa-apa bentuk atau alat apa jua pun kecuali setelah '
        'mendapat kebenaran daripada FAMA. Pengguna yang mengeluarkan sebarang maklumat '
        'dari terbitan ini sama ada yang asal atau diolah semula hendaklah meletakkan kenyataan '
        'berikut:')
    add_body_text(doc, '"Sumber: Lembaga Pemasaran Pertanian Persekutuan".', italic=True)
    add_page_break(doc)


def _page_kata_pengantar(doc):
    """Kata Pengantar page."""
    add_custom_heading(doc, 'KATA PENGANTAR', level=1)
    add_body_text(doc, 'Assalamualaikum dan Salam Sejahtera')
    doc.add_paragraph()
    add_body_text(doc,
        'Laporan Kajian Sumber Bekalan dan Pasaran Setempat (Profiling) memaparkan statistik '
        'pengeluaran dan permintaan serta indikator kadar kebergantungan bagi komoditi agromakanan '
        'terpilih. Statistik dan indikator ini merupakan petunjuk penting bagi melihat kedudukan pertanian '
        'daerah terutama dalam menentukan jaminan bekalan makanan yang mencukupi.')
    add_body_text(doc,
        'Bahagian pertama penerbitan ini menerangkan pengenalan, objektif, skop dan metodologi kajian '
        'serta struktur pasukan pelaksana yang terlibat didalam menjayakan kajian ini. Bahagian kedua '
        'pula menerangkan ringkasan latar belakang dan infografik setiap daerah kajian yang dipilih '
        'manakala ringkasan penemuan hasil kajian dipaparkan di bahagian ketiga.')
    add_body_text(doc,
        'Pada bahagian keempat memaparkan dapatan kajian meliputi demografi responden atau '
        'peniaga dan maklumat outlet/premis perniagaan yang terlibat di dalam urusniaga komoditi '
        'agromakanan segar di setiap daerah yang dikaji. Manakala bahagian seterusnya memuatkan '
        'jadual terperinci berkaitan kuantiti bekalan, sumber bekalan dan saluran pasaran bagi melihat '
        'sesuatu komoditi utama yang diniagakan disetiap peringkat samaada pengeluar atau pemasar.')
    add_body_text(doc,
        'Penerbitan ini diharap dapat membantu pihak pengurusan atasan Lembaga Pemasaran '
        'Pertanian Persekutuan (FAMA) dalam menilai situasi semasa dan merancang pembangunan '
        'sektor pemasaran industri agromakanan segar untuk kemajuan negara dan kesejahteraan rakyat.')
    doc.add_paragraph()
    p = doc.add_paragraph()
    run = p.add_run('DR. SHAHIIDA BINTI MUSA')
    run.font.bold = True
    run.font.name = FONT_MAIN
    p = doc.add_paragraph()
    run = p.add_run('Pengarah Kanan')
    run.font.name = FONT_MAIN
    p = doc.add_paragraph()
    run = p.add_run('Bahagian Risikan Dan Pemodenan Pasaran')
    run.font.name = FONT_MAIN
    p = doc.add_paragraph()
    run = p.add_run('Lembaga Pemasaran Pertanian Persekutuan (FAMA)')
    run.font.name = FONT_MAIN
    add_page_break(doc)


def _page_isi_kandungan(doc):
    """Table of contents page."""
    add_custom_heading(doc, 'Isi Kandungan', level=1)
    toc_items = [
        ('Kata Pengantar', 'i'),
        ('Isi Kandungan', 'ii-iii'),
        ('Senarai Rajah', 'iv-viii'),
        ('Senarai Jadual', 'ix-xiv'),
        ('Senarai Lampiran', 'xiv'),
        ('1.0 Pengenalan', '1-5'),
        ('2.0 Latar Belakang', '6-8'),
        ('3.0 Ringkasan Penemuan', '9-11'),
        ('4.0 Dapatan Kajian', '12-72'),
        ('    Bahagian A: Demografi Pemasar', ''),
        ('    Bahagian B: Maklumat Outlet/Premis Perniagaan', ''),
        ('    Bahagian C: Maklumat Bekalan Peringkat Peruncit', ''),
        ('    Bahagian D: Maklumat Bekalan Peringkat Pemborong', ''),
        ('    Bahagian E: Maklumat Bekalan Peringkat Pengendali PPL', ''),
        ('    Bahagian F: Maklumat Bekalan Peringkat Pengumpul/Peraih', ''),
        ('    Bahagian G: Maklumat Bekalan Peringkat Pengangkut', ''),
        ('    Bahagian H: Maklumat Bekalan Peringkat Pengeksport', ''),
        ('    Bahagian I: Maklumat Bekalan Peringkat Pengimport', ''),
        ('5.0 Rumusan', ''),
        ('6.0 Lampiran', ''),
        ('7.0 Sorotan', ''),
    ]
    for item, page in toc_items:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(item)
        run.font.size = Pt(11)
        run.font.name = FONT_MAIN
        if not item.startswith('    '):
            run.font.bold = True
        if page:
            run2 = p.add_run(f'  {"." * 40}  {page}')
            run2.font.size = Pt(10)
            run2.font.name = FONT_MAIN
    add_page_break(doc)


# ================================================================
# 1.0 PENGENALAN
# ================================================================

def _section_pengenalan(doc, daerah, negeri):
    """Section 1.0 Pengenalan."""
    add_custom_heading(doc, '1.0 Pengenalan', level=1)

    add_body_text(doc,
        f'Kajian Bekalan dan Pasaran Setempat (Profiling) Daerah {daerah} adalah '
        'salah satu kajian di bawah Projek Kajian Pemerkasaan Maklumat Pasaran Agromakanan '
        'yang mensasarkan setiap daerah di seluruh negara. Tujuan kajian dijalankan adalah '
        'untuk mendapatkan maklumat komprehensif berkenaan pengeluaran, pemasaran serta '
        'permintaan komoditi terpilih (demand & supply) bagi sesuatu daerah.')

    add_body_text(doc,
        'Maklumat berkenaan pengeluaran dan pemasaran serta permintaan komoditi terpilih '
        'bagi sesuatu kawasan adalah sangat terhad. Justeru perancangan pengeluaran dan '
        'pasaran bagi memenuhi keperluan setempat sukar dilaksanakan.')

    add_custom_heading(doc, '1.2 Objektif Kajian', level=2)
    add_body_text(doc, '1. Mengenalpasti jenis dan kuantiti komoditi agromakanan segar utama yang diniagakan serta keutamaan pasaran.')
    add_body_text(doc, '2. Mengenalpasti keperluan yang diperlukan oleh pasaran setempat bagi agromakanan segar utama.')
    add_body_text(doc, '3. Mengetahui lokasi sumber bekalan dan saluran bekalan (in-flow bekalan).')
    add_body_text(doc, '4. Mengetahui lokasi jualan dan peratusan (out-flow) agromakanan segar bagi sesuatu daerah.')

    add_custom_heading(doc, '1.3 Skop Kajian', level=2)
    add_body_text(doc, 'Komoditi Agromakanan Segar: Sayur-sayuran, Buah-buahan, Tanaman Kontan, Ternakan, Hasilan Ternakan.')
    add_body_text(doc,
        'Kumpulan Sasaran: Pemasar - merujuk kepada individu, kumpulan, atau entiti yang '
        'berfungsi sebagai pengantara dalam rantaian bekalan (Peruncit, Pemborong, '
        'Pengumpul/Peraih, Pengangkut, Pengeksport, Pengimport, Pengendali PPL).')

    add_page_break(doc)


# ================================================================
# 3.0 RINGKASAN PENEMUAN
# ================================================================

def _section_ringkasan(doc, data):
    """Section 3.0 Ringkasan Penemuan."""
    add_custom_heading(doc, '3.0 Ringkasan Penemuan', level=1)

    demo = data['demografi']
    keperluan = data['keperluan_bekalan']
    saluran = data['saluran_pasaran']

    add_custom_heading(doc, 'Statistik Utama', level=2)
    add_body_text(doc, f'Jumlah Responden: {demo["total_responden"]} Orang')
    add_body_text(doc, f'Purata Nilai Jualan: RM{format_number(demo["purata_jualan"])} Sebulan')

    # Kuantiti Bekalan per jenis pemasar
    add_custom_heading(doc, 'Kuantiti Bekalan', level=2)
    headers = ['Jenis Pemasar', 'Bil. Responden', 'Kuantiti Bekalan (Kg/tahun)']
    rows = []
    total_bekalan = 0
    for jenis, info in sorted(keperluan.items()):
        rows.append([jenis, format_number(info['bil_responden']),
                    format_number(info['total_bekalan'])])
        total_bekalan += info['total_bekalan']
    rows.append(['JUMLAH', format_number(demo['total_responden']),
                format_number(total_bekalan)])
    add_styled_table(doc, headers, rows, number_cols=[1, 2])

    # Saluran Pasaran summary cross-tab
    add_custom_heading(doc, 'Saluran Pasaran', level=2)
    headers2 = ['Jenis Pemasar', 'Dalam Negeri (Kg)', 'Luar Negeri (Kg)', 'Luar Negara (Kg)', 'Jumlah (Kg)']
    rows2 = []
    grand_dn = 0
    grand_ln = 0
    grand_lneg = 0
    for jenis, info in sorted(saluran.items()):
        lokasi = info.get('by_lokasi', {})
        dn = lokasi.get('Dalam Negeri', 0)
        ln = lokasi.get('Luar Negeri', 0)
        lneg = lokasi.get('Luar Negara', 0)
        total_j = dn + ln + lneg
        grand_dn += dn
        grand_ln += ln
        grand_lneg += lneg
        rows2.append([jenis, format_number(dn), format_number(ln),
                     format_number(lneg), format_number(total_j)])
    grand_total = grand_dn + grand_ln + grand_lneg
    rows2.append(['JUMLAH', format_number(grand_dn), format_number(grand_ln),
                 format_number(grand_lneg), format_number(grand_total)])
    add_styled_table(doc, headers2, rows2, number_cols=[1, 2, 3, 4])

    add_page_break(doc)


# ================================================================
# 4.0 DAPATAN KAJIAN
# ================================================================

def _section_dapatan(doc, data):
    """Section 4.0 Dapatan Kajian."""
    add_custom_heading(doc, '4.0 Dapatan Kajian', level=1)

    demo = data['demografi']
    total = demo['total_responden']

    # === BAHAGIAN A: DEMOGRAFI ===
    _bahagian_demografi(doc, demo, total)

    # === BAHAGIAN B: OUTLET/PREMIS ===
    _bahagian_outlet(doc, demo, total)

    # === BAHAGIAN C-I: MAKLUMAT BEKALAN PER JENIS PEMASAR ===
    _bahagian_bekalan(doc, data)


def _bahagian_demografi(doc, demo, total):
    """Bahagian A: Demografi Pemasar."""
    add_custom_heading(doc, 'Bahagian A : Demografi Pemasar', level=2)

    # 1. Kategori Responden
    add_numbered_heading(doc, '1', 'Kategori Responden')
    kat_resp = {k: v for k, v in demo['kategori_responden'].items() if k}
    if kat_resp:
        top_kat = max(kat_resp.items(), key=lambda x: x[1])
        add_body_text(doc,
            f'Jumlah keseluruhan responden adalah seramai {total} orang, dan daripada '
            f'jumlah tersebut seramai {top_kat[1]} orang ({format_percentage(top_kat[1], total)}) '
            f'adalah {top_kat[0].lower()} dan selebihnya adalah kategori lain.')
    chart = create_pie_chart(kat_resp, 'Rajah: Kategori Responden')
    add_chart_to_doc(doc, chart)

    # 2. Jantina
    add_numbered_heading(doc, '2', 'Jantina')
    jantina = {k: v for k, v in demo['jantina'].items() if k}
    if jantina:
        lelaki = jantina.get('Lelaki', 0)
        perempuan = jantina.get('Perempuan', 0)
        add_body_text(doc,
            f'Berdasarkan analisis, didapati responden lelaki adalah seramai {lelaki} orang '
            f'({format_percentage(lelaki, total)}) dan perempuan pula {perempuan} orang '
            f'({format_percentage(perempuan, total)}).')
    chart = create_pie_chart(jantina, 'Rajah: Jantina')
    add_chart_to_doc(doc, chart)

    # 3. Bangsa/Etnik
    add_numbered_heading(doc, '3', 'Bangsa/Etnik')
    bangsa = {k: v for k, v in demo['bangsa'].items() if k}
    if bangsa:
        top_b = max(bangsa.items(), key=lambda x: x[1])
        add_body_text(doc,
            f'Dapatan kajian menunjukkan majoriti responden diwakili oleh bangsa {top_b[0]} '
            f'iaitu seramai {top_b[1]} orang ({format_percentage(top_b[1], total)}).')
    chart = create_pie_chart(bangsa, 'Rajah: Bangsa/Etnik')
    add_chart_to_doc(doc, chart)

    # 4. Umur
    add_numbered_heading(doc, '4', 'Umur')
    umur = demo['umur']
    # Find dominant age group
    mid_age = sum(v for k, v in umur.items() if '31' in k or '41' in k or '51' in k)
    add_body_text(doc,
        f'Hasil analisis menunjukkan bahawa majoriti responden diwakili oleh golongan '
        f'pertengahan umur yang berusia antara 31-60 tahun iaitu seramai {mid_age} orang '
        f'({format_percentage(mid_age, total)}).')
    chart = create_bar_chart(umur, 'Rajah: Umur Responden')
    add_chart_to_doc(doc, chart)

    # 5. Tahap Pendidikan
    add_numbered_heading(doc, '5', 'Tahap Pendidikan')
    pendidikan = {k: v for k, v in demo['pendidikan'].items() if k and v > 0}
    if pendidikan:
        top_p = max(pendidikan.items(), key=lambda x: x[1])
        add_body_text(doc,
            f'Seramai {top_p[1]} orang ({format_percentage(top_p[1], total)}) responden '
            f'mempunyai tahap pendidikan tertinggi di peringkat {top_p[0]}.')
    chart = create_bar_chart(pendidikan, 'Rajah: Tahap Pendidikan')
    add_chart_to_doc(doc, chart)

    # 6. Status Perkahwinan
    add_numbered_heading(doc, '6', 'Status Perkahwinan')
    kahwin = {k: v for k, v in demo['status_kahwin'].items() if k}
    if kahwin:
        top_k = max(kahwin.items(), key=lambda x: x[1])
        add_body_text(doc,
            f'Berdasarkan status perkahwinan responden, didapati majoriti '
            f'{format_percentage(top_k[1], total)} ({top_k[1]} orang) responden '
            f'telah {top_k[0].lower()}.')
    chart = create_pie_chart(kahwin, 'Rajah: Status Perkahwinan')
    add_chart_to_doc(doc, chart)

    add_page_break(doc)


def _bahagian_outlet(doc, demo, total):
    """Bahagian B: Maklumat Outlet / Premis Perniagaan."""
    add_custom_heading(doc, 'Bahagian B : Maklumat Outlet / Premis Perniagaan', level=2)

    # 7. Jenis Pemasar
    add_numbered_heading(doc, '7', 'Jenis Pemasar')
    jp = {k: v for k, v in demo['jenis_pemasar'].items() if k and v > 0}
    if jp:
        # Count peruncit total
        peruncit_total = sum(v for k, v in jp.items() if 'Peruncit' in k)
        add_body_text(doc,
            f'Hasil kajian mendapati majoriti besar responden iaitu '
            f'{format_percentage(peruncit_total, total)} adalah daripada kumpulan Peruncit.')
    chart = create_bar_chart(jp, 'Rajah: Jenis Pemasar')
    add_chart_to_doc(doc, chart)

    # 8. Jenis Premis
    add_numbered_heading(doc, '8', 'Jenis Premis')
    premis = {k: v for k, v in demo['jenis_premis'].items() if k and v > 0}
    if premis:
        top_premis = max(premis.items(), key=lambda x: x[1])
        add_body_text(doc,
            f'Didapati kebanyakan responden menjalankan operasi mereka di premis '
            f'{top_premis[0]} iaitu seramai {top_premis[1]} orang '
            f'({format_percentage(top_premis[1], total)}).')
    chart = create_pie_chart(premis, 'Rajah: Jenis Premis')
    add_chart_to_doc(doc, chart)

    # 11. Status Penglibatan
    add_numbered_heading(doc, '11', 'Status Penglibatan Perniagaan')
    status = {k: v for k, v in demo['status_perniagaan'].items() if k and v > 0}
    if status:
        top_s = max(status.items(), key=lambda x: x[1])
        add_body_text(doc,
            f'Majoriti {format_percentage(top_s[1], total)} responden merupakan '
            f'peniaga {top_s[0].lower()} iaitu mewakili {top_s[1]} orang.')
    chart = create_pie_chart(status, 'Rajah: Status Penglibatan Perniagaan')
    add_chart_to_doc(doc, chart)

    # 12. Tempoh Penglibatan
    add_numbered_heading(doc, '12', 'Tempoh Penglibatan')
    tempoh = demo['tempoh_libat']
    short_term = tempoh.get('5 Tahun dan ke bawah', 0) + tempoh.get('6-10 Tahun', 0)
    add_body_text(doc,
        f'Didapati seramai {short_term} orang ({format_percentage(short_term, total)}) '
        f'responden merupakan individu yang baru menceburi bidang perniagaan '
        f'dengan tempoh pengalaman 10 tahun ke bawah.')
    chart = create_bar_chart(tempoh, 'Rajah: Tempoh Penglibatan')
    add_chart_to_doc(doc, chart)

    # 13. Warisan
    add_numbered_heading(doc, '13', 'Status Warisan Perniagaan')
    warisan = {k: v for k, v in demo['warisan'].items() if k}
    ya_count = warisan.get('YA', 0)
    tidak_count = warisan.get('TIDAK', 0)
    if ya_count or tidak_count:
        add_body_text(doc,
            f'Daripada responden yang ditemubual, didapati {ya_count} orang '
            f'({format_percentage(ya_count, total)}) daripadanya telah mewarisi '
            f'perniagaan daripada keluarga.')
    chart = create_pie_chart(warisan, 'Rajah: Status Warisan Perniagaan')
    add_chart_to_doc(doc, chart)

    # 16. Purata Nilai Jualan
    add_numbered_heading(doc, '16', 'Purata Nilai Jualan')
    add_body_text(doc,
        f'Nilai jualan bulanan responden mencatatkan antara '
        f'RM{format_number(demo["min_jualan"])} hingga RM{format_number(demo["max_jualan"])} '
        f'dengan purata bulanan sebanyak RM{format_number(demo["purata_jualan"])}.')

    # 17. Bilangan Pekerja
    add_numbered_heading(doc, '17', 'Bilangan Pekerja')
    pekerja_t = demo['pekerja_tempatan']
    pekerja_a = demo['pekerja_asing']
    total_p = pekerja_t + pekerja_a
    if total_p > 0:
        add_body_text(doc,
            f'Seramai {format_number(total_p)} orang telah digajikan oleh responden dan '
            f'{format_percentage(pekerja_t, total_p)} ({format_number(pekerja_t)} orang) '
            f'daripadanya merupakan pekerja tempatan dan selebihnya adalah pekerja asing.')
    pekerja_data = {'Pekerja Tempatan': pekerja_t, 'Pekerja Asing': pekerja_a}
    chart = create_pie_chart(pekerja_data, 'Rajah: Bilangan Pekerja')
    add_chart_to_doc(doc, chart)

    # 18. Kekerapan
    add_numbered_heading(doc, '18', 'Kekerapan Beroperasi Seminggu')
    kek = {k: v for k, v in demo['kekerapan'].items() if k and v > 0}
    if kek:
        top_kek = max(kek.items(), key=lambda x: x[1])
        add_body_text(doc,
            f'Dapatan kajian menunjukkan operasi perniagaan bagi {top_kek[1]} orang '
            f'({format_percentage(top_kek[1], total)}) responden dijalankan {top_kek[0].lower()}.')
    chart = create_pie_chart(kek, 'Rajah: Kekerapan Beroperasi Seminggu')
    add_chart_to_doc(doc, chart)

    add_page_break(doc)


def _bahagian_bekalan(doc, data):
    """Generate Bahagian C-I: Bekalan per jenis pemasar."""
    keperluan = data['keperluan_bekalan']
    sumber = data['sumber_bekalan']
    saluran = data['saluran_pasaran']

    # Group by bahagian letter
    grouped_kep = defaultdict(lambda: {'total_bekalan': 0, 'by_kategori': {}, 'by_jenis': {}, 'bil_responden': 0})
    grouped_smb = defaultdict(lambda: {'by_sumber': {}, 'by_lokasi': {}, 'total': 0})
    grouped_sal = defaultdict(lambda: {'by_saluran': {}, 'by_lokasi': {}, 'total': 0})

    for jenis, info in keperluan.items():
        letter = BAHAGIAN_MAP.get(jenis, 'C')
        g = grouped_kep[letter]
        g['total_bekalan'] += info['total_bekalan']
        g['bil_responden'] += info['bil_responden']
        for k, v in info['by_kategori'].items():
            g['by_kategori'][k] = g['by_kategori'].get(k, 0) + v
        for k, v in info['by_jenis'].items():
            g['by_jenis'][k] = g['by_jenis'].get(k, 0) + v

    for jenis, info in sumber.items():
        letter = BAHAGIAN_MAP.get(jenis, 'C')
        g = grouped_smb[letter]
        g['total'] += info['total']
        for k, v in info['by_sumber'].items():
            g['by_sumber'][k] = g['by_sumber'].get(k, 0) + v
        for k, v in info['by_lokasi'].items():
            g['by_lokasi'][k] = g['by_lokasi'].get(k, 0) + v

    for jenis, info in saluran.items():
        letter = BAHAGIAN_MAP.get(jenis, 'C')
        g = grouped_sal[letter]
        g['total'] += info['total']
        for k, v in info['by_saluran'].items():
            g['by_saluran'][k] = g['by_saluran'].get(k, 0) + v
        for k, v in info['by_lokasi'].items():
            g['by_lokasi'][k] = g['by_lokasi'].get(k, 0) + v

    # Generate each bahagian
    for letter in ['C', 'D', 'E', 'F', 'G', 'H', 'I']:
        kep = grouped_kep.get(letter)
        smb = grouped_smb.get(letter)
        sal = grouped_sal.get(letter)

        if not kep or kep['total_bekalan'] == 0:
            continue

        name = BAHAGIAN_NAMES[letter]
        _single_bekalan_section(doc, letter, name, kep, smb, sal)


def _single_bekalan_section(doc, letter, name, keperluan, sumber, saluran):
    """Generate a single bekalan section for one jenis pemasar."""
    add_page_break(doc)
    add_custom_heading(doc, f'Bahagian {letter} : Maklumat Bekalan Peringkat {name}', level=2)

    bil = keperluan['bil_responden']
    add_body_text(doc, f'Jumlah {name}: {bil} orang', bold=True)

    total_bek = keperluan['total_bekalan']

    # --- C1: Kuantiti Bekalan ---
    add_custom_heading(doc, f'{letter}1 - Maklumat Kuantiti Bekalan', level=3)

    add_body_text(doc,
        f'Daripada hasil kajian mendapati jumlah keseluruhan kuantiti bekalan {name} '
        f'adalah sebanyak {format_number(total_bek)} Kg.')

    by_kategori = keperluan['by_kategori']
    if by_kategori:
        top_kat = max(by_kategori.items(), key=lambda x: x[1])
        add_body_text(doc,
            f'Dan daripada jumlah tersebut {top_kat[0]} adalah komoditi paling tinggi '
            f'dibekalkan iaitu sebanyak {format_number(top_kat[1])} Kg '
            f'({format_percentage(top_kat[1], total_bek)}).')

        headers = ['Kategori Komoditi', 'Kuantiti (Kg)', 'Peratusan (%)']
        rows = []
        for kat, val in sorted(by_kategori.items(), key=lambda x: x[1], reverse=True):
            rows.append([kat, format_number(val), format_percentage(val, total_bek)])
        rows.append(['JUMLAH', format_number(total_bek), '100%'])
        add_styled_table(doc, headers, rows,
                         caption=f'Jadual: Kuantiti Bekalan Mengikut Kategori Komoditi Peringkat {name}',
                         number_cols=[1, 2])

        chart = create_pie_chart(by_kategori,
                                f'Rajah: Kuantiti Bekalan Mengikut Kategori Komoditi Peringkat {name}')
        add_chart_to_doc(doc, chart)

    # Top jenis komoditi
    by_jenis = keperluan.get('by_jenis', {})
    if by_jenis:
        headers = ['Jenis Komoditi', 'Kuantiti (Kg)', 'Peratusan (%)']
        rows = []
        for jenis, val in sorted(by_jenis.items(), key=lambda x: x[1], reverse=True)[:15]:
            rows.append([jenis, format_number(val), format_percentage(val, total_bek)])
        add_styled_table(doc, headers, rows,
                         caption=f'Jadual: Kuantiti Bekalan Mengikut Jenis Komoditi Peringkat {name}',
                         number_cols=[1, 2])

    # --- C2: Sumber Bekalan ---
    if sumber and sumber['total'] > 0:
        add_custom_heading(doc, f'{letter}2 - Maklumat Sumber Bekalan', level=3)

        total_sumber = sumber['total']
        by_sumber = sumber['by_sumber']
        by_lokasi = sumber['by_lokasi']

        if by_sumber:
            top_s = max(by_sumber.items(), key=lambda x: x[1])
            add_body_text(doc,
                f'Berdasarkan maklumat sumber bekalan, kategori pembekal yang mencatatkan '
                f'sumber bekalan tertinggi di peringkat {name} ialah {top_s[0]}, dengan jumlah '
                f'sebanyak {format_number(top_s[1])} Kg ({format_percentage(top_s[1], total_sumber)}).')

            headers = ['Kategori Pembekal', 'Kuantiti (Kg)', 'Peratusan (%)']
            rows = []
            for s, val in sorted(by_sumber.items(), key=lambda x: x[1], reverse=True):
                rows.append([s, format_number(val), format_percentage(val, total_sumber)])
            rows.append(['JUMLAH', format_number(total_sumber), '100%'])
            add_styled_table(doc, headers, rows,
                             caption=f'Jadual: Sumber Bekalan Peringkat {name}',
                             number_cols=[1, 2])

            chart = create_pie_chart(by_sumber, f'Rajah: Sumber Bekalan Peringkat {name}')
            add_chart_to_doc(doc, chart)

        if by_lokasi:
            total_lok = sum(by_lokasi.values())
            dn = by_lokasi.get('Dalam Negeri', 0)
            ln = by_lokasi.get('Luar Negeri', 0)
            lneg = by_lokasi.get('Luar Negara', 0)

            add_body_text(doc,
                f'Berdasarkan maklumat lokasi sumber bekalan, didapati sebanyak '
                f'{format_number(ln)} Kg ({format_percentage(ln, total_lok)}) bekalan '
                f'diambil dari luar negeri. Manakala {format_number(dn)} Kg '
                f'({format_percentage(dn, total_lok)}) pula merupakan bekalan tempatan.')

            headers = ['Lokasi Sumber', 'Kuantiti (Kg)', 'Peratusan (%)']
            rows = []
            for lok, val in sorted(by_lokasi.items(), key=lambda x: x[1], reverse=True):
                rows.append([lok, format_number(val), format_percentage(val, total_lok)])
            rows.append(['JUMLAH', format_number(total_lok), '100%'])
            add_styled_table(doc, headers, rows,
                             caption=f'Jadual: Lokasi Sumber Bekalan Peringkat {name}',
                             number_cols=[1, 2])

            chart = create_pie_chart(by_lokasi, f'Rajah: Lokasi Sumber Bekalan Peringkat {name}')
            add_chart_to_doc(doc, chart)

    # --- C3: Saluran Pasaran ---
    if saluran and saluran['total'] > 0:
        add_custom_heading(doc, f'{letter}3 - Maklumat Saluran Pasaran', level=3)

        total_sal = saluran['total']
        by_saluran = saluran['by_saluran']
        by_lokasi = saluran['by_lokasi']

        if by_saluran:
            top_sal = max(by_saluran.items(), key=lambda x: x[1])
            add_body_text(doc,
                f'Berdasarkan maklumat saluran pasaran didapati bekalan para {name} '
                f'dipasarkan terutamanya kepada {top_sal[0]} sebanyak '
                f'{format_number(top_sal[1])} Kg ({format_percentage(top_sal[1], total_sal)}).')

            headers = ['Saluran Pasaran', 'Kuantiti (Kg)', 'Peratusan (%)']
            rows = []
            for s, val in sorted(by_saluran.items(), key=lambda x: x[1], reverse=True):
                rows.append([s, format_number(val), format_percentage(val, total_sal)])
            rows.append(['JUMLAH', format_number(total_sal), '100%'])
            add_styled_table(doc, headers, rows,
                             caption=f'Jadual: Saluran Pasaran Peringkat {name}',
                             number_cols=[1, 2])

            chart = create_pie_chart(by_saluran, f'Rajah: Saluran Pasaran Peringkat {name}')
            add_chart_to_doc(doc, chart)

        if by_lokasi:
            total_lok = sum(by_lokasi.values())
            dn = by_lokasi.get('Dalam Negeri', 0)

            add_body_text(doc,
                f'Hasil kajian juga menunjukkan hampir keseluruhan bekalan di peringkat '
                f'{name} adalah untuk pasaran dalam negeri iaitu sebanyak '
                f'{format_number(dn)} Kg ({format_percentage(dn, total_lok)}).')

            headers = ['Lokasi Pasaran', 'Kuantiti (Kg)', 'Peratusan (%)']
            rows = []
            for lok, val in sorted(by_lokasi.items(), key=lambda x: x[1], reverse=True):
                rows.append([lok, format_number(val), format_percentage(val, total_lok)])
            rows.append(['JUMLAH', format_number(total_lok), '100%'])
            add_styled_table(doc, headers, rows,
                             caption=f'Jadual: Lokasi Saluran Pasaran Peringkat {name}',
                             number_cols=[1, 2])

            chart = create_pie_chart(by_lokasi, f'Rajah: Lokasi Saluran Pasaran Peringkat {name}')
            add_chart_to_doc(doc, chart)


# ================================================================
# 5.0 RUMUSAN
# ================================================================

def _section_rumusan(doc, data):
    """Section 5.0 Rumusan."""
    add_page_break(doc)
    add_custom_heading(doc, '5.0 Rumusan', level=1)

    daerah = data['daerah']
    negeri = data['negeri']
    tahun = data['tahun']
    demo = data['demografi']
    keperluan = data['keperluan_bekalan']
    saluran = data['saluran_pasaran']

    total_responden = demo['total_responden']
    total_bekalan = sum(info['total_bekalan'] for info in keperluan.values())
    purata_jualan = demo['purata_jualan']

    # Paragraph 1
    add_body_text(doc,
        f'Kajian Bekalan dan Pasaran Setempat (Profiling) Peringkat Pemasar Daerah {daerah}, '
        f'{negeri} Tahun {tahun} telah dijalankan oleh Bahagian Risikan dan Pemodenan Pasaran '
        f'dengan penglibatan seramai {total_responden} orang responden pemasar. Kajian ini '
        f'bertujuan untuk mengenalpasti maklumat bekalan, sumber bekalan serta saluran pasaran '
        f'komoditi agromakanan segar utama di daerah ini.')

    # Paragraph 2
    add_body_text(doc,
        f'Hasil kajian mendapati jumlah keseluruhan kuantiti bekalan pemasar di daerah {daerah} '
        f'adalah sebanyak {format_kg_to_mt(total_bekalan)} MT setahun dengan purata nilai jualan '
        f'sebanyak RM{format_number(purata_jualan)} sebulan.')

    # Paragraph 3: Top kategori
    all_kategori = {}
    for info in keperluan.values():
        for k, v in info['by_kategori'].items():
            all_kategori[k] = all_kategori.get(k, 0) + v

    if all_kategori:
        top_kat = max(all_kategori.items(), key=lambda x: x[1])
        add_body_text(doc,
            f'Komoditi {top_kat[0]} adalah yang paling tinggi dibekalkan dengan jumlah '
            f'{format_number(top_kat[1])} Kg ({format_percentage(top_kat[1], total_bekalan)}) '
            f'daripada jumlah keseluruhan bekalan.')

    # Paragraph 4: Lokasi saluran
    all_lokasi = {}
    for info in saluran.values():
        for lok, val in info.get('by_lokasi', {}).items():
            all_lokasi[lok] = all_lokasi.get(lok, 0) + val

    if all_lokasi:
        total_lok = sum(all_lokasi.values())
        dalam_negeri = all_lokasi.get('Dalam Negeri', 0)
        add_body_text(doc,
            f'Dari segi saluran pasaran, sebanyak {format_percentage(dalam_negeri, total_lok)} '
            f'({format_kg_to_mt(dalam_negeri)} MT) bekalan dipasarkan di dalam negeri, '
            f'mencerminkan aktiviti pemasaran yang aktif dalam menyokong keterjaminan '
            f'makanan di peringkat daerah dan negeri.')
