"""What changes in the game's own files for the PS5 (on the copy in dist/, never in juego/).

- controller names: ✕ ○ □ △ L1 R1 L2 R2 touchpad Options, in every language
- Options without what the console or the port decides: screen, quality, keyboard, wheel, touch buttons
- Brazilian Portuguese in the place of the European one (lang/pt-BR.json)
Every replacement is checked: a new version of the game that changes one of these lines stops the build.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUTTONS = {'RT': 'R2', 'LT': 'L2', 'LB': 'L1', 'RB': 'R1', 'View': 'Touchpad', 'Select': 'Touchpad', 'Start': 'Options'}
SHAPES = {'A': '✕', 'B': '○', 'X': '□', 'Y': '△'}
CAPS = {'A': 'X', 'B': 'O', 'X': 'QUADRADO', 'Y': 'TRIANGULO'}   # the 1995 bitmap font has no shapes
# Spanish texts (the game's keys) that name controller buttons
NAMES_PAD = re.compile(r'\b(LB|RB|LT|RT|View|Select)\b|\bA (elegir|listo)\b')
NEW = {
    'Pulsa una casilla y después el botón que quieras.': {
        'en': 'Select a box, then press the button you want.', 'fr': 'Choisis une case, puis appuie sur le bouton voulu.',
        'de': 'Wähle ein Feld und drücke dann die gewünschte Taste.', 'it': 'Scegli una casella, poi premi il pulsante che vuoi.',
        'pt': 'Selecione um campo e depois pressione o botão desejado.'},
    'En carrera: Touchpad: cámara · Touchpad + △: iluminación original o moderna · Touchpad + □: modo foto': {
        'en': 'While racing: Touchpad: camera · Touchpad + △: original or modern lighting · Touchpad + □: photo mode',
        'fr': 'En course : Touchpad : caméra · Touchpad + △ : éclairage original ou moderne · Touchpad + □ : mode photo',
        'de': 'Im Rennen: Touchpad: Kamera · Touchpad + △: originale oder moderne Beleuchtung · Touchpad + □: Fotomodus',
        'it': 'In gara: Touchpad: telecamera · Touchpad + △: illuminazione originale o moderna · Touchpad + □: modalità foto',
        'pt': 'Na corrida: Touchpad: câmera · Touchpad + △: iluminação original ou moderna · Touchpad + □: modo foto'},
    'Stick izq.: mover · stick der.: mirar · R2/L2: subir/bajar · ✕: rápido · ○: salir': {
        'en': 'Left stick: move · right stick: look · R2/L2: up/down · ✕: fast · ○: exit', 'fr': 'Stick gauche : bouger · stick droit : regarder · R2/L2 : monter/descendre · ✕ : vite · ○ : quitter',
        'de': 'Linker Stick: bewegen · rechter Stick: umsehen · R2/L2: hoch/runter · ✕: schnell · ○: beenden', 'it': 'Stick sin.: muovi · stick des.: guarda · R2/L2: su/giù · ✕: veloce · ○: esci',
        'pt': 'Analógico esq.: mover · analógico dir.: olhar · R2/L2: subir/descer · ✕: rápido · ○: sair'},
    'Cruceta abajo: mostrar u ocultar': {'en': 'D-pad down: show or hide', 'fr': 'Croix bas : afficher ou masquer', 'de': 'Steuerkreuz runter: ein- oder ausblenden', 'it': 'Croce giù: mostra o nascondi', 'pt': 'Direcional para baixo: mostrar ou ocultar'},
    'Cruceta o stick: conducir y menús · ✕: aceptar · ○: atrás · R2 / L2: acelerar y frenar · □ / △: acciones del vehículo · Mantén Options: volver al juego moderno': {
        'en': 'D-pad or stick: drive and menus · ✕: accept · ○: back · R2 / L2: accelerate and brake · □ / △: vehicle actions · Hold Options: back to the modern game',
        'fr': 'Croix ou stick : conduire et menus · ✕ : valider · ○ : retour · R2 / L2 : accélérer et freiner · □ / △ : actions du véhicule · Maintenir Options : revenir au jeu moderne',
        'de': 'Steuerkreuz oder Stick: fahren und Menüs · ✕: bestätigen · ○: zurück · R2 / L2: Gas und Bremse · □ / △: Fahrzeugaktionen · Options halten: zurück zum modernen Spiel',
        'it': 'Croce o stick: guida e menu · ✕: conferma · ○: indietro · R2 / L2: accelera e frena · □ / △: azioni del veicolo · Tieni premuto Options: torna al gioco moderno',
        'pt': 'Direcional ou analógico: dirigir e menus · ✕: confirmar · ○: voltar · R2 / L2: acelerar e frear · □ / △: ações do veículo · Segure Options: voltar ao jogo moderno'},
    'SIGUIENTE': {'en': 'NEXT', 'fr': 'SUIVANTE', 'de': 'NÄCHSTE', 'it': 'PROSSIMA', 'pt': 'PRÓXIMA'},
}
ROUTE = {'en': 'route', 'fr': 'route', 'de': 'Route', 'it': 'percorso', 'pt': 'rota'}
YOU = {'en': 'You', 'fr': 'Toi', 'de': 'Du', 'it': 'Tu', 'pt': 'Você'}

CSS = ('.ps5off{display:none!important}'
       # the engine draws its own white box for a list, under the page's white text
       'select{-webkit-appearance:none!important;appearance:none!important;background-color:#1c2230!important;color:#f2f4f8!important;padding-right:30px!important;'
       "background-image:url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8'%3E%3Cpath d='M1 1l5 5 5-5' fill='none' stroke='%23aab' stroke-width='2'/%3E%3C/svg%3E\")!important;"
       'background-repeat:no-repeat!important;background-position:right 10px center!important}'
       '#seldlg{position:fixed;inset:0;z-index:9990;background:rgba(0,0,0,.72);display:flex;align-items:center;justify-content:center}'
       '#seldlg .card{width:min(560px,92vw);max-height:86vh;overflow:auto;padding:18px}#seldlg button{display:block;width:100%;text-align:left;margin:4px 0}'
       '#seldlg button.on{border-color:#e23b3b;font-weight:700}.hbtn.dnt.padfocus{color:#fff!important}#dosgame .dg_help{font-size:17px;color:#c8ccd4;bottom:2px}')
PICK = """  function pickOption(el) {
    const d = document.createElement('div'); d.id = 'seldlg'; d.innerHTML = '<div class="card"></div>'; const c = d.firstChild;
    d.end = v => { d.remove(); if (el.isConnected) navFocus(el); if (v != null && v !== el.value) { el.value = v; el.dispatchEvent(new Event('change')); sfx('BEEP4'); } else sfx('BEEP2'); };
    for (const o of el.options) { if (o.hidden || o.disabled) continue; const b = document.createElement('button'); b.textContent = o.textContent; if (el.closest('[data-notr]')) b.setAttribute('data-notr', ''); if (o.value === el.value) b.className = 'on'; b.onclick = () => d.end(o.value); c.appendChild(b); }
    document.body.appendChild(d); sfx('BEEP4'); navFocus(c.querySelector('.on') || c.querySelector('button'));
  }
"""


def sub(text, old, new, n=1, what=''):
    if text.count(old) != n:
        sys.exit(f'ps5ify: {what}: expected {n}, found {text.count(old)}: {old[:90]}')
    return text.replace(old, new)


def pad_text(s):
    caps = s.upper() == s and len(s) > 12
    s = re.sub(r'\b(RT|LT|LB|RB|View|Select|Start)\b', lambda m: BUTTONS[m[1]], s)
    return re.sub(r'(^|· |/|\+|, |: |\. )([ABXY])(?=[ :/)]|$)', lambda m: m[1] + (CAPS if caps else SHAPES)[m[2]], s)


def languages(js):
    f = js / 'lang.js'
    out, langs = [], {}
    for line in f.read_text('utf-8').split('\n'):
        m = re.match(r'(BRR\.I18N\.(\w\w) = )(\{.*\})(;?.*)$', line)
        if m:
            langs[m[2]] = json.loads(m[3])
            line = (m[1], m[2], m[4])
        out.append(line)
    if sorted(langs) != ['de', 'en', 'fr', 'it', 'pt']:
        sys.exit(f'ps5ify: lang.js: languages {sorted(langs)}')
    br, missing = ROOT / 'lang' / 'pt-BR.json', 0
    if not br.exists():
        br = None
    if br:
        br = json.loads(br.read_text('utf-8'))
        for k in langs['pt']['dict']:
            if k in br['dict']:
                langs['pt']['dict'][k] = br['dict'][k]
            else:
                missing += 1
        langs['pt']['dict'].update(br['texts1995'])
        have = {p[0]: p[1] for p in br['patterns']}
        langs['pt']['patterns'] = [[p[0], have.get(p[0], p[1])] + p[2:] for p in langs['pt']['patterns']]
        if missing:
            print(f'ps5ify: {missing} texts are not in lang/pt-BR.json yet (left in European Portuguese)')
    else:
        print('ps5ify: no lang/pt-BR.json: European Portuguese stays')
    keys = [k for k in langs['en']['dict'] if NAMES_PAD.search(k)]
    langs['es'] = {'dict': {k: k for k in keys}, 'patterns': []}
    for code, d in langs.items():
        for k in keys:
            if k in d['dict']:
                d['dict'][k] = pad_text(d['dict'][k])
        for k, t in NEW.items():
            if code != 'es':
                d['dict'][k] = t[code]
        if code != 'es':
            first = [['^Control (\\d+/\\d+)(.*)$', 'Checkpoint $1$2'], ['^(.*[ .·])Tú$', '$1' + YOU[code]], ['^ruta (\\d+)$', ROUTE[code] + ' $1']]
            if code == 'pt' and br:
                first += [[f'^(?:Equipo|Escudería) {es}(.*)$', f'Equipe {pt}$1'] for es, pt in (('Rojo', 'Vermelha'), ('Amarillo', 'Amarela'), ('Morado', 'Roxa'))]
            d['patterns'] = first + d['patterns']
        for k in list(d['dict']):   # keys of the PC's keyboard inside longer texts
            if '(V)' in k:
                d['dict'][k] = d['dict'][k].replace('(V)', '(↑)')
            if ' con V (o G' in k:
                d['dict'][k] = re.sub(r'\bV \([^)]*\)', 'R1', d['dict'][k])
    text = '\n'.join(x if isinstance(x, str) else x[0] + json.dumps(langs[x[1]], ensure_ascii=False) + x[2] for x in out)
    f.write_text(text.rstrip('\n') + '\nBRR.I18N.es = ' + json.dumps(langs['es'], ensure_ascii=False) + ';\n', 'utf-8', newline='\n')
    return langs


def run(game):
    js = game / 'js'
    langs = languages(js)

    f = js / 'i18n.js'
    s = f.read_text('utf-8')
    s = sub(s, "pt: 'Português' }", "pt: 'Português (Brasil)' }", what='i18n.js')
    s = sub(s, "'Supr', 'Inicio', 'Fin']", "'Supr', 'Inicio', 'Fin', 'MOON']", what='i18n.js')   # not inside MOON1
    s = sub(s, "if (!L || l === 'es') {", 'if (!L) {', what='i18n.js')
    s = sub(s, 'document.documentElement.lang = l;', "document.documentElement.lang = l === 'pt' ? 'pt-BR' : l;", what='i18n.js')
    s = sub(s, 'document.documentElement.lang = lang;', "document.documentElement.lang = lang === 'pt' ? 'pt-BR' : lang;", what='i18n.js')
    f.write_text(s, 'utf-8', newline='\n')

    f = js / 'main.js'
    s = f.read_text('utf-8')
    s = sub(s, "const PAD_N = ['A', 'B', 'X', 'Y', 'LB', 'RB', 'LT', 'RT', 'View', 'Menú',", "const PAD_N = ['✕', '○', '□', '△', 'L1', 'R1', 'L2', 'R2', 'Touchpad', 'Options',", what='main.js')
    s = sub(s, '<span><b data-notr>${b}</b><span>${n}</span></span>', "<span><b data-notr>${({ A: '✕', B: '○', X: '□', Y: '△', 'LB RB': 'L1 R1', 'Menú': 'Options' })[b] || b}</b><span>${n}</span></span>", what='main.js')
    s = sub(s, '<small>RB · E</small>', '<small>R1</small>', what='main.js')
    # a list opens with ✕ and shows its options (the engine draws no popup, and ←/→ changed values on the way past)
    s = sub(s, "for (const id of ['askdlg', 'padkb',", "for (const id of ['seldlg', 'askdlg', 'padkb',", what='main.js')
    s = sub(s, "  function navBack() {\n", PICK + "  function navBack() {\n    if ($('seldlg')) { $('seldlg').end(null); return; }\n    if ($('optpanel').hidden && BRR.editor3d && BRR.editor3d.isOpen()) { $('e3_hclose').click(); return; }\n    if ($('ed_exit') && visible($('ed_exit')) && navRoot().contains($('ed_exit'))) { $('ed_exit').click(); return; }\n", what='main.js')
    s = sub(s, "if (!el.options.length) return; navAdjust(el, 1) || (el.value = el.options[0].value, el.dispatchEvent(new Event('change'))); return; }", 'if (el.options.length) pickOption(el); return; }', what='main.js')
    s = sub(s, "(el.tagName === 'SELECT' || el.type === 'range') && navAdjust(el, dir === 'left' ? -1 : 1)", "el.type === 'range' && navAdjust(el, dir === 'left' ? -1 : 1)", what='main.js')
    # its list of good graphics cards knows no PS5 (full detail far away; 'auto' lowers it when a track is too much)
    s = sub(s, 'const GPU_BUENA = (() =>', 'const GPU_BUENA = true || (() =>', what='main.js')
    # names put in places the translator skips
    s, n = re.subn(r"'Equipo ' \+ (TEAM\[[^\]]+\]\.n)", r"BRR.t('Equipo ' + \1)", s)
    if n < 5 or s.count("'Tú'") < 5:
        sys.exit('ps5ify: the names in tables changed')
    s = s.replace("'Tú'", "BRR.t('Tú')")
    # each race starts at full resolution and detail, whatever the last one needed
    s = sub(s, "nPlayers = 1, net = null) {\n    if (!net && crazyPick === 'kart'", "nPlayers = 1, net = null) {\n    if (opt.autoRes !== false) { dyn = 1; dynDirty = true; AR.lo = AR.hi = AR.capT = 0; AR.cap = 1; AR.skip = 4; } detalle(0);\n    if (!net && crazyPick === 'kart'", what='main.js')
    # the laps of Grand Prix and Kanjo stay there
    s = sub(s, "    if (tt && $('m_laps').value === '0') $('m_laps').value = '3';", "    if (setQuickMode.own && !GPm && !KJm) $('m_laps').value = '0'; setQuickMode.own = GPm || KJm;\n    if (tt && $('m_laps').value === '0') $('m_laps').value = '3';", what='main.js')
    # the button being assigned does nothing else until it is released
    s = sub(s, "    const root = navRoot(), P = pads();\n", "    const root = navRoot(), P = pads();\n    if (kWait) kHeld = true; if (kHeld) { const b0 = {}; for (const gp of P) gp.buttons.forEach((b, i) => { if (b.pressed) b0[i] = true; }); navPrev = b0; if (!kWait && !Object.keys(b0).length) kHeld = false; return; }\n", what='main.js')
    s = sub(s, "  let navPadUsed = false, ", "  let kHeld = false, navPadUsed = false, ", what='main.js')
    # the pause menu always opens on its first button
    s = sub(s, "for (const gp of P) gp.buttons.forEach((b, i) => { if (b.pressed) b0[i] = true; }); navPrev = b0; navHint(null);", "for (const gp of P) gp.buttons.forEach((b, i) => { if (b.pressed) b0[i] = true; }); navPrev = b0; navHint(null); navMem.delete('pause'); if ($('pause').contains(document.activeElement)) document.activeElement.blur();", what='main.js')
    # the menu's chat stays on its last messages, unless the player scrolled up; the right stick scrolls it
    # (a scroll event can come after the box shrank: only a position that went up counts as scrolling up)
    s = sub(s, "    function render() { const atEnd = log.scrollTop + log.clientHeight >= log.scrollHeight - 30; log.textContent = '';",
            "    let follow = true, logY = 0; const toEnd = () => { if (!log.clientHeight) { follow = true; logY = 0; } else if (follow) { log.scrollTop = log.scrollHeight; logY = log.scrollTop; } };\n"
            "    log.addEventListener('scroll', () => { if (!log.clientHeight) return; const t = log.scrollTop; if (t + log.clientHeight >= log.scrollHeight - 30) follow = true; else if (t < logY - 1) follow = false; logY = t; }); new ResizeObserver(toEnd).observe(log);\n"
            "    function render() { const top0 = log.scrollTop; log.textContent = '';", what='main.js')
    s = sub(s, "      if (atEnd) log.scrollTop = log.scrollHeight; }\n", "      if (follow) toEnd(); else log.scrollTop = top0; }\n", what='main.js')
    s = sub(s, "find(x => can(x)); if (e) e.scrollTop += y * 16; }", "find(x => can(x)) || (root.id === 'menu' && can($('hc_log')) ? $('hc_log') : null); if (e) e.scrollTop += y * 16; }", what='main.js')
    s = sub(s, "d.title = tr('Clic derecho: editar o borrar'); ", '', what='main.js')   # no right click here
    s = sub(s, '`\\n${t.laps} vueltas.`', "`\\n${t.laps} ${+t.laps === 1 ? 'vuelta' : 'vueltas'}.`", what='main.js')
    s, n = re.subn(r"out\.join\(''\) \+ '<a href=.*?</a>'; el\.setAttribute", "out.join(''); el.setAttribute", s)
    if n != 1:
        sys.exit('ps5ify: the news box changed')
    f.write_text(s, 'utf-8', newline='\n')

    # the 1995 game in DOSBox: no mouse and no keyboard here
    f = js / 'dosgame.js'
    s = f.read_text('utf-8')
    s = sub(s, 'Flechas: conducir y moverse por los menús · Intro: aceptar · Esc: atrás · Ctrl / Alt: acciones del vehículo · + / −: resolución del juego (320×200 o 640×480) · F2: volver al juego moderno',
            next(k for k in NEW if k.startswith('Cruceta o stick')), what='dosgame.js')
    s = sub(s, "root.querySelector('.dg_touch').hidden = !('ontouchstart' in window || navigator.maxTouchPoints > 0);", "for (const q of ['.dg_touch', '.dg_f', '.dg_fs', '.dg_x']) root.querySelector(q).classList.add('ps5off'); this.padLoop();", what='dosgame.js')
    s = sub(s, 'cv.focus(); this.padLoop(); this.touch();', 'cv.focus();', what='dosgame.js')
    # tools/add_game.py already put the disc's data next to the game: reading the image again only adds a minute
    s = sub(s, 'if (cueName) {', 'if (false) {', what='dosgame.js')
    s = sub(s, "msg(cd ? '' : T('Sin la imagen del CD: no hay música ni sonidos de motor. Elige la carpeta que contiene BIGRED e IMAGE.img para tenerlos.'));", "msg('');", what='dosgame.js')
    s = sub(s, "const loop = () => { if (!this.on) {", "let held = 0; const loop = () => { if (!this.on) {", what='dosgame.js')
    s = sub(s, "set('enter', b(0));", "if (!b(9)) held = 0; else if (!held) held = performance.now(); else if (performance.now() - held > 1200) { for (const k in st) if (st[k]) this.key(k, false); this.close(); return; }\n          set('enter', b(0));", what='dosgame.js')
    f.write_text(s, 'utf-8', newline='\n')

    f = js / 'origmenu.js'
    s = f.read_text('utf-8')
    s = sub(s, "['TECLADO: FLECHAS O WASD', 'ESPACIO  FRENO DE MANO', 'MAYUS  NITRO   R  RECOLOCAR', 'C  CAMARA   ESC  PAUSA', '', 'MANDO:", "['MANDO:", what='origmenu.js')
    s = sub(s, "'Y RECOLOCAR', '', 'J2: FLECHAS  CTRL DCHA  INTRO']", "'TRIANGULO  RECOLOCAR', 'TOUCHPAD  CAMARA', 'OPTIONS  PAUSA']", what='origmenu.js')
    f.write_text(s, 'utf-8', newline='\n')

    f = game / 'BigRedRacing.html'
    s = f.read_text('utf-8')
    # whole groups of the options, hidden: the game's code still looks their controls up
    for title in ('Pantalla', 'Calidad'):
        s = sub(s, f'<section class="ogr"><h3>{title}</h3>', f'<section class="ogr ps5off"><h3>{title}</h3>', what='options')
    s = sub(s, '<section class="ogr" id="k_wheel" hidden>', '<section class="ogr ps5off" id="k_wheel" hidden>', what='options')
    for label in ('Marcador en pantallas anchas', 'Configurar', 'Mis canciones', 'Pausa al cambiar de ventana', 'Botones táctiles en pantalla'):
        s = sub(s, f'<div class="opt"><span>{label}</span>', f'<div class="opt ps5off"><span>{label}</span>', what='options')
    s = sub(s, '<p class="small"><button id="o_mymusic_clear">', '<p class="small ps5off"><button id="o_mymusic_clear">', what='options')
    s = sub(s, '<option value="mias">Mis canciones</option><option value="mezcla">Mezcla de las dos</option>', '', what='options')
    s = sub(s, '<p class="small onota">La física va siempre', '<p class="small onota ps5off">La física va siempre', what='options')
    s = sub(s, '<h3>Teclado y mando</h3>', '<h3>Mando</h3>', what='options')
    s = sub(s, '<option value="all">Teclado (un jugador)</option><option value="A">Teclado: jugador 1 (pantalla partida)</option><option value="B">Teclado: jugador 2 (pantalla partida)</option>', '', what='options')
    s = sub(s, 'Pulsa una casilla y después la tecla o el botón que quieras. Supr la deja vacía, Esc cancela.', 'Pulsa una casilla y después el botón que quieras.', what='options')
    s = sub(s, '<button class="hbtn small2" data-go="exit">', '<button class="hbtn small2 ps5off" data-go="exit">', what='menu')
    s, n = re.subn(r'(<div id="help">)Teclado: [^<]*<br>', r'\1', s)
    if n != 1:
        sys.exit('ps5ify: the help line changed')
    s, n = re.subn(r'<p class="small onota">Atajos: .*?</p>', '<p class="small onota">' + next(k for k in NEW if k.startswith('En carrera')) + '</p>', s)
    if n != 1:
        sys.exit('ps5ify: the shortcuts line changed')
    s = sub(s, 'WASD/stick: mover · ratón/stick der.: mirar · Q/E: subir/bajar · Mayús: rápido', next(k for k in NEW if k.startswith('Stick izq')), what='photo')
    s = sub(s, '<button id="ph_exit">Salir (F)</button>', '<button id="ph_exit">Salir</button>', what='photo')
    s = sub(s, 'Tab · cruceta abajo (mando): mostrar u ocultar', 'Cruceta abajo: mostrar u ocultar', what='derby')
    s = sub(s, '<button id="mp_imp" ', '<button id="mp_imp" class="ps5off" ', what='maps')
    s = sub(s, '<button class="hbtn" data-go="mods">', '<button class="hbtn ps5off" data-go="mods">', what='menu')   # mods come from a folder picker
    s = sub(s, '<button id="rpl_imp">', '<button id="rpl_imp" class="ps5off">', what='replays')
    s = sub(s, '</head>', '<style>' + CSS + '</style>\n</head>', what='page')
    f.write_text(s, 'utf-8', newline='\n')
    return langs


if __name__ == '__main__':   # show the controller texts, to read them over
    import shutil, tempfile
    sys.stdout.reconfigure(encoding='utf-8')
    with tempfile.TemporaryDirectory() as t:
        g = Path(t) / 'g'
        shutil.copytree(ROOT.parent / 'juego', g, ignore=shutil.ignore_patterns('music', 'mx', 'server'))
        L = run(g)
        for code, d in L.items():
            print('==', code)
            for k in L['es']['dict']:
                print('  ', d['dict'].get(k))
