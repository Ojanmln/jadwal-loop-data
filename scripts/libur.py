"""Kalender libur otomatis untuk aplikasi Railoop (dijalankan tiap hari oleh .github/workflows/kalender-libur.yml).

Daftar di manifest.json -> "libur" {n: libur nasional, c: cuti bersama} awalnya dari SKB 3 Menteri.
Dua kalender libur publik dibandingkan; daftar hanya diubah kalau KEDUANYA sepakat:
- tanggal ada di dua-duanya tapi belum ada di daftar  -> ditambah
- tanggal ada di daftar tapi hilang dari dua-duanya   -> dihapus (hanya tanggal mendatang)
Kalau salah satu sumber gagal dibaca atau isinya janggal, daftar dibiarkan apa adanya.
"""
import datetime as dt, json, re, sys, urllib.request

RAW = 'https://raw.githubusercontent.com/'
A = RAW + 'guangrei/APIHariLibur_V2/main/holidays.json'
B = RAW + 'arv-fazriansyah/api-hari-libur-indonesia/main/data/%d.json'
TGL = re.compile(r'^20\d\d-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$')


def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'railoop-libur'}), timeout=30) as r:
        return json.load(r)


def rapi(s):
    """nama pendek untuk ditampilkan: tanpa awalan cuti, tahun hijriah, dan karakter aneh"""
    s = re.sub(r'\((belum pasti|tentative)\)', '', str(s), flags=re.I)
    s = re.sub(r'^\s*Cuti( Bersama)?\s+', '', s, flags=re.I)
    s = re.sub(r'\s+1\d{3}\s+H(ijriah|ijriyah)?\b.*$', '', s)
    s = re.sub(r"[^\w\s.,()/'-]", ' ', s)
    return re.sub(r'\s+', ' ', s).strip()[:48] or 'Libur nasional'


def sumber(tahun):
    """hasil: {tahun: (dict A, dict B)} berisi tanggal -> nama"""
    a = {k: str(v.get('summary', '')) for k, v in get(A).items() if TGL.match(k) and isinstance(v, dict)}
    out = {}
    for y in tahun:
        try:
            b = {x['Tanggal']: str(x['Keterangan']) for x in get(B % y) if TGL.match(str(x.get('Tanggal', '')))}
        except Exception as e:
            print('sumber B', y, 'gagal:', e); b = {}
        out[y] = ({k: v for k, v in a.items() if k[:4] == str(y)}, {k: v for k, v in b.items() if k[:4] == str(y)})
    return out


def gabung(lib, src, today):
    n, c = dict(lib.get('n', {})), dict(lib.get('c', {}))
    log = []
    for y, (a, b) in src.items():
        kini = {d for d in (*n, *c) if d[:4] == str(y)}
        for d in sorted(set(a) & set(b)):
            if d not in kini and d >= today:
                cuti = bool(re.match(r'\s*cuti', b[d], re.I) or re.match(r'\s*cuti', a[d], re.I))
                (c if cuti else n)[d] = rapi(b[d]); log.append('+ %s %s%s' % (d, 'cuti bersama ' if cuti else '', rapi(b[d])))
        if len(a) >= 15 and len(b) >= 15:  # dua-duanya lengkap, jadi yang hilang memang dicabut/digeser
            for d in sorted(kini):
                if d >= today and d not in a and d not in b:
                    log.append('- %s %s' % (d, n.pop(d, None) or c.pop(d, None)))
    if sum(x[0] == '-' for x in log) > 4:
        print('terlalu banyak yang hilang, dibiarkan:', log); return lib, []
    lama = str(int(today[:4]) - 1)
    return {**lib, 'n': {k: v for k, v in sorted(n.items()) if k[:4] >= lama}, 'c': {k: v for k, v in sorted(c.items()) if k[:4] >= lama}}, log


def main():
    wib = dt.datetime.now(dt.timezone(dt.timedelta(hours=7)))
    today = wib.strftime('%Y-%m-%d')
    m = json.load(open('manifest.json', encoding='utf-8'))
    lib = m.get('libur') or {'n': {}, 'c': {}}
    try:
        src = sumber((wib.year, wib.year + 1))
    except Exception as e:
        print('sumber A gagal:', e); return
    baru, log = gabung(lib, src, today)
    print('\n'.join(log) or 'kalender tidak berubah')
    # tanggal cek ditulis paling sering seminggu sekali supaya riwayat repo tidak penuh
    basi = (wib.date() - dt.date.fromisoformat(lib.get('cek', '2000-01-01'))).days >= 7
    if not log and not basi:
        return
    baru['cek'] = today
    m['libur'] = baru
    with open('manifest.json', 'w', encoding='utf-8') as f:
        f.write(json.dumps(m, indent=2, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
