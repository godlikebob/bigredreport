#!/usr/bin/env python3
"""Prepare your own copy of Big Red Racing (1995) for the PS5 title.

  python tools/add_game.py <disc .cue | folder with BIGRED>  [-o dist/bigred]

Writes the game's files plus files.js (their list) to the output folder, which goes to
/data/bigredrpt/bigred on the console (tools/deploy.py does that). From a .cue/.bin the files are
read out of the disc's ISO 9660 track. The image itself, for the CD music, is stored in pieces.
"""
import argparse, json, re, shutil, struct, sys
from pathlib import Path

CHUNK = 4 * 1048576


def cue_info(cue):
    t = cue.read_text('latin-1')
    img = cue.parent / re.search(r'FILE\s+"([^"]+)"', t, re.I)[1]
    m = re.search(r'TRACK\s+0*1\s+(MODE[12])/(\d+)', t, re.I)
    return img, m and m[1].upper(), m and int(m[2])


def iso_files(img, mode, ss):
    off = 0 if ss == 2048 else 8 if ss == 2336 else 16 if mode == 'MODE1' else 24
    with open(img, 'rb') as f:
        def read(lba, size):
            n = (size + 2047) // 2048
            f.seek(lba * ss)
            raw = f.read(n * ss)
            return b''.join(raw[i * ss + off:i * ss + off + 2048] for i in range(n))[:size]
        pvd = read(16, 2048)
        if pvd[1:6] != b'CD001':
            sys.exit('no ISO 9660 track in ' + str(img))
        seen = set()

        def walk(lba, size, path):
            if lba in seen:
                return
            seen.add(lba)
            d, p = read(lba, size), 0
            while p < len(d):
                if not d[p]:
                    p = (p // 2048 + 1) * 2048
                    continue
                ext, sz = struct.unpack_from('<I', d, p + 2)[0], struct.unpack_from('<I', d, p + 10)[0]
                raw = d[p + 33:p + 33 + d[p + 32]]
                if raw not in (b'\0', b'\1'):
                    name = re.sub(r';\d+$', '', raw.decode('latin-1')).rstrip('.').upper()
                    if not re.fullmatch(r'[^/\\:]+', name) or name == '..':
                        sys.exit('bad name in the disc: %r' % name)
                    if d[p + 25] & 2:
                        yield from walk(ext, sz, path + name + '/')
                    else:
                        yield path + name, read(ext, sz)
                p += d[p]
        yield from walk(struct.unpack_from('<I', pvd, 158)[0], struct.unpack_from('<I', pvd, 166)[0], '')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('source', type=Path)
    ap.add_argument('-o', '--out', type=Path, default=Path(__file__).resolve().parent.parent / 'dist' / 'bigred')
    ap.add_argument('--no-music', action='store_true', help='leave the CD image out (no CD music)')
    a = ap.parse_args()
    src, out = a.source, a.out
    cue = src if src.suffix.lower() == '.cue' else next(iter(sorted(src.glob('*.[cC][uU][eE]'))), None)
    files = {}                                   # relative path -> bytes or Path
    if src.is_dir():
        for p in sorted(src.rglob('*')):
            if p.is_file() and p.suffix.lower() not in ('.cue', '.bin', '.img', '.iso', '.ccd', '.sub'):
                files[src.name + '/' + p.relative_to(src).as_posix()] = p
    if not any(k.upper().endswith('.LEV') for k in files):
        if not cue:
            sys.exit('no .LEV files and no .cue in ' + str(src))
        files = dict(iso_files(*cue_info(cue)))
        # the disc: keep the game's folder, as BIGRED/ whatever it is called there
        lev = next((k for k in files if k.endswith('.LEV')), None)
        if not lev:
            sys.exit('no .LEV files on the disc: ' + ', '.join(list(files)[:20]))
        base = lev.rpartition('/')[0]
        base = base + '/' if base else ''
        files = {'BIGRED/' + k[len(base):]: v for k, v in files.items() if k.startswith(base)}
    if out.exists():
        if any(out.iterdir()) and not (out / 'files.js').exists():
            sys.exit('%s is not a folder of this script: not touching it' % out)
        shutil.rmtree(out)
    out.mkdir(parents=True)
    entries = []
    for rel, v in files.items():
        dst = out / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(v) if isinstance(v, bytes) else shutil.copyfile(v, dst)
        entries.append({'rel': rel, 'size': dst.stat().st_size})
    if cue and not a.no_music:
        img = cue_info(cue)[0]
        shutil.copyfile(cue, out / cue.name)
        entries.append({'rel': cue.name, 'size': cue.stat().st_size})
        n = 0
        with open(img, 'rb') as f:
            while b := f.read(CHUNK):
                (out / f'{img.name}.{n:03d}').write_bytes(b)
                n += 1
        entries.append({'rel': img.name, 'size': img.stat().st_size, 'parts': n})
    (out / 'files.js').write_text('window.BRR_PS5_FILES = ' + json.dumps({'chunk': CHUNK, 'files': entries}) + ';\n', 'utf-8')
    print(f'{len(entries)} files, {sum(e["size"] for e in entries) / 1048576:.0f} MB, {sum(e["rel"].upper().endswith(".LEV") for e in entries)} levels -> {out}')


main()
