#!/usr/bin/env python3
"""Build the PS5 title: Big Red Report inside Parallax Browser's WebKit.

  python tools/build.py        -> dist/PPSA91995

Inputs: ../juego (the game, as BigRedReport/bigredreport has it) and dl/parallax/PPSA99207 (the unpacked
Parallax Browser 0.7.0 release). The engine is not recompiled: its files get the few same-size
changes below, each checked against the bytes it expects, so another release stops the build.
"""
import os, hashlib, json, shutil, struct, sys
from pathlib import Path

import ps5ify

ROOT = Path(__file__).resolve().parent.parent
GAME = ROOT.parent / 'juego'
ENGINE = ROOT / 'dl' / 'parallax' / 'PPSA99207'
TITLE_ID, OUT = 'PPSA91995', ROOT / 'dist' / 'PPSA91995'
LANG = os.environ.get('BRR_LANG', 'en')            # the menu's first language: en es fr de it pt (Options changes it)
OLD_DIR, NEW_DIR = b'/data/ps5webkit', b'/data/bigredrpt'
HOME = b'file:///data/bigredrpt/game/BigRedRacing.html\0'
# eboot.bin: where its code and read-only data are in the file, and their addresses
TEXT_OFF, TEXT_VA, RO_OFF, RO_VA = 0x3b5d0, 0, 0x75b5fa0, 0x756c000

assert len(OLD_DIR) == len(NEW_DIR)


def patch_eboot(d):
    def code(va, old, new):
        o, old, new = va - TEXT_VA + TEXT_OFF, bytes.fromhex(old), bytes.fromhex(new) if isinstance(new, str) else new
        if d[o:o + len(old)] != old or len(new) != len(old):
            sys.exit(f'eboot.bin: unexpected code at {va:#x}: {d[o:o + len(old)].hex()}')
        d[o:o + len(new)] = new

    def text(old, new):
        if d.count(old) != 1 or len(new) > len(old):
            sys.exit(f'eboot.bin: {old!r} found {d.count(old)} times')
        o = d.find(old)
        d[o:o + len(old)] = new.ljust(len(old), b'\0')
        return o - RO_OFF + RO_VA

    def address(s):
        if d.count(b'\0' + s + b'\0') != 1:
            sys.exit(f'eboot.bin: {s!r} is not there once')
        return d.find(b'\0' + s + b'\0') + 1 - RO_OFF + RO_VA

    def lea(va, op, target):                     # op: the 3 bytes of "lea reg, [rip + x]"
        return op + struct.pack('<i', target - (va + 7))

    # The start page: homeURL()'s g_strdup("parallax://start") becomes a copy of HOME, which takes the place of an error text.
    home = text(b'only http, https and file:///data/ps5webkit/ URLs', HOME[:-1])
    code(0xecd3, 'bf11000000', 'bf40000000')
    code(0xecde, 'c5f8100548356308c6401000c5f81100',
         lea(0xecde, b'\x48\x8d\x35', home) + bytes.fromhex('4889c7') + bytes([0x6a, len(HOME), 0x59, 0xf3, 0xa4, 0x90]))
    # The web view's settings: two of the browser's (spatial navigation, windows opened by scripts) make way for the two
    # that let a page from file:// read the files next to it.
    code(0x131b0, '488d15472e6708', lea(0x131b0, b'\x48\x8d\x15', address(b'allow-file-access-from-file-urls')))
    code(0x131b7, '4c8d05d6104b08', lea(0x131b7, b'\x4c\x8d\x05', address(b'allow-universal-access-from-file-urls')))
    # Gamepad mode (the whole controller is the page's) is on for the game's page from the start, without the message...
    code(0x45399, '488b3570ff860a4885f67511', '41bc01000000eb3d90909090')
    code(0x453aa, '488b355fff860a', '4531e4eb2f9090')
    code(0x456d7, '743c', 'eb3c')
    # ...and holding Options does not leave it.
    code(0x45a50, '83', 'c3')
    # No update check: it would offer the browser's releases.
    code(0x77e0f, '67e8dbbcad05', '909090909090')
    text(b'Parallax Browser starting', b'Big Red Racing')
    text(b'Parallax Browser is repairing its files...', b'Big Red Racing is repairing its files...')
    text(b"Parallax Browser couldn't install its files: %s", b"Big Red Racing couldn't install its files: %s")
    d[:] = d.replace(b'PPSA99207', TITLE_ID.encode())


def move_data(d):
    return d.replace(OLD_DIR, NEW_DIR)


def pictures(game):
    """The icon, the background and the start screen's cover."""
    from PIL import Image
    import art
    disc = ROOT / 'dist' / 'bigred' / 'BIGRED' / 'ALWAYS.WAP'
    if not disc.exists():
        sys.exit(f'missing: {disc} (run tools/add_game.py first: the icon uses the title screen of your disc)')
    sce = OUT / 'sce_sys'
    art.icon(GAME / 'title.jpg', disc).save(sce / 'icon0.png')
    im = art.cover(GAME / 'title.jpg')
    im.save(game / 'title.jpg', quality=93)
    k = max(3840 / im.width, 2160 / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = (im.width - 3840) // 2, (im.height - 2160) // 2
    im.crop((x, y, x + 3840, y + 2160)).save(sce / 'pic0.png')


def main():
    for p in (GAME / 'BigRedRacing.html', ENGINE / 'eboot.bin'):
        if not p.exists():
            sys.exit(f'missing: {p}')
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / 'sce_sys').mkdir(parents=True)
    # the engine
    eboot = bytearray((ENGINE / 'eboot.bin').read_bytes())
    size = len(eboot)
    patch_eboot(eboot)
    eboot = move_data(eboot)
    assert len(eboot) == size
    (OUT / 'eboot.bin').write_bytes(eboot)
    for f in ('ps5wk-child.elf', 'ps5wk-relaunch.elf'):
        (OUT / f).write_bytes(move_data((ENGINE / f).read_bytes()))
    for d in ('sce_module', 'ui', 'runtime'):
        shutil.copytree(ENGINE / d, OUT / d)
    for f in ('LICENSE', 'THIRD-PARTY-NOTICES.md'):
        shutil.copyfile(ENGINE / f, OUT / f)
    # the game: runtime/game, which the engine copies to /data/bigredrpt/game at the first start
    rt = OUT / 'runtime'
    shutil.copytree(GAME, rt / 'game', ignore=shutil.ignore_patterns('server', 'sw.js', 'manifest.webmanifest', 'LEEME.txt'))
    shutil.copyfile(ROOT / 'src' / 'ps5.js', rt / 'game' / 'ps5.js')
    ps5ify.run(rt / 'game')
    pictures(rt / 'game')
    page = rt / 'game' / 'BigRedRacing.html'
    html = page.read_text('utf-8')
    first = '<script src="js/lang.js">'
    if html.count(first) != 1:
        sys.exit('BigRedRacing.html: its first script is not js/lang.js any more')
    page.write_text(html.replace(first, f'<script>window.BRR_PS5_LANG = {json.dumps(LANG)};</script>\n'
                    '<script src="../bigred/files.js"></script>\n<script src="ps5.js"></script>\n' + first), 'utf-8', newline='\n')
    # the browser's switches: full screen, no ad blocker, no link server, no saved tabs, no loading bar
    for flag in ('full-screen', 'adblock-off', 'adblock-noupdate', 'push-off', 'no-session-restore', 'no-load-bar', 'no-webgpu'):
        (rt / flag).write_text('1\n')
    files = sorted(p.relative_to(rt).as_posix() for p in rt.rglob('*') if p.is_file() and p.name not in ('runtime-files.txt', 'runtime-version'))
    (rt / 'runtime-files.txt').write_text('\n'.join(files) + '\n', 'utf-8', newline='\n')
    h = hashlib.sha256()
    for f in files:
        h.update(f.encode() + b'\0' + (rt / f).read_bytes())
    (rt / 'runtime-version').write_text(h.hexdigest()[:16] + '\n', newline='\n')
    # the title
    param = json.loads((ENGINE / 'sce_sys' / 'param.json').read_text('utf-8'))
    version = (ROOT.parent / 'VERSION').read_text().strip().lstrip('v').split('.')
    param.update(titleId=TITLE_ID, conceptId=TITLE_ID[4:], contentId=f'UP9000-{TITLE_ID}_00-BIGREDREPORTPS50',
                 contentVersion='%02d.%03d.%03d' % tuple(int(x) for x in version[:3]))
    param['localizedParameters'] = {'defaultLanguage': 'en-US', 'en-US': {'titleName': 'Big Red Racing'}}
    (OUT / 'sce_sys' / 'param.json').write_text(json.dumps(param, indent=2) + '\n', 'utf-8', newline='\n')
    total = sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file())
    print(f'{OUT}: {total / 1048576:.0f} MB, {len(files)} runtime files, version {param["contentVersion"]}')


if __name__ == '__main__':
    main()
