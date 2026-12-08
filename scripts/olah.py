"""Olah PDF jadwal KAI Commuter yang diupload ke folder uploads/ (dijalankan GitHub Actions).
- PDF format "Jadwal Commuter Line Jabodetabek" diubah jadi tt_jbd.json (tabel menu Jadwal di aplikasi).
- Lintas yang ada di PDF menggantikan lintas yang sama di tt_jbd.json; lintas lain tetap.
- Hasilnya dibandingkan dengan trips.json (Jadwal per Loop): KA baru, KA hilang, jam berubah.
- manifest.json dinaikkan versinya supaya aplikasi mengunduh data baru; ringkasan ditulis ke upload_status.json.
"""
import json, re, os, sys, glob, datetime
sys.path.insert(0, os.path.dirname(__file__))
from parse import parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LN = {'Bogor': 'Bogor', 'Bekasi': 'Cikarang', 'Cikarang': 'Cikarang', 'Rangkasbitung': 'Rangkasbitung', 'Tangerang': 'Tangerang', 'Tanjung Priok': 'Tanjung Priok'}
ORDER = ['Bogor', 'Cikarang', 'Rangkasbitung', 'Tangerang', 'Tanjung Priok']
WIB = datetime.timezone(datetime.timedelta(hours=7))

def rd(p, d=None):
    try:
        with open(os.path.join(ROOT, p), encoding='utf-8') as f: return json.load(f)
    except FileNotFoundError: return d

def wr(p, obj, compact=True):
    s = json.dumps(obj, ensure_ascii=False, separators=(',', ':')) if compact else json.dumps(obj, ensure_ascii=False, indent=1)
    with open(os.path.join(ROOT, p), 'w', encoding='utf-8') as f: f.write(s)
    return len(s.encode('utf-8'))

def label_of(fn):
    b = re.sub(r'^\d{8}-\d{6}-', '', os.path.basename(fn))[:-4]
    b = re.sub(r'^[0-9a-f]{8}-', '', b)
    return re.sub(r'\s+', ' ', b.replace('_', ' ')).strip()

def tables_of(pdf):
    out, idx, skip = [], {}, set()
    for t in parse(pdf):
        m = re.search(r'Jadwal Commuter Line (.+?) tujuan (.+?) Timetable', t['title'])
        if not m: continue
        ln, tj = m.group(1).strip(), m.group(2).strip()
        if ln not in LN: skip.add(ln); continue
        key = (LN[ln], tj)
        if key not in idx:
            idx[key] = len(out)
            out.append({'ln': LN[ln], 'to': tj.replace('Kampung Bandan-Bekasi/Cikarang', 'Kampung Bandan'), 'st': t['st'], 'r': []})
        o = out[idx[key]]
        if o['st'] != t['st']: raise ValueError('Kolom stasiun beda antar halaman: %s tujuan %s' % key)
        for r in t['rows']:
            ts = [r['t'].get(s, '') for s in t['st']]
            ts = ['L' if x == 'Ls' else x.replace(':', '') for x in ts]
            if not r['ka'] or not any(x and x != 'L' for x in ts): continue
            o['r'].append(['/'.join(r['ka']), ','.join(ts), r['note'].strip()])
    return out, sorted(skip)

def hm(x): return x[:2] + '.' + x[2:]

def diff_trips(tabs, trips):
    """Bandingkan KA di PDF dengan Jadwal per Loop (trips.json). KA dicocokkan lintas-bebas
    (KA yang di trips.json tercatat di lintas lain tetap dianggap ada)."""
    lines = sorted({t['ln'] for t in tabs})
    pdf = {}
    for t in tabs:
        for ka, tm, note in t['r']:
            T = tm.split(',')
            ix = [i for i, v in enumerate(T) if v and v != 'L']
            if not ix: continue
            pdf.setdefault(ka.split('/')[0], (t['ln'], hm(T[ix[0]]) + ' ' + t['st'][ix[0]], hm(T[ix[-1]]) + ' ' + t['st'][ix[-1]]))
    tr = {}
    for r in trips:
        if r.get('moda') != 'KRL Commuter Line' or r.get('lintas') not in ORDER: continue
        if not re.fullmatch(r'\d{3,4}[A-Z]?', r.get('ka', '')): continue
        tr.setdefault(r['ka'], (r['lintas'], r.get('ber', ''), r.get('dat', '')))
    key = lambda k: (int(re.sub(r'\D', '', k) or 0), k)
    res = {}
    for ln in lines:
        baru = sorted([k for k, v in pdf.items() if v[0] == ln and k not in tr], key=key)
        hilang = sorted([k for k, v in tr.items() if v[0] == ln and k not in pdf], key=key)
        ubah = sorted([k for k, v in pdf.items() if v[0] == ln and k in tr and (v[1], v[2]) != tr[k][1:]], key=key)
        res[ln] = {'ka_pdf': sum(1 for v in pdf.values() if v[0] == ln),
                   'baru': [{'ka': k, 'jadwal': pdf[k][1] + ' - ' + pdf[k][2]} for k in baru][:80], 'n_baru': len(baru),
                   'hilang': [{'ka': k, 'jadwal': tr[k][1] + ' - ' + tr[k][2]} for k in hilang][:80], 'n_hilang': len(hilang),
                   'berubah': [{'ka': k, 'lama': tr[k][1] + ' - ' + tr[k][2], 'baru': pdf[k][1] + ' - ' + pdf[k][2]} for k in ubah][:80], 'n_berubah': len(ubah)}
    return res

def bump(ver):
    today = datetime.datetime.now(WIB).strftime('%Y.%m.%d')
    if ver and ver.startswith(today + '.'):
        return '%s.%02d' % (today, int(ver.split('.')[-1]) + 1)
    return today + '.01'

def main():
    st = rd('upload_status.json', {'format': 1, 'uploads': []})
    done = {u['file'] for u in st['uploads']}
    todo = [p for p in sorted(glob.glob(os.path.join(ROOT, 'uploads', '*.pdf'))) if os.path.relpath(p, ROOT) not in done]
    if not todo: print('tidak ada PDF baru'); return
    man = rd('manifest.json'); tt = rd('tt_jbd.json'); trips = rd('trips.json', [])
    changed = False
    for p in todo:
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        ent = {'file': rel, 'name': label_of(p), 'at': datetime.datetime.now(WIB).isoformat(timespec='seconds'), 'ok': False}
        try:
            tabs, skip = tables_of(p)
            if not tabs:
                ent['msg'] = 'Format PDF belum bisa diolah otomatis (bukan jadwal Commuter Line Jabodetabek). File tetap tersimpan, kirim ke Claude di chat untuk diolah.'
            else:
                bad = [t for t in tabs if len(t['r']) < 3 or len(t['st']) < 2]
                if bad: raise ValueError('Tabel terlalu sedikit isinya: %s tujuan %s' % (bad[0]['ln'], bad[0]['to']))
                lines = sorted({t['ln'] for t in tabs}, key=lambda x: ORDER.index(x) if x in ORDER else 99)
                old = [t for t in tt['t'] if t['ln'] not in lines]
                new = sorted(old + tabs, key=lambda t: (ORDER.index(t['ln']) if t['ln'] in ORDER else 99))
                # urutan tujuan dalam satu lintas: ikuti urutan baru dari PDF
                tt = {'src': ent['name'] + ('' if set(lines) >= set(ORDER) else ' (lintas lain: ' + tt.get('src', '') + ')'), 't': new}
                ent.update(ok=True, lintas={t['ln'] + ' → ' + t['to']: len(t['r']) for t in tabs}, banding=diff_trips(tabs, trips))
                if skip: ent['dilewati'] = skip
                changed = True
                ent['msg'] = 'Jadwal %s diperbarui dari PDF.' % ', '.join(lines)
        except Exception as e:
            ent['msg'] = 'Gagal diolah: %s' % (str(e)[:300])
        st['uploads'].insert(0, ent)
    if changed:
        nb = wr('tt_jbd.json', tt)
        man['version'] = bump(man.get('version'))
        man['label'] = (tt['src'] if tt['src'].lower().startswith('jadwal') else 'Jadwal ' + tt['src'])[:110]
        man['updated'] = datetime.datetime.now(WIB).isoformat(timespec='seconds')
        man['files']['tt_jbd.json']['bytes'] = nb
        wr('manifest.json', man, compact=False)
        for e in st['uploads']:
            if e['file'] in {os.path.relpath(p, ROOT).replace(os.sep, '/') for p in todo} and e['ok']: e['version'] = man['version']
    st['uploads'] = st['uploads'][:30]
    st['updated'] = datetime.datetime.now(WIB).isoformat(timespec='seconds')
    wr('upload_status.json', st, compact=False)
    print(json.dumps(st['uploads'][0], ensure_ascii=False)[:2000])

if __name__ == '__main__':
    main()
