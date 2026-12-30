#!/usr/bin/env python3
"""Copy the title and the game's data to the PS5 over FTP. Files already there with the same size are skipped.

  python tools/deploy.py <PS5 address> [--port 2120] [--only title|data] [--force NAME ...]

  dist/PPSA91995 -> /data/homebrew/PPSA91995      dist/bigred -> /data/bigredrpt/bigred
"""
import argparse, ftplib, sys, time
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / 'dist'
TREES = {'title': (DIST / 'PPSA91995', '/data/homebrew/PPSA91995'), 'data': (DIST / 'bigred', '/data/bigredrpt/bigred')}
# written every time: a change in them can keep the size
ALWAYS = {'eboot.bin', 'ps5wk-child.elf', 'param.json', 'runtime-version', 'runtime-files.txt', 'files.js', 'ps5.js', 'BigRedRacing.html'}


def listing(ftp, d):
    rows = []
    try:
        ftp.cwd(d)
        ftp.retrlines('LIST', rows.append)
    except ftplib.error_perm:
        return None
    out = {}
    for r in rows:
        p = r.split(None, 8)
        if len(p) == 9:
            out[p[8]] = None if r[0] == 'd' else int(p[4])
    return out


def ok(ftp, cmd):
    try:
        ftp.sendcmd(cmd)
        return True
    except (ftplib.error_perm, ftplib.error_reply, ftplib.error_temp):
        return False


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('host')
    ap.add_argument('--port', type=int, default=2120)
    ap.add_argument('--user', default='ps5')
    ap.add_argument('--password', default='ps5')
    ap.add_argument('--only', choices=TREES)
    a = ap.parse_args()
    ftp = ftplib.FTP()
    ftp.connect(a.host, a.port, 20)
    ftp.login(a.user, a.password)
    t0, sent, skipped = time.time(), 0, 0
    for name, (src, dst) in TREES.items():
        if a.only and a.only != name:
            continue
        if not src.is_dir():
            sys.exit(f'missing: {src}')
        made = ''
        for part in dst.strip('/').split('/'):
            made += '/' + part
            if listing(ftp, made) is None:
                ftp.mkd(made)
                ok(ftp, 'SITE CHMOD 777 ' + made)
        for d in [src] + sorted(p for p in src.rglob('*') if p.is_dir()):
            rel = d.relative_to(src).as_posix()
            there = dst if rel == '.' else dst + '/' + rel
            have = listing(ftp, there)
            if have is None:
                ftp.mkd(there)
                ok(ftp, 'SITE CHMOD 777 ' + there)
                have = {}
            for p in sorted(p for p in d.iterdir() if p.is_file()):
                size = p.stat().st_size
                if have.get(p.name) == size and p.name not in ALWAYS:
                    skipped += 1
                    continue
                with open(p, 'rb') as f:
                    ftp.storbinary(f'STOR {there}/{p.name}', f, 1 << 18)
                ok(ftp, f'SITE CHMOD 777 {there}/{p.name}')   # a title's files need the execute bit
                sent += size
            # every file is there, whole
            now = listing(ftp, there)
            bad = [p.name for p in d.iterdir() if p.is_file() and now.get(p.name) != p.stat().st_size]
            if bad:
                sys.exit(f'{there}: wrong size after the copy: {bad[:5]}')
        print(f'{name}: {dst} done', flush=True)
    ftp.quit()
    dt = time.time() - t0
    print(f'{sent / 1048576:.0f} MB sent, {skipped} files already there, {dt:.0f} s')


main()
