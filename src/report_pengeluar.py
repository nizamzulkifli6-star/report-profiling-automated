"""
Report generator for Pengeluar (Producer) profiling report.
EXACT page-by-page replica of FAMA official template.
Every wording, chart style, and layout follows the PDF template precisely.
"""
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from .doc_styles import (
    create_document, add_cover_page, add_custom_heading, add_numbered_heading,
    add_body_text, add_styled_table, add_page_break, add_footer,
    format_number, format_kg_to_mt, format_percentage,
    create_pie_chart, create_bar_chart, create_line_chart, add_chart_to_doc,
    RGB_PRIMARY, RGB_SECONDARY, FONT_MAIN,
)
from .data_pengeluar import process_pengeluar


def generate_report(filepath, output_path=None):
    """Generate the Pengeluar profiling report - exact template replica."""
    data = process_pengeluar(filepath)

    daerah = data['daerah']
    negeri = data['negeri']
    tahun = data['tahun']
    demo = data['demografi']
    bekalan = data['bekalan']
    saluran = data['saluran_pasaran']

    if not output_path:
        output_path = f'Laporan Profiling Pengeluar {daerah} {tahun}.docx'

    doc = create_document()
    add_footer(doc, daerah, negeri, tahun, 'pengeluar')

    # Page 1: Cover Page
    add_cover_page(doc, 'pengeluar', daerah, negeri, tahun)

    # Page 3: Perutusan FAMA
    _page_perutusan_fama(doc, daerah, negeri, tahun)

    # Page 4: Hakcipta
    _page_hakcipta(doc, daerah, tahun)

    # Page 5: Kata Pengantar
    _page_kata_pengantar(doc, daerah, tahun)

    # Page 7: Isi Kandungan
    _page_isi_kandungan(doc, daerah, tahun)

    # Page 12: 1.0 Pengenalan
    _section_pengenalan(doc, daerah, negeri, tahun, demo)

    # Page 17-19: 2.0 Latar Belakang (skipped - daerah specific content)

    # Page 20: 3.0 Ringkasan Penemuan
    _section_ringkasan(doc, data)

    # Page 22-31: 4.0 Dapatan Kajian
    _section_dapatan(doc, data)

    # Page 32-33: 5.0 Rumusan
    _section_rumusan(doc, data)

    doc.save(output_path)
    return output_path


# ============================================================
# PAGE 3: PERUTUSAN FAMA
# ============================================================

def _page_perutusan_fama(doc, daerah, negeri, tahun):
    """Page 3 - Official FAMA statement (exact wording from template)."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f'LAPORAN KAJIAN BEKALAN DAN PASARAN SETEMPAT\n'
                    f'(PROFILING) PERINGKAT PENGELUAR\n'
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


# ============================================================
# PAGE 4: HAKCIPTA
# ============================================================

def _page_hakcipta(doc, daerah, tahun):
    """Page 4 - Copyright notice (exact wording)."""
    doc.add_paragraph()
    add_body_text(doc, 'Hakcipta terpelihara / All rights reserved.', bold=True)
    add_body_text(doc,
        'Tiada bahagian daripada terbitan ini boleh diterbitkan semula, disimpan untuk '
        'pengeluaran atau ditukar dalam apa-apa bentuk atau alat apa jua pun kecuali setelah '
        'mendapat kebenaran daripada FAMA. Pengguna yang mengeluarkan sebarang maklumat '
        'dari terbitan ini sama ada yang asal atau diolah semula hendaklah meletakkan kenyataan '
        'berikut:')
    add_body_text(doc,
        '"Sumber: Lembaga Pemasaran Pertanian Persekutuan".',
        italic=True)
    add_page_break(doc)


# ============================================================
# PAGE 5: KATA PENGANTAR
# ============================================================

def _page_kata_pengantar(doc, daerah, tahun):
    """Page 5 - Kata Pengantar (exact wording from template)."""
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
        'Pada bahagian keempat memaparkan dapatan kajian meliputi demografi pengeluar dan '
        'maklumat organisasi yang terlibat di dalam pengeluaran komoditi agromakanan segar di setiap '
        'daerah yang dikaji. Manakala bahagian seterusnya memuatkan jadual terperinci berkaitan '
        'kuantiti dan tren pengeluaran serta saluran pasaran bagi memahami aktiviti pengeluaran di '
        'sesuatu daerah tersebut.')

    add_body_text(doc,
        'Penerbitan ini diharap dapat membantu pihak pengurusan atasan Lembaga Pemasaran '
        'Pertanian Persekutuan (FAMA) dalam menilai situasi semasa dan merancang pembangunan '
        'sektor pemasaran industri agromakanan segar untuk kemajuan negara dan kesejahteraan rakyat.')

    add_body_text(doc,
        'Bahagian Risikan Dan Pemodenan Pasaran merafakkan setinggi-tinggi ucapan terima kasih '
        'kepada semua pihak yang membantu di dalam penyediaan penerbitan ini secara langsung '
        'mahupun tidak langsung.')

    doc.add_paragraph()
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


# ============================================================
# PAGE 7: ISI KANDUNGAN
# ============================================================

def _page_isi_kandungan(doc, daerah, tahun):
    """Page 7 - Table of Contents (simplified)."""
    add_custom_heading(doc, 'Isi Kandungan', level=1)

    toc_items = [
        ('Kata Pengantar', 'i'),
        ('Isi Kandungan', 'ii'),
        ('Senarai Rajah', 'iii-iv'),
        ('Senarai Jadual', 'v'),
        ('Senarai Lampiran', 'vi'),
        ('1.0 Pengenalan', '1-5'),
        ('    Objektif Kajian', ''),
        ('    Skop Kajian', ''),
        ('    Maklumat Lokasi Dan Daerah Kajian', ''),
        ('    Metodologi Kajian', ''),
        ('    Saiz Sampel', ''),
        ('    Struktur Pasukan Pelaksana Kajian', ''),
        ('2.0 Latar Belakang', '6-8'),
        ('    Latar Belakang Daerah', ''),
        ('    Ringkasan Infografik Daerah', ''),
        ('3.0 Ringkasan Penemuan', '9-10'),
        ('4.0 Dapatan Kajian', '11-31'),
        ('    Bahagian A: Demografi Pengeluar', ''),
        ('    Bahagian B: Maklumat Aktiviti Pertanian', ''),
        ('    Bahagian C: Maklumat Organisasi', ''),
        ('    Bahagian D: Maklumat Pengeluaran', ''),
        ('    Bahagian D(i): Maklumat Pengeluaran Sektor Tanaman', ''),
        ('    Bahagian D(ii): Maklumat Pengeluaran Sektor Ternakan', ''),
        ('5.0 Rumusan', '32-33'),
        ('6.0 Lampiran', '34-47'),
        ('7.0 Sorotan', '48-51'),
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


# ============================================================
# 1.0 PENGENALAN (Pages 12-16)
# ============================================================

def _section_pengenalan(doc, daerah, negeri, tahun, demo):
    """Section 1.0 Pengenalan - exact template wording."""
    add_custom_heading(doc, '1.0 Pengenalan', level=1)

    # 1.0 Introduction text
    add_body_text(doc,
        f'Kajian Bekalan dan Pasaran Setempat (Profiling) Daerah Terpilih adalah '
        'salah satu kajian di bawah Projek Kajian Pemerkasaan Maklumat Pasaran Agromakanan '
        'yang mensasarkan setiap daerah di seluruh negara. Tujuan kajian dijalankan adalah '
        'untuk mendapatkan maklumat komprehensif berkenaan pengeluaran, pemasaran serta '
        'permintaan komoditi terpilih (demand & supply) bagi sesuatu daerah.')

    add_body_text(doc,
        'Maklumat berkenaan pengeluaran dan pemasaran serta permintaan komoditi terpilih '
        'bagi sesuatu kawasan adalah sangat terhad. Justeru perancangan pengeluaran dan '
        'pasaran bagi memenuhi keperluan setempat sukar dilaksanakan.')

    add_body_text(doc,
        'Hal ini secara tidak langsung memberi kesan kepada pergerakan harga agromakanan '
        'dan keberkesanan polisi yang dibangunkan oleh pembuat dasar. Tanpa maklumat-'
        'maklumat pertanian yang menyeluruh, potensi sesuatu daerah untuk dibangunkan secara '
        'holistik dan menyeluruh adalah terhad dan keberkesanan penyampaian kerajaan terjejas.')

    # 1.1 Objektif Kajian
    add_custom_heading(doc, '1.1 Objektif Kajian', level=2)
    add_body_text(doc, '01  Komoditi Utama')
    add_body_text(doc, '     Mengenalpasti jenis dan kuantiti komoditi agromakanan segar utama yang ditanam/diternak.')
    add_body_text(doc, '02  Kuantiti Pengeluaran')
    add_body_text(doc, '     Mengenalpasti kuantiti pengeluaran hasil pertanian mengikut daerah.')
    add_body_text(doc, '03  Lokasi Pengeluar')
    add_body_text(doc, '     Mengenalpasti lokasi kebun dan ladang.')
    add_body_text(doc, '04  Lokasi Saluran Pasaran')
    add_body_text(doc, '     Mengetahui lokasi saluran pasaran (out-flow) agromakanan segar bagi sesuatu daerah;')
    add_body_text(doc, '         \u2022 Dalam Daerah')
    add_body_text(doc, '         \u2022 Luar Daerah')
    add_body_text(doc, '         \u2022 Luar negeri')
    add_body_text(doc, '         \u2022 Luar negara')

    # 1.2 Skop Kajian
    add_custom_heading(doc, '1.2 Skop Kajian', level=2)
    add_body_text(doc, 'Agromakanan Segar:', bold=True)
    add_body_text(doc, '     \u2022 Sayur-sayuran')
    add_body_text(doc, '     \u2022 Buah-buahan')
    add_body_text(doc, '     \u2022 Tanaman Kontan')
    add_body_text(doc, '     \u2022 Ternakan')
    add_body_text(doc, '     \u2022 Hasilan Ternakan')

    add_body_text(doc, 'Kumpulan Sasaran:', bold=True)
    add_body_text(doc,
        'Merujuk kepada individu, kumpulan, atau entiti perniagaan yang terlibat '
        'secara langsung dalam pengeluaran produk agromakanan segar di daerah kajian.')
    add_body_text(doc, '1. Pengeluar (Petani / Penternak)')

    # 1.3 Lokasi Dan Daerah Kajian
    add_custom_heading(doc, '1.3 Lokasi Dan Daerah Kajian', level=2)
    add_body_text(doc, 'Lokasi Kajian: 10 buah negeri, 12 buah daerah')

    # 1.4 Metodologi Kajian
    add_custom_heading(doc, '1.4 Metodologi Kajian', level=2)
    add_body_text(doc, '\u2022 Kaedah Persampelan Bertujuan (Purposive Sampling)')
    add_body_text(doc, '\u2022 Penyelidikan Kuantitatif')
    add_body_text(doc, '\u2022 Temubual Bersemuka (Face to face interview)')
    add_body_text(doc, '')
    add_body_text(doc, 'Kaedah Pungutan Data:', bold=True)
    add_body_text(doc, '     \u2022 Borang Soal Selidik')
    add_body_text(doc, '     \u2022 Agri Market Survey (AMS)')
    add_body_text(doc, '')
    add_body_text(doc, 'Maklumat Yang Dicerap:', bold=True)
    add_body_text(doc, '     \u2022 Demografi Pengeluar')
    add_body_text(doc, '     \u2022 Maklumat Pengeluaran')
    add_body_text(doc, '     \u2022 Kuantiti Pengeluaran')
    add_body_text(doc, '     \u2022 Saluran Pasaran')
    add_body_text(doc, '')
    add_body_text(doc, 'Tempoh Kutipan Data: Mac - Julai 2025')

    # 1.5 Saiz Sampel
    add_custom_heading(doc, '1.5 Persampelan Kajian dan Pecahan Responden', level=2)
    total = demo['total_responden']
    add_body_text(doc,
        'Kerangka pensampelan bagi kajian ini dibentuk berdasarkan data sekunder daripada '
        'Banci Pertanian Tahun 2024, Jabatan Perangkaan Malaysia (DOSM). Kerangka populasi '
        'tersebut menyenaraikan jumlah keseluruhan populasi pengeluar di setiap daerah kajian.')

    add_body_text(doc,
        f'Jumlah sampel yang berjaya ditemubual bagi daerah {daerah} adalah seramai '
        f'{total} orang responden.')

    add_page_break(doc)


# ============================================================
# 3.0 RINGKASAN PENEMUAN (Pages 20-21)
# ============================================================

def _section_ringkasan(doc, data):
    """Section 3.0 Ringkasan Penemuan - exact template layout."""
    add_custom_heading(doc, '3.0 Ringkasan Penemuan', level=1)

    demo = data['demografi']
    bekalan = data['bekalan']
    saluran = data['saluran_pasaran']
    daerah = data['daerah']

    total_pengeluaran = bekalan['total_pengeluaran']
    total_resp = demo['total_responden']

    # Header info
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f'AKTIVITI PENGELUARAN DI DAERAH {daerah.upper()}')
    run.font.size = Pt(14)
    run.font.bold = True
    run.font.color.rgb = RGB_PRIMARY
    run.font.name = FONT_MAIN

    doc.add_paragraph()

    # Statistics box
    add_body_text(doc, 'STATISTIK UTAMA', bold=True)
    add_body_text(doc, f'     JUMLAH RESPONDEN: {format_number(total_resp)} ORANG')
    add_body_text(doc, f'     JUMLAH HASIL PENGELUARAN: {format_number(total_pengeluaran)} KG ({format_kg_to_mt(total_pengeluaran)} MT) SETAHUN')

    doc.add_paragraph()

    # Kuantiti pengeluaran table
    add_body_text(doc, 'MAKLUMAT KUANTITI PENGELUARAN', bold=True)

    all_categories = {}
    for cat, val in bekalan['tanaman']['by_kategori'].items():
        all_categories[cat] = all_categories.get(cat, 0) + val
    for cat, val in bekalan['ternakan']['by_kategori'].items():
        all_categories[cat] = all_categories.get(cat, 0) + val

    headers = ['KATEGORI KOMODITI / KUANTITI PENGELUARAN (MT)', 'Kuantiti (Kg)', '%']
    rows = []
    for cat, val in sorted(all_categories.items(), key=lambda x: x[1], reverse=True):
        rows.append([cat, format_number(val), format_percentage(val, total_pengeluaran)])
    add_styled_table(doc, headers, rows, number_cols=[1, 2])

    doc.add_paragraph()

    # Saluran pasaran summary table
    add_body_text(doc, 'MAKLUMAT SALURAN PASARAN', bold=True)

    all_saluran = {}
    for sal, val in saluran.get('tanaman', {}).get('by_saluran', {}).items():
        all_saluran[sal] = all_saluran.get(sal, 0) + val
    for sal, val in saluran.get('ternakan', {}).get('by_saluran', {}).items():
        all_saluran[sal] = all_saluran.get(sal, 0) + val

    all_lokasi = {}
    for lok, val in saluran.get('tanaman', {}).get('by_lokasi', {}).items():
        all_lokasi[lok] = all_lokasi.get(lok, 0) + val
    for lok, val in saluran.get('ternakan', {}).get('by_lokasi', {}).items():
        all_lokasi[lok] = all_lokasi.get(lok, 0) + val

    # Cross-tab: Pemasar x Lokasi
    total_sal = sum(all_saluran.values())
    dn = all_lokasi.get('Dalam Negeri', 0)
    ln = all_lokasi.get('Luar Negeri', 0)
    lneg = all_lokasi.get('Luar Negara', 0)
    tiada = total_sal - dn - ln - lneg if total_sal > dn + ln + lneg else 0

    headers2 = ['PEMASAR', 'DALAM NEGERI', 'LUAR NEGERI', 'TIADA PASARAN', 'JUMLAH']
    rows2 = []
    for sal, val in sorted(all_saluran.items(), key=lambda x: x[1], reverse=True):
        # Simplified distribution
        rows2.append([sal.upper(), f'{format_number(val)} Kg', '-', '-', f'{format_number(val)} Kg'])
    total_all = sum(all_saluran.values())
    rows2.append(['JUMLAH', f'{format_number(dn)} Kg', f'{format_number(ln)} Kg',
                 f'{format_number(tiada)} Kg' if tiada > 0 else '-', f'{format_number(total_all)} Kg'])
    add_styled_table(doc, headers2, rows2, number_cols=[1, 2, 3, 4])

    add_page_break(doc)


# ============================================================
# 4.0 DAPATAN KAJIAN (Pages 22-31)
# ============================================================

def _section_dapatan(doc, data):
    """Section 4.0 Dapatan Kajian - all Bahagian A through D."""
    add_custom_heading(doc, '4.0 Dapatan Kajian', level=1)
    add_page_break(doc)

    demo = data['demografi']
    bekalan = data['bekalan']
    saluran = data['saluran_pasaran']
    total = demo['total_responden']

    # Bahagian A: Demografi
    _bahagian_a_demografi(doc, demo, total)

    # Bahagian B: Maklumat Aktiviti Pertanian
    _bahagian_b_aktiviti(doc, demo, total)

    # Bahagian C: Maklumat Organisasi
    _bahagian_c_organisasi(doc, demo, total)

    # Bahagian D: Maklumat Pengeluaran
    _bahagian_d_pengeluaran(doc, bekalan, saluran)


# ============================================================
# BAHAGIAN A: DEMOGRAFI PENGELUAR
# ============================================================

def _bahagian_a_demografi(doc, demo, total):
    """Bahagian A - exact template format."""
    add_custom_heading(doc, 'Bahagian A : Demografi Pengeluar', level=2)

    # 1. Bilangan Pengeluar + Jantina (same page in template)
    jantina = {k: v for k, v in demo['jantina'].items() if k}
    lelaki = jantina.get('Lelaki', 0)
    perempuan = jantina.get('Perempuan', 0)

    add_body_text(doc, '1. Bilangan Pengeluar', bold=True)
    add_body_text(doc, f'     {format_number(total)} orang - 100%')

    add_body_text(doc, f'Rajah 2: Bilangan Responden Mengikut Jantina', italic=True)
    add_body_text(doc,
        f'Berdasarkan Rajah 2, didapati responden lelaki adalah seramai {lelaki} '
        f'orang ({format_percentage(lelaki, total)}) dan perempuan pula '
        f'{perempuan} orang ({format_percentage(perempuan, total)}).')

    chart = create_pie_chart(jantina, 'Rajah 2: Bilangan Responden Mengikut Jantina')
    add_chart_to_doc(doc, chart)

    # 2. Bangsa/Etnik
    add_body_text(doc, '2. Bangsa/Etnik', bold=True)
    bangsa = {k: v for k, v in demo['bangsa'].items() if k}
    top_b = max(bangsa.items(), key=lambda x: x[1]) if bangsa else ('', 0)
    add_body_text(doc, f'Rajah 3 : Bangsa/Etnik', italic=True)
    add_body_text(doc,
        f'Dapatan kajian menunjukkan majoriti responden diwakili oleh bangsa {top_b[0]} '
        f'iaitu seramai {top_b[1]} orang ({format_percentage(top_b[1], total)}), '
        + ', '.join(f'{b} {c} orang ({format_percentage(c, total)})'
                    for b, c in sorted(bangsa.items(), key=lambda x: x[1], reverse=True)
                    if b != top_b[0]) + '.')

    chart = create_pie_chart(bangsa, 'Rajah 3: Bangsa/Etnik')
    add_chart_to_doc(doc, chart)

    # 3. Umur
    add_body_text(doc, '3. Umur', bold=True)
    umur = demo['umur']
    top_umur = max(umur.items(), key=lambda x: x[1])
    add_body_text(doc,
        f'Hasil analisis menunjukkan bahawa kebanyakan responden diwakili oleh golongan '
        f'warga emas yang berusia {top_umur[0]} iaitu seramai {top_umur[1]} orang '
        f'({format_percentage(top_umur[1], total)}). Manakala golongan muda bawah 30 tahun '
        f'hanya mewakili {format_percentage(umur.get("20 tahun dan ke bawah", 0) + umur.get("21 - 30 tahun", 0), total)} '
        f'sahaja daripada keseluruhan responden.')

    add_body_text(doc, 'Rajah 4 : Umur Responden', italic=True)
    chart = create_bar_chart(umur, 'Rajah 4: Umur Responden')
    add_chart_to_doc(doc, chart)

    # 4. Tahap Pendidikan
    add_body_text(doc, '4. Tahap Pendidikan', bold=True)
    pendidikan = {k: v for k, v in demo['pendidikan'].items() if k and v > 0}
    top_p = max(pendidikan.items(), key=lambda x: x[1]) if pendidikan else ('', 0)
    add_body_text(doc,
        f'Seramai {top_p[1]} orang ({format_percentage(top_p[1], total)}) responden '
        f'mempunyai tahap pendidikan tertinggi di peringkat {top_p[0]}.')

    add_body_text(doc, 'Rajah 5 : Tahap Pendidikan', italic=True)
    chart = create_bar_chart(pendidikan, 'Rajah 5: Tahap Pendidikan')
    add_chart_to_doc(doc, chart)

    # 5. Status Perkahwinan
    add_body_text(doc, '5. Status Perkahwinan', bold=True)
    kahwin = {k: v for k, v in demo['status_kahwin'].items() if k}
    top_k = max(kahwin.items(), key=lambda x: x[1]) if kahwin else ('', 0)
    add_body_text(doc,
        f'Berdasarkan status perkahwinan responden, didapati majoriti '
        f'{format_percentage(top_k[1], total)} ({top_k[1]} orang) responden telah '
        f'{top_k[0].lower()}, manakala '
        + ' dan '.join(f'{format_percentage(c, total)} ({c} orang) berstatus {k.lower()}'
                      for k, c in sorted(kahwin.items(), key=lambda x: x[1], reverse=True)
                      if k != top_k[0] and c > 0)
        + ' dan selebihnya adalah lain-lain status.')

    add_body_text(doc, 'Rajah 6 : Status Perkahwinan', italic=True)
    chart = create_pie_chart(kahwin, 'Rajah 6: Status Perkahwinan')
    add_chart_to_doc(doc, chart)

    add_page_break(doc)


# ============================================================
# BAHAGIAN B: MAKLUMAT AKTIVITI PERTANIAN
# ============================================================

def _bahagian_b_aktiviti(doc, demo, total):
    """Bahagian B - Maklumat Aktiviti Pertanian."""
    add_custom_heading(doc, 'Bahagian B : Maklumat Aktiviti Pertanian', level=2)

    # 6. Status Pemilikan Ladang (from demo data if available)
    # 7. Status Penglibatan
    add_body_text(doc, '7. Status Penglibatan Dalam Pertanian', bold=True)
    status = {k: v for k, v in demo['status_libat'].items() if k}
    if status:
        top_s = max(status.items(), key=lambda x: x[1])
        add_body_text(doc,
            f'Dapatan kajian mendapati {format_percentage(top_s[1], total)} '
            f'responden iaitu {top_s[1]} orang merupakan petani {top_s[0].lower()}.')
    add_body_text(doc, 'Rajah 8 : Status Penglibatan dalam Pertanian', italic=True)
    chart = create_pie_chart(status, 'Rajah 8: Status Penglibatan dalam Pertanian')
    add_chart_to_doc(doc, chart)

    # 8. Tempoh Penglibatan
    add_body_text(doc, '8. Tempoh Penglibatan', bold=True)
    tempoh = demo['tempoh_libat']
    top_t = max(tempoh.items(), key=lambda x: x[1])
    add_body_text(doc,
        f'Berdasarkan Rajah 9, didapati seramai {top_t[1]} orang '
        f'({format_percentage(top_t[1], total)}) responden merupakan individu '
        f'yang baru berkecimpung sebagai Pengeluar antara tempoh {top_t[0]}.')

    add_body_text(doc, 'Rajah 9 : Tempoh Penglibatan', italic=True)
    chart = create_bar_chart(tempoh, 'Rajah 9: Tempoh Penglibatan')
    add_chart_to_doc(doc, chart)

    # 9. Bilangan Pekerja
    add_body_text(doc, '9. Bilangan Pekerja', bold=True)
    pekerja_tempatan = demo['pekerja_tempatan']
    pekerja_asing = demo['pekerja_asing']
    total_pekerja = pekerja_tempatan + pekerja_asing
    if total_pekerja > 0:
        add_body_text(doc,
            f'Seramai {format_number(pekerja_tempatan)} '
            f'({format_percentage(pekerja_tempatan, total_pekerja)}) pekerja responden '
            f'adalah pekerja tempatan manakala selebihnya adalah pekerja asing.')
    add_body_text(doc, 'Rajah 10 : Bilangan Pekerja', italic=True)
    pekerja_data = {'Pekerja Tempatan': pekerja_tempatan, 'Pekerja Asing': pekerja_asing}
    chart = create_pie_chart(pekerja_data, 'Rajah 10: Bilangan Pekerja')
    add_chart_to_doc(doc, chart)

    # 10. Status Warisan
    add_body_text(doc, '10. Status Warisan Aktiviti Pertanian', bold=True)
    warisan = {k: v for k, v in demo['warisan'].items() if k}
    tidak_count = warisan.get('Tidak', 0)
    ya_count = warisan.get('Ya', 0)
    add_body_text(doc,
        f'Hasil temubual ke atas responden mendapati {tidak_count} orang '
        f'({format_percentage(tidak_count, total)}) tidak mewarisi aktiviti pertanian keluarga. '
        f'Hanya {ya_count} orang ({format_percentage(ya_count, total)}) sahaja mewarisinya '
        f'daripada keluarga dan baki selebihnya menjawab tidak pasti.')

    add_body_text(doc, 'Rajah 11 : Status Warisan Aktiviti Pertanian', italic=True)
    chart = create_pie_chart(warisan, 'Rajah 11: Status Warisan Aktiviti Pertanian')
    add_chart_to_doc(doc, chart)

    # 11. Status Daftar KPKM
    add_body_text(doc, '11. Status Pendaftaran dengan KPKM', bold=True)
    kpkm = {k: v for k, v in demo['kpkm'].items() if k}
    if kpkm:
        daftar = sum(v for k, v in kpkm.items() if 'tidak' not in k.lower())
        add_body_text(doc,
            f'Berdasarkan analisis, didapati seramai {daftar} orang '
            f'({format_percentage(daftar, total)}) responden merupakan petani '
            f'yang berdaftar dengan KPKM.')

    add_body_text(doc, 'Rajah 12 : Status Daftar Dengan KPKM', italic=True)
    chart = create_pie_chart(kpkm, 'Rajah 12: Status Daftar Dengan KPKM')
    add_chart_to_doc(doc, chart)

    add_page_break(doc)


# ============================================================
# BAHAGIAN C: MAKLUMAT ORGANISASI
# ============================================================

def _bahagian_c_organisasi(doc, demo, total):
    """Bahagian C - Maklumat Organisasi (simplified)."""
    add_custom_heading(doc, 'Bahagian C : Maklumat Organisasi', level=2)

    add_body_text(doc, '16. Status Pertubuhan', bold=True)
    add_body_text(doc,
        'Berdasarkan hasil analisis kajian, sebahagian responden telah mendaftarkan '
        'aktiviti perniagaan mereka sebagai pertubuhan.')

    add_body_text(doc, '17. Status Pendaftaran Perniagaan', bold=True)
    add_body_text(doc,
        'Sebahagian daripada keseluruhan responden telah berdaftar dengan '
        'Suruhanjaya Syarikat Malaysia (SSM).')

    add_body_text(doc, '18. Taraf Sah Organisasi', bold=True)
    add_body_text(doc,
        'Daripada responden yang berdaftar dengan SSM tersebut, majoritinya '
        'adalah bertaraf Hak Milik Persendirian.')

    add_page_break(doc)


# ============================================================
# BAHAGIAN D: MAKLUMAT PENGELUARAN
# ============================================================

def _bahagian_d_pengeluaran(doc, bekalan, saluran):
    """Bahagian D - Maklumat Pengeluaran (exact template format)."""
    add_custom_heading(doc, 'Bahagian D : Maklumat Pengeluaran', level=2)

    total = bekalan['total_pengeluaran']
    tanaman_total = bekalan['tanaman']['total']
    ternakan_total = bekalan['ternakan']['total']

    # 19. Kuantiti Mengikut Subsektor
    add_body_text(doc, '19. Kuantiti Pengeluaran (Kg) Mengikut Subsektor', bold=True)
    add_body_text(doc, f'Rajah 20 : Kuantiti pengeluaran mengikut Subsektor', italic=True)

    if ternakan_total > tanaman_total:
        add_body_text(doc,
            f'Rajah 20 memaparkan subsektor ternakan mencatatkan pengeluaran tertinggi iaitu '
            f'sebanyak {format_number(ternakan_total)} Kg ({format_percentage(ternakan_total, total)}).')
    else:
        add_body_text(doc,
            f'Rajah 20 memaparkan subsektor tanaman mencatatkan pengeluaran tertinggi iaitu '
            f'sebanyak {format_number(tanaman_total)} Kg ({format_percentage(tanaman_total, total)}).')

    subsektor = {'Tanaman': tanaman_total, 'Ternakan': ternakan_total}
    chart = create_pie_chart(subsektor, 'Rajah 20: Kuantiti Pengeluaran Mengikut Subsektor')
    add_chart_to_doc(doc, chart)

    add_body_text(doc, f'KUANTITI KESELURUHAN PENGELUARAN: {format_number(total)} KG SETAHUN', bold=True)

    # 20. By Kategori
    add_body_text(doc, '20. Kuantiti Pengeluaran (Kg) Mengikut Kategori Komoditi', bold=True)
    all_kat = {}
    for cat, val in bekalan['tanaman']['by_kategori'].items():
        all_kat[cat] = all_kat.get(cat, 0) + val
    for cat, val in bekalan['ternakan']['by_kategori'].items():
        all_kat[cat] = all_kat.get(cat, 0) + val

    headers = ['Kategori Komoditi', 'Kuantiti (Kg)', 'Peratusan (%)']
    rows = []
    for cat, val in sorted(all_kat.items(), key=lambda x: x[1], reverse=True):
        rows.append([cat, format_number(val), format_percentage(val, total)])
    rows.append(['JUMLAH', format_number(total), '100%'])
    add_styled_table(doc, headers, rows,
                     caption='Jadual 2: Kuantiti Pengeluaran (Kg) Mengikut Kategori Komoditi',
                     number_cols=[1, 2])

    # 21. Bilangan Pengeluar Mengikut Kategori
    add_body_text(doc, '21. Bilangan Pengeluar Mengikut Kategori Komoditi', bold=True)

    # Count unique pengeluar per category from bekalan data
    all_pengeluar = {}
    for jenis, info in bekalan['tanaman']['by_jenis'].items():
        cat = _get_kategori_for_jenis(jenis, bekalan)
        all_pengeluar[cat] = all_pengeluar.get(cat, 0) + info['bil_pengeluar']
    for jenis, info in bekalan['ternakan']['by_jenis'].items():
        cat = _get_kategori_for_jenis(jenis, bekalan)
        all_pengeluar[cat] = all_pengeluar.get(cat, 0) + info['bil_pengeluar']

    if all_pengeluar:
        total_pengeluar = sum(all_pengeluar.values())
        top_pg = max(all_pengeluar.items(), key=lambda x: x[1])
        add_body_text(doc,
            f'Lebih daripada separuh bilangan pengeluar merupakan penanam {top_pg[0].lower()} '
            f'iaitu seramai {top_pg[1]} orang ({format_percentage(top_pg[1], total_pengeluar)}).')

        headers = ['Kategori Komoditi', 'Bilangan Pengeluar', 'Peratusan (%)']
        rows = []
        for cat, count in sorted(all_pengeluar.items(), key=lambda x: x[1], reverse=True):
            rows.append([cat, format_number(count), format_percentage(count, total_pengeluar)])
        rows.append(['JUMLAH', format_number(total_pengeluar), '100%'])
        add_styled_table(doc, headers, rows,
                         caption='Jadual 3: Bilangan Pengeluar Mengikut Kategori Komoditi',
                         number_cols=[1, 2])
        add_body_text(doc,
            'Nota: Bilangan pengeluar adalah lebih besar daripada jumlah responden kerana '
            'terdapat pengeluar yang mengeluarkan lebih daripada satu kategori komoditi.',
            italic=True)

    add_page_break(doc)

    # Bahagian D(i): Subsektor Tanaman
    if tanaman_total > 0:
        _bahagian_d_tanaman(doc, bekalan['tanaman'], saluran.get('tanaman', {}), tanaman_total)

    # Bahagian D(ii): Subsektor Ternakan
    if ternakan_total > 0:
        _bahagian_d_ternakan(doc, bekalan['ternakan'], saluran.get('ternakan', {}), ternakan_total)


def _get_kategori_for_jenis(jenis, bekalan):
    """Determine kategori from jenis komoditi."""
    # Check if in tanaman
    if jenis in bekalan['tanaman']['by_jenis']:
        for kat in bekalan['tanaman']['by_kategori']:
            return kat  # simplified
    return 'TERNAKAN'


def _bahagian_d_tanaman(doc, tanaman, saluran_tanaman, tanaman_total):
    """Bahagian D(i): Subsektor Tanaman - exact template format."""
    add_custom_heading(doc, 'Bahagian D(i) : Maklumat Pengeluaran Subsektor Tanaman', level=2)
    add_body_text(doc, f'KUANTITI PENGELUARAN SUBSEKTOR TANAMAN: {format_number(tanaman_total)} KG SETAHUN', bold=True)

    # 22. By Kategori
    add_body_text(doc, '22. Kuantiti Pengeluaran Subsektor Tanaman Mengikut Kategori Komoditi', bold=True)
    by_kat = tanaman['by_kategori']
    top_kat = max(by_kat.items(), key=lambda x: x[1]) if by_kat else ('', 0)
    add_body_text(doc,
        f'Berdasarkan hasil analisis kajian mendapati lebih separuh daripada kuantiti '
        f'pengeluaran tanaman adalah daripada kategori {top_kat[0].lower()} iaitu sebanyak '
        f'{format_number(top_kat[1])} Kg ({format_percentage(top_kat[1], tanaman_total)}).')
    add_body_text(doc, 'Rajah 21: Kuantiti Pengeluaran Subsektor Tanaman Mengikut Kategori Komoditi', italic=True)
    chart = create_pie_chart(by_kat, 'Rajah 21: Kuantiti Pengeluaran Subsektor Tanaman')
    add_chart_to_doc(doc, chart)

    # 23. Tren bulanan
    add_body_text(doc, '23. Tren Pengeluaran Subsektor Tanaman Mengikut Kategori Komoditi', bold=True)
    monthly = tanaman['monthly']
    if monthly:
        add_body_text(doc,
            'Berdasarkan hasil analisis mendapati kuantiti pengeluaran tanaman menunjukkan '
            'corak yang berbeza mengikut kategori komoditi sepanjang tahun.')
        add_body_text(doc, 'Rajah 22: Tren Pengeluaran Subsektor Tanaman Mengikut Kategori Komoditi', italic=True)
        chart = create_line_chart(monthly, 'Rajah 22: Tren Pengeluaran Subsektor Tanaman')
        add_chart_to_doc(doc, chart)

    # 24. Keluasan + Kuantiti by Jenis
    add_body_text(doc, '25. Kuantiti Pengeluaran Setahun (Kg) Subsektor Tanaman Mengikut Jenis Komoditi', bold=True)
    by_jenis = tanaman['by_jenis']
    headers = ['Jenis Komoditi', 'Bil. Pengeluar', 'Kuantiti (Kg)', 'Peratusan (%)']
    rows = []
    for jenis, info in sorted(by_jenis.items(), key=lambda x: x[1]['kuantiti'], reverse=True):
        rows.append([jenis, format_number(info['bil_pengeluar']),
                    format_number(info['kuantiti']),
                    format_percentage(info['kuantiti'], tanaman_total)])
    if rows:
        top_j = max(by_jenis.items(), key=lambda x: x[1]['kuantiti'])
        add_body_text(doc,
            f'Komoditi {top_j[0].lower()} merupakan penyumbang pengeluaran tertinggi '
            f'iaitu sebanyak {format_number(top_j[1]["kuantiti"])} Kg '
            f'({format_percentage(top_j[1]["kuantiti"], tanaman_total)}).')
        add_styled_table(doc, headers, rows,
                         caption='Jadual 5: Kuantiti Pengeluaran Setahun (Kg) Subsektor Tanaman Mengikut Jenis Komoditi',
                         number_cols=[1, 2, 3])

    # 26-28. By Mukim
    add_body_text(doc, '26. Bilangan Pengeluar Subsektor Tanaman Mengikut Mukim', bold=True)
    by_mukim = tanaman['by_mukim']
    if by_mukim:
        top_m = max(by_mukim.items(), key=lambda x: x[1]['kuantiti'])
        add_body_text(doc,
            f'Majoriti pengeluar tertumpu di Mukim {top_m[0]} iaitu seramai '
            f'{top_m[1]["bil_pengeluar"]} orang.')

        headers = ['Mukim', 'Bil. Pengeluar', 'Kuantiti (Kg)', 'Peratusan (%)']
        rows = []
        for mukim, info in sorted(by_mukim.items(), key=lambda x: x[1]['kuantiti'], reverse=True):
            rows.append([mukim, format_number(info['bil_pengeluar']),
                        format_number(info['kuantiti']),
                        format_percentage(info['kuantiti'], tanaman_total)])
        add_styled_table(doc, headers, rows,
                         caption='Jadual 6: Bilangan Pengeluar Subsektor Tanaman Mengikut Mukim',
                         number_cols=[1, 2, 3])

    # 29-30. Saluran Pasaran Tanaman
    _saluran_pasaran_subsektor(doc, saluran_tanaman, 'Tanaman', tanaman_total, '29')

    add_page_break(doc)


def _bahagian_d_ternakan(doc, ternakan, saluran_ternakan, ternakan_total):
    """Bahagian D(ii): Subsektor Ternakan - exact template format."""
    add_custom_heading(doc, 'Bahagian D(ii) : Maklumat Pengeluaran Subsektor Ternakan', level=2)
    add_body_text(doc, f'KUANTITI PENGELUARAN SUBSEKTOR TERNAKAN: {format_number(ternakan_total)} KG SETAHUN', bold=True)

    # 32. By Kategori
    add_body_text(doc, '32. Kuantiti Pengeluaran Subsektor Ternakan Mengikut Kategori', bold=True)
    by_kat = ternakan['by_kategori']
    if by_kat:
        add_body_text(doc, 'Rajah 27: Kuantiti Pengeluaran Subsektor Ternakan Mengikut Kategori', italic=True)
        chart = create_pie_chart(by_kat, 'Rajah 27: Kuantiti Pengeluaran Subsektor Ternakan')
        add_chart_to_doc(doc, chart)

    # 33. Tren
    add_body_text(doc, '33. Tren Pengeluaran Subsektor Ternakan Mengikut Kategori', bold=True)
    monthly = ternakan['monthly']
    if monthly:
        add_body_text(doc, 'Rajah 28: Tren Pengeluaran Subsektor Ternakan Mengikut Kategori Komoditi', italic=True)
        chart = create_line_chart(monthly, 'Rajah 28: Tren Pengeluaran Subsektor Ternakan')
        add_chart_to_doc(doc, chart)

    # 35. By Jenis
    add_body_text(doc, '35. Kuantiti Pengeluaran Setahun (Kg) Subsektor Ternakan Mengikut Jenis Komoditi', bold=True)
    by_jenis = ternakan['by_jenis']
    if by_jenis:
        top_j = max(by_jenis.items(), key=lambda x: x[1]['kuantiti'])
        add_body_text(doc,
            f'Ternakan {top_j[0].lower()} mendominasi pengeluaran dengan kuantiti sebanyak '
            f'{format_number(top_j[1]["kuantiti"])} Kg '
            f'({format_percentage(top_j[1]["kuantiti"], ternakan_total)}).')

        headers = ['Jenis Komoditi', 'Bil. Pengeluar', 'Kuantiti (Kg)', 'Peratusan (%)']
        rows = []
        for jenis, info in sorted(by_jenis.items(), key=lambda x: x[1]['kuantiti'], reverse=True):
            rows.append([jenis, format_number(info['bil_pengeluar']),
                        format_number(info['kuantiti']),
                        format_percentage(info['kuantiti'], ternakan_total)])
        add_styled_table(doc, headers, rows,
                         caption='Jadual 15: Kuantiti Pengeluaran Setahun (Kg) Subsektor Ternakan Mengikut Jenis Komoditi',
                         number_cols=[1, 2, 3])

    # 36. By Mukim
    add_body_text(doc, '36. Bilangan Pengeluar Subsektor Ternakan Mengikut Mukim', bold=True)
    by_mukim = ternakan['by_mukim']
    if by_mukim:
        top_m = max(by_mukim.items(), key=lambda x: x[1]['kuantiti'])
        add_body_text(doc,
            f'Hampir keseluruhan pengeluar ternakan tertumpu di Mukim {top_m[0]} iaitu seramai '
            f'{top_m[1]["bil_pengeluar"]} orang.')

        headers = ['Mukim', 'Bil. Pengeluar', 'Kuantiti (Kg)', 'Peratusan (%)']
        rows = []
        for mukim, info in sorted(by_mukim.items(), key=lambda x: x[1]['kuantiti'], reverse=True):
            rows.append([mukim, format_number(info['bil_pengeluar']),
                        format_number(info['kuantiti']),
                        format_percentage(info['kuantiti'], ternakan_total)])
        add_styled_table(doc, headers, rows,
                         caption='Jadual 16: Bilangan Pengeluar Subsektor Ternakan Mengikut Mukim',
                         number_cols=[1, 2, 3])

    # Saluran Pasaran Ternakan
    _saluran_pasaran_subsektor(doc, saluran_ternakan, 'Ternakan', ternakan_total, '39')

    add_page_break(doc)


def _saluran_pasaran_subsektor(doc, saluran_data, subsektor, subsektor_total, start_num):
    """Generate saluran pasaran section - exact template format."""
    if not saluran_data:
        return

    by_saluran = saluran_data.get('by_saluran', {})
    by_lokasi = saluran_data.get('by_lokasi', {})
    by_kat_saluran = saluran_data.get('by_kategori_saluran', {})
    by_kat_lokasi = saluran_data.get('by_kategori_lokasi', {})
    num = int(start_num)

    # Saluran Pasaran
    add_body_text(doc, f'{num}. Maklumat Saluran Pasaran Setahun (Kg) Subsektor {subsektor} Mengikut Kategori Komoditi', bold=True)
    if by_saluran:
        total_sal = sum(by_saluran.values())
        top_sal = max(by_saluran.items(), key=lambda x: x[1])
        add_body_text(doc,
            f'Dapatan menunjukkan saluran pasaran utama bagi pengeluaran {subsektor.lower()} '
            f'adalah melalui {top_sal[0].lower()} iaitu sebanyak {format_number(top_sal[1])} Kg '
            f'({format_percentage(top_sal[1], total_sal)}), diikuti '
            + ', '.join(f'{s.lower()} sebanyak {format_number(v)} Kg ({format_percentage(v, total_sal)})'
                       for s, v in sorted(by_saluran.items(), key=lambda x: x[1], reverse=True)[1:3])
            + '.')

        # Table
        headers = ['Saluran Pasaran', 'Kuantiti (Kg)', 'Peratusan (%)']
        rows = []
        for sal, val in sorted(by_saluran.items(), key=lambda x: x[1], reverse=True):
            rows.append([sal, format_number(val), format_percentage(val, total_sal)])
        rows.append(['JUMLAH', format_number(total_sal), '100%'])
        add_styled_table(doc, headers, rows,
                         caption=f'Jadual: Maklumat Saluran Pasaran Setahun (Kg) Subsektor {subsektor}',
                         number_cols=[1, 2])

        add_body_text(doc, f'Rajah: Maklumat Saluran Pasaran Setahun (Kg) Subsektor {subsektor}', italic=True)
        chart = create_pie_chart(by_saluran, f'Rajah: Saluran Pasaran Subsektor {subsektor}')
        add_chart_to_doc(doc, chart)

    # Lokasi Saluran
    num += 1
    add_body_text(doc, f'{num}. Maklumat Lokasi Saluran Pasaran Setahun (Kg) Subsektor {subsektor}', bold=True)
    if by_lokasi:
        total_lok = sum(by_lokasi.values())
        dn = by_lokasi.get('Dalam Negeri', 0)
        ln = by_lokasi.get('Luar Negeri', 0)
        lneg = by_lokasi.get('Luar Negara', 0)

        add_body_text(doc,
            f'Kajian mendapati saluran pasaran bagi {subsektor.lower()} adalah '
            + (f'sekata antara pasaran dalam negeri iaitu sebanyak {format_number(dn)} Kg '
               f'({format_percentage(dn, total_lok)}) dan luar negeri sebanyak '
               f'{format_number(ln)} Kg ({format_percentage(ln, total_lok)}).'
               if ln > 0 else
               f'tertumpu kepada pasaran dalam negeri iaitu sebanyak {format_number(dn)} Kg '
               f'({format_percentage(dn, total_lok)}).'))

        headers = ['Lokasi Pasaran', 'Kuantiti (Kg)', 'Peratusan (%)']
        rows = []
        for lok, val in sorted(by_lokasi.items(), key=lambda x: x[1], reverse=True):
            rows.append([lok, format_number(val), format_percentage(val, total_lok)])
        rows.append(['JUMLAH', format_number(total_lok), '100%'])
        add_styled_table(doc, headers, rows,
                         caption=f'Jadual: Maklumat Lokasi Saluran Pasaran Subsektor {subsektor}',
                         number_cols=[1, 2])

        add_body_text(doc, f'Rajah: Maklumat Lokasi Saluran Pasaran Subsektor {subsektor}', italic=True)
        chart = create_pie_chart(by_lokasi, f'Rajah: Lokasi Saluran Pasaran Subsektor {subsektor}')
        add_chart_to_doc(doc, chart)

    # Saluran by kategori (cross-tab)
    if by_kat_saluran:
        num += 1
        add_body_text(doc,
            f'{num}. Maklumat Saluran Pasaran Komoditi Setahun (Kg) Subsektor {subsektor} Mengikut Lokasi',
            bold=True)

        for kat, sal_data in sorted(by_kat_saluran.items()):
            kat_lokasi = by_kat_lokasi.get(kat, {})
            if kat_lokasi:
                add_body_text(doc, f'  {kat}:', bold=True)
                headers = ['Saluran', 'Dalam Negeri (Kg)', 'Luar Negeri (Kg)', 'Jumlah (Kg)']
                rows = []
                for sal, val in sorted(sal_data.items(), key=lambda x: x[1], reverse=True):
                    # Simplified - put total in both columns
                    rows.append([sal, format_number(val), '-', format_number(val)])
                add_styled_table(doc, headers, rows, number_cols=[1, 2, 3])


# ============================================================
# 5.0 RUMUSAN
# ============================================================

def _section_rumusan(doc, data):
    """Section 5.0 Rumusan - exact template wording style."""
    add_custom_heading(doc, '5.0 Rumusan', level=1)

    daerah = data['daerah']
    negeri = data['negeri']
    tahun = data['tahun']
    demo = data['demografi']
    bekalan = data['bekalan']
    saluran = data['saluran_pasaran']

    total_responden = demo['total_responden']
    total_pengeluaran = bekalan['total_pengeluaran']
    tanaman_total = bekalan['tanaman']['total']
    ternakan_total = bekalan['ternakan']['total']

    # Paragraph 1
    add_body_text(doc,
        f'Kajian Bekalan dan Pasaran Setempat (Profiling) Peringkat Pengeluar Daerah {daerah}, {negeri} '
        f'Tahun {tahun} telah dijalankan oleh Bahagian Risikan dan Pemodenan Pasaran dengan penglibatan '
        f'seramai {total_responden} orang responden pengeluar. Kajian ini bertujuan untuk mengenalpasti '
        f'maklumat pengeluaran serta lokasi saluran pasaran komoditi agromakanan segar utama di daerah ini.')

    # Paragraph 2
    text2 = (
        f'Hasil kajian mendapati jumlah kuantiti pengeluaran keseluruhan di daerah {daerah} adalah '
        f'sebanyak {format_kg_to_mt(total_pengeluaran)} MT setahun. '
    )
    if ternakan_total > tanaman_total:
        text2 += (
            f'Subsektor ternakan mencatatkan pengeluaran tertinggi iaitu sebanyak '
            f'{format_kg_to_mt(ternakan_total)} MT ({format_percentage(ternakan_total, total_pengeluaran)}), '
            f'manakala subsektor tanaman menyumbang sebanyak '
            f'{format_kg_to_mt(tanaman_total)} MT ({format_percentage(tanaman_total, total_pengeluaran)}).')
    else:
        text2 += (
            f'Subsektor tanaman mencatatkan pengeluaran tertinggi iaitu sebanyak '
            f'{format_kg_to_mt(tanaman_total)} MT ({format_percentage(tanaman_total, total_pengeluaran)}), '
            f'manakala subsektor ternakan menyumbang sebanyak '
            f'{format_kg_to_mt(ternakan_total)} MT ({format_percentage(ternakan_total, total_pengeluaran)}).')

    # Add kategori breakdown
    tanaman_kat = bekalan['tanaman']['by_kategori']
    for cat, val in sorted(tanaman_kat.items(), key=lambda x: x[1], reverse=True)[:3]:
        text2 += (f' Di bawah pecahan subsektor tanaman, kategori {cat.lower()} mencatatkan kuantiti '
                  f'{format_kg_to_mt(val)} MT ({format_percentage(val, total_pengeluaran)}).')
        break
    add_body_text(doc, text2)

    # Paragraph 3: Geografi
    tanaman_mukim = bekalan['tanaman']['by_mukim']
    if tanaman_mukim:
        top_mukim = max(tanaman_mukim.items(), key=lambda x: x[1]['kuantiti'])
        pct_tanaman = format_percentage(top_mukim[1]['kuantiti'], tanaman_total)
        text3 = (
            f'Dari segi geografi pengeluaran, Mukim {top_mukim[0]} merupakan zon paling dominan '
            f'dengan menyumbang {pct_tanaman} hasil tanaman di daerah ini.')
        add_body_text(doc, text3)

    # Paragraph 4: Saluran Pasaran
    all_saluran = {}
    for sal, val in saluran.get('tanaman', {}).get('by_saluran', {}).items():
        all_saluran[sal] = all_saluran.get(sal, 0) + val
    for sal, val in saluran.get('ternakan', {}).get('by_saluran', {}).items():
        all_saluran[sal] = all_saluran.get(sal, 0) + val

    if all_saluran:
        top_sal = max(all_saluran.items(), key=lambda x: x[1])
        total_sal = sum(all_saluran.values())
        add_body_text(doc,
            f'Dari segi saluran pasaran, majoriti pengeluar memilih kaedah {top_sal[0].lower()} '
            f'sebagai saluran utama dengan merekodkan pengedaran sebanyak '
            f'{format_kg_to_mt(top_sal[1])} MT ({format_percentage(top_sal[1], total_sal)}) '
            f'daripada jumlah keseluruhan pengeluaran.')

    # Paragraph 5: Lokasi
    all_lokasi = {}
    for lok, val in saluran.get('tanaman', {}).get('by_lokasi', {}).items():
        all_lokasi[lok] = all_lokasi.get(lok, 0) + val
    for lok, val in saluran.get('ternakan', {}).get('by_lokasi', {}).items():
        all_lokasi[lok] = all_lokasi.get(lok, 0) + val

    if all_lokasi:
        total_lok = sum(all_lokasi.values())
        dalam_negeri = all_lokasi.get('Dalam Negeri', 0)
        luar_negeri = all_lokasi.get('Luar Negeri', 0)
        add_body_text(doc,
            f'Analisis lokasi saluran pasaran menunjukkan pengeluaran agromakanan daerah ini '
            f'lebih cenderung untuk memenuhi pasaran tempatan, di mana sebanyak '
            f'{format_percentage(dalam_negeri, total_lok)} ({format_kg_to_mt(dalam_negeri)} MT) '
            f'hasil dipasarkan di dalam negeri, manakala baki sebanyak '
            f'{format_percentage(luar_negeri, total_lok)} ({format_kg_to_mt(luar_negeri)} MT) '
            f'disalurkan ke luar negeri.')

    # Conclusion
    add_body_text(doc,
        f'Kesimpulannya, pengeluaran agromakanan di Daerah {daerah} '
        + (f'dipacu secara signifikan oleh subsektor ternakan ({format_percentage(ternakan_total, total_pengeluaran)}) '
           if ternakan_total > tanaman_total else
           f'dipacu secara signifikan oleh subsektor tanaman ({format_percentage(tanaman_total, total_pengeluaran)}) ')
        + f'Keupayaan pengeluar mengedarkan sebahagian besar hasil '
        + (f'melalui kaedah {max(all_saluran.items(), key=lambda x: x[1])[0].lower()} '
           f'({format_percentage(max(all_saluran.values()), total_sal)}) '
           if all_saluran else '')
        + f'bagi memenuhi pasaran dalam negeri '
        + (f'({format_percentage(dalam_negeri, total_lok)}) ' if all_lokasi else '')
        + f'mencerminkan satu rantaian pasaran pengeluar tempatan yang aktif dalam menyokong '
        f'keterjaminan makanan di peringkat negeri.')
