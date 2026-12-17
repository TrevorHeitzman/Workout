#!/usr/bin/env python3
"""Builds the installable app (files in the repository root) from dev/. Run: python3 dev/build.py"""
import hashlib, json, pathlib, re, shutil
dev = pathlib.Path(__file__).resolve().parent
root = dev.parent
rd = lambda n: (dev / n).read_text(encoding='utf-8')

def swap(s, old, new):
    assert s.count(old) >= 1, f'not found in app.html: {old[:60]}'
    return s.replace(old, new, 1)

p = rd('app.html')
p = swap(p, '/*LIB*/', rd('lib/htm-preact.js').replace('</script', '<\\/script'))
p = swap(p, '/*ARTS*/0', rd('arts.json').replace('</', '<\\/'))
# status bar style must stay "default": "black-translucent" blurs the header and leaves a gap under the tabs on iOS 26+
head = ('<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">'
        '<meta name="apple-mobile-web-app-title" content="Workout"><meta name="apple-mobile-web-app-status-bar-style" content="default">'
        '<meta name="theme-color" content="#1f1f20"><link rel="manifest" href="manifest.webmanifest">'
        '<link rel="apple-touch-icon" href="icon-180.png"><link rel="icon" href="icon-192.png">\n')
p, n = re.subn(r'<meta name="claude:search"[^>]*>\n', lambda m: head, p, count=1)
assert n == 1
p = swap(p, 'html,body{height:100%}', 'html{background:#1f1f20;overscroll-behavior:none}html,body{height:100%}body{position:fixed;inset:0}')
p = swap(p, '<body>', '<body><div id="tp"></div>')   # opaque strip: stops iOS blurring the header
p = swap(p, '<script>!function', '<script src="local.js"></script>\n<script>!function')
(root / 'index.html').write_text(p, encoding='utf-8')
shutil.copy(dev / 'local.js', root / 'local.js')

icon = lambda size, **k: {"src": f"icon-{size}.png", "sizes": f"{size}x{size}", "type": "image/png", **k}
(root / 'manifest.webmanifest').write_text(json.dumps({
    "name": "Workout tracker", "short_name": "Workout", "start_url": "./", "scope": "./", "display": "standalone",
    "orientation": "portrait", "background_color": "#121212", "theme_color": "#1f1f20",
    "icons": [icon(192), icon(512), icon(512, purpose="maskable")]}))

version = hashlib.sha1((p + rd('local.js')).encode()).hexdigest()[:8]
(root / 'sw.js').write_text(rd('sw.js').replace('__VERSION__', version))
print('built', version, len(p), 'characters')
