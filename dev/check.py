import re
#!/usr/bin/env python3
"""Builds the app, then tests it in a phone-sized browser using made-up history.
Run: python3 dev/check.py    (needs: pip install playwright pillow && playwright install chromium)
Screenshots go to dev/shots/all.png (not committed): look at it after any visual change."""
import datetime as dt, os, functools, http.server, json, pathlib, subprocess, sys, threading
from playwright.sync_api import sync_playwright
from PIL import Image
dev = pathlib.Path(__file__).resolve().parent; shots = dev / 'shots'; shots.mkdir(exist_ok=True)
subprocess.run([sys.executable, dev / 'build.py'], check=True)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(dev.parent)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_port}/'
KEY = 'workout-tracker-v1'

ex = lambda i, n, c, g: dict(id=i, name=n, color=c, goal=g, pct=80, sets=3)
SEED = {'app/settings': {'ex': [ex('pushups', 'Push-ups', 'red', 50), ex('pullups', 'Pull-ups', 'blue', 20), ex('curls', 'Curls', 'purple', 25)],
                         'goal': 2, 'name': 'Sam', 'plan': [], 'start': '2030-04-01', 'testWeeks': 4, 'won': {}, 'kv': 1},
        'log/2030-04': {'days': {'2030-04-07': {'type': 'max', 's': {}, 'm': {'pushups': 20, 'pullups': 5, 'curls': 10}},
                                 '2030-04-09': {'type': 'train', 's': {'pushups': [16, 16, 16], 'pullups': [4, 4]}, 'm': {}}}}}
WED = dt.datetime(2030, 4, 17, 18, tzinfo=dt.timezone.utc)   # a Wednesday, 1 pm in Chicago
fails = []; pics = []
def ok(name, cond, extra=''):
    print('ok  ' if cond else 'FAIL', name, '' if cond else extra)
    if not cond: fails.append(name)

with sync_playwright() as p:
    cx = '/opt/pw-browsers/chromium'
    b = p.chromium.launch(executable_path=cx) if os.path.exists(cx) else p.chromium.launch()
    def page(seed=SEED, w=402, hh=812, real_clock=False):
        c = b.new_context(viewport={'width': w, 'height': hh}, timezone_id='America/Chicago', accept_downloads=True)
        g = c.new_page(); g.set_default_timeout(6000); g.errs = []
        g.on('pageerror', lambda e: g.errs.append(str(e)[:300]))
        if not real_clock: g.clock.install(time=WED)
        if seed: g.add_init_script(f"if(!localStorage.getItem('{KEY}'))localStorage.setItem('{KEY}',{json.dumps(json.dumps(seed))})")
        g.goto(URL); g.evaluate("document.documentElement.style.setProperty('--sb','34px')")
        g.tick = (lambda ms: g.wait_for_timeout(ms)) if real_clock else (lambda ms: (g.clock.run_for(ms), g.wait_for_timeout(60)))
        g.tick(900); return g
    def shot(g, name):
        g.tick(500); g.wait_for_timeout(400); f = shots / f'{name}.png'; g.screenshot(path=str(f)); pics.append(f)
    db = lambda g: json.loads(g.evaluate(f"localStorage.getItem('{KEY}')"))
    day = lambda g, d: db(g)['log/' + d[:7]]['days'][d]
    log = lambda g: g.locator('button:has-text("Log set"):visible')
    def streak(g):   # the streak lives on the You tab now
        g.click('nav >> text=You'); g.tick(200); t = ' '.join(g.locator('#streak').inner_text().split()); g.click('nav >> text=Today'); g.tick(200); return t
    def hold(g, loc):
        b = loc.bounding_box(); g.mouse.move(b['x'] + b['width'] / 2, b['y'] + b['height'] / 2); g.mouse.down(); g.tick(700); g.mouse.up(); g.tick(300)
    over = lambda g: g.evaluate("(()=>{const m=document.querySelector('.mid');return m.scrollHeight-m.clientHeight-(m.classList.contains('tw')?2:0)})()")
    inside = lambda g: g.evaluate("(()=>{const n=document.querySelector('nav').getBoundingClientRect();return n.bottom<=innerHeight&&document.documentElement.scrollWidth<=innerWidth})()")

    # a training day
    g = page(); shot(g, '1 training')
    ok('three exercises fit without scrolling', g.locator('.card').count() == 3 and over(g) <= 0, over(g))
    ok('targets are 80% of the last max', [g.locator('.card').nth(i).locator('.segs b').first.inner_text() for i in range(3)] == ['16', '4', '8'])
    ok('streak shows sessions toward the goal', '0 of 2' in streak(g), streak(g))
    ok('Today has no title row or streak, only the week', g.locator('header .ttl').count() == 0 and g.locator('.chip,.stk').count() == 0 and g.locator('.mid > .week').count() == 1 and g.locator('header .week').count() == 0)
    ok('the week row scrolls with the cards, not fixed', g.evaluate("()=>document.querySelector('.mid').contains(document.querySelector('.week'))"))
    ok('no note box on Today', g.locator('#note').count() == 0)
    ok('no divider between the week and the cards', g.evaluate("(()=>{const h=getComputedStyle(document.querySelector('header'));return h.borderBottomWidth==='0px'&&h.backgroundColor===getComputedStyle(document.body).backgroundColor})()"))
    f = g.locator('.fab').bounding_box(); n = g.locator('nav').bounding_box()
    ok('Add exercise is a round floating button above the tabs, on the right', f and f['width'] >= 56 and f['y'] + f['height'] <= n['y'] and f['x'] + f['width'] > 370 and g.locator('.add').count() == 0, (f, n))
    g.click('[aria-label="Add exercise"]'); g.tick(300); ok('the floating button opens Add exercise', g.locator('[role=dialog]').count() == 1); g.keyboard.press('Escape'); g.goto(URL); g.tick(900)
    ok('3 exercises use the small one-line cards too', g.locator('.card.one').count() == 3)
    g2 = page(); g2.locator('.week button').nth(4).click(); g2.tick(300)
    ok('a future day shows the same cards as today, with the log button', g2.locator('.card.one').count() == 3 and g2.locator('.card .wb.g').count() == 3 and g2.locator('.box.row').count() == 0)
    g2.locator('.card').first.locator('.wb.g').click(); g2.tick(400)
    ok('a set can be logged ahead on a future day', g2.locator('.card').first.locator('.segs b.on').count() == 1)
    g2.context.close()
    ok('no "3 sets of" line on the cards', g.locator('.card .sub').count() == 0 and 'sets of' not in g.locator('.mid').inner_text())
    ok('each set bar shows its reps above it', g.locator('.card').first.locator('.segs b').all_inner_texts() == ['16', '16', '16'], g.locator('.card').first.locator('.segs b').all_inner_texts())
    fc = g.locator('.card').first; h2, ar, wb = fc.locator('h2').bounding_box(), fc.locator('.art').bounding_box(), fc.locator('.wb').bounding_box(); cb = fc.bounding_box()
    ok('no reps box on training cards; the character sits between the name and the log button', g.locator('.card .step').count() == 0 and h2['x'] < ar['x'] < wb['x'] and ar['x'] + ar['width'] <= wb['x'] + 1, (h2, ar, wb))
    ok('the character sits inside its card', ar['y'] >= cb['y'] - 1 and ar['y'] + ar['height'] <= cb['y'] + cb['height'] + 1 and ar['width'] >= 70, (ar, cb))
    ok('cards show no last session', 'Last' not in g.locator('.card').first.inner_text(), g.locator('.card').first.inner_text())
    FAB = g.locator('.fab').bounding_box()
    log(g).first.click(); g.tick(200)
    ub = g.locator('.und').bounding_box(); fb = g.locator('.fab').bounding_box()
    ok('undo is a round icon button next to the +, and the + did not move', g.locator('.und svg').count() == 1 and g.locator('.und').inner_text().strip() == '' and abs((ub['y'] + ub['height'] / 2) - (fb['y'] + fb['height'] / 2)) < 1 and abs(fb['y'] - FAB['y']) < 1, (ub, fb))
    ok('Today can always be scrolled a little, so it bounces', g.evaluate("(()=>{const m=document.querySelector('.mid');return m.scrollHeight>m.clientHeight})()"))
    ok('logging a set saves it', day(g, '2030-04-17')['s']['pushups'] == [16])
    ok('a logged set shows what was done above its bar', g.locator('.card').first.locator('.segs b.on').all_inner_texts() == ['16'], g.locator('.card').first.locator('.segs b').all_inner_texts())
    g.click('[aria-label="Set 1, 16, change it"]'); g.click('[aria-label="More reps"]'); g.click('[aria-label="Done"]'); g.tick(200)
    ok('a logged set can be fixed', day(g, '2030-04-17')['s']['pushups'] == [17])
    ok('each set bar shows its weight under it, BW for bodyweight', g.locator('.card').first.locator('.wts button').all_inner_texts() == ['BW', 'BW', 'BW'], g.locator('.card').first.locator('.wts button').all_inner_texts())
    ok('a logged set saves its weight', day(g, '2030-04-17')['w']['pushups'] == [0], day(g, '2030-04-17').get('w'))
    g.locator('.card').first.locator('.wts button').nth(1).click(); g.tick(100); g.click('[aria-label="Heavier"]'); g.click('[aria-label="Heavier"]'); g.click('[aria-label="Done"]'); g.tick(200)
    ok('changing the weight of the next set carries to the sets after it', g.locator('.card').first.locator('.wts button').all_inner_texts() == ['BW', '10', '10'], g.locator('.card').first.locator('.wts button').all_inner_texts())
    log(g).first.click(); g.tick(200)
    ok('the next set is logged with the new weight', day(g, '2030-04-17')['w']['pushups'] == [0, 10], day(g, '2030-04-17').get('w'))
    g.locator('.card').first.locator('.wts button').first.click(); g.tick(100); g.click('[aria-label="Heavier"]'); g.click('[aria-label="Done"]'); g.tick(200)
    ok('a logged set\'s weight can be fixed', day(g, '2030-04-17')['w']['pushups'] == [5, 10], day(g, '2030-04-17').get('w'))
    g.click('[aria-label="Undo"]'); g.tick(200)
    ok('undo takes back the last edit (the weight fix)', day(g, '2030-04-17')['w']['pushups'] == [0, 10], day(g, '2030-04-17'))
    g.click('[aria-label="Undo"]'); g.tick(200)
    ok('undo again removes the last logged set and its weight', day(g, '2030-04-17')['s']['pushups'] == [17] and day(g, '2030-04-17')['w']['pushups'] == [0], day(g, '2030-04-17'))
    pc = g.locator('.card').first
    pc.locator('.segs button').nth(2).click(); g.tick(100)
    ok('the set editor is one pill bar: trash, reps, weight, done', g.locator('.bar.ed').count() == 1 and g.locator('.bar.ed').inner_text().replace('\n', ' ').strip() == '16 reps 10 lb', g.locator('.bar.ed').inner_text() if g.locator('.bar.ed').count() else 'none')
    g.click('[aria-label="More reps"]'); g.click('[aria-label="More reps"]'); g.tick(100)
    ok('a set still to do can get its own reps', day(g, '2030-04-17')['t']['pushups'][2] == 18 and pc.locator('.segs b').all_inner_texts() == ['17', '16', '18'], (day(g, '2030-04-17').get('t'), pc.locator('.segs b').all_inner_texts()))
    ad, sb = pc.locator('.ad').bounding_box(), pc.locator('.segs span').first.bounding_box()
    ok('while editing, a + sits after the set bars, centered on them', abs((ad['y'] + ad['height'] / 2) - (sb['y'] + sb['height'] / 2)) < 1 and ad['x'] > pc.locator('.segs span').nth(2).bounding_box()['x'], (ad, sb))
    pc.locator('.ad').click(); g.tick(100)
    ok('the + adds a set for that day', day(g, '2030-04-17')['n']['pushups'] == 4 and pc.locator('.segs span').count() == 4, day(g, '2030-04-17').get('n'))
    for _ in range(3): pc.locator('.ad').click(); g.tick(100)
    w0, w1 = [pc.locator('.segs').nth(i).locator('span').first.bounding_box()['width'] for i in (0, 1)]
    ww0, ww1 = [pc.locator('.wts').nth(i).locator('button').first.bounding_box()['width'] for i in (0, 1)]
    ok('with 7 sets, the bars in the second row are the same size as the first row', abs(w0 - w1) < .5 and abs(ww0 - ww1) < .5, (w0, w1, ww0, ww1))
    for _ in range(3): pc.locator('.ad').click(); g.tick(100)
    rows = pc.locator('.segs')
    ok('10 sets is the most: they wrap into a second row of 5 and the + goes away', day(g, '2030-04-17')['n']['pushups'] == 10 and rows.count() == 2 and rows.nth(1).locator('[data-si]').count() == 5 and rows.nth(1).bounding_box()['y'] > rows.nth(0).bounding_box()['y'] + 20 and pc.locator('.ad').count() == 0, (day(g, '2030-04-17').get('n'), rows.count()))
    ok('the card grows to fit the second row', pc.bounding_box()['height'] > 130, pc.bounding_box())
    ar, r0, r1 = pc.locator('.art').bounding_box(), pc.locator('.segs').nth(0).bounding_box(), pc.locator('.wts').nth(1).bounding_box()
    ok('with two rows, the character is centered between them', abs((ar['y'] + ar['height'] / 2) - (r0['y'] + r1['y'] + r1['height']) / 2) < 2, (ar, r0, r1))
    H10 = pc.bounding_box()['height']
    g.click('[aria-label="Remove this set"]'); g.tick(100)
    ok('after deleting a set, undo shows right away', g.locator('.und').count() == 1)
    g.click('[aria-label="Undo"]'); g.tick(100)
    ok('undo brings the deleted set back', day(g, '2030-04-17')['n']['pushups'] == 10, day(g, '2030-04-17').get('n'))
    pc.locator('.segs [data-si="9"]').click(); g.tick(100); g.click('[aria-label="Remove this set"]'); g.tick(8200)
    ok('undo goes away after 8 seconds', g.locator('.und').count() == 0)
    sel = lambda: [int(x.get_attribute('data-si')) for x in pc.locator('.segs [data-si][aria-pressed=true]').all()]
    ok('deleting a set moves the editor to the set before it', day(g, '2030-04-17')['n']['pushups'] == 9 and g.locator('.bar.ed').count() == 1 and sel() == [8], (sel(), day(g, '2030-04-17').get('n')))
    seg = lambda k: pc.locator(f'.segs [data-si="{k}"]')
    seg(8).click(); g.tick(100)
    ok('tapping the selected set again deselects it and closes the editor', g.locator('.bar.ed').count() == 0)
    for k in (6, 7, 8): seg(k).click(); g.tick(80)
    ok('tapping more sets selects them all', sel() == [6, 7, 8], sel())
    g.click('[aria-label="More reps"]'); g.tick(100); t = day(g, '2030-04-17')['t']['pushups']
    ok('changing reps sets every selected set to the same number', t[6] == t[7] == t[8] and t[8] is not None, t)
    def slide(a, b):
        p0 = seg(a).bounding_box(); g.mouse.move(p0['x'] + 17, p0['y'] + 15); g.mouse.down(); g.tick(50)
        for k in range(a, b + 1):
            q = seg(k).bounding_box(); g.mouse.move(q['x'] + 17, q['y'] + 15, steps=4); g.tick(30)
        g.mouse.up(); g.tick(700)
    slide(1, 3)
    ok('sliding across sets selects them', sel() == [1, 2, 3, 6, 7, 8], sel())
    slide(2, 3)
    ok('sliding from a selected set deselects the ones slid over', sel() == [1, 6, 7, 8] and g.locator('.mid .swp[style*=scale]').count() == 0, sel())
    seg(8).click(); seg(7).click(); seg(6).click(); seg(1).click(); g.tick(100)
    ok('setup: nothing selected', g.locator('.bar.ed').count() == 0)
    p0, p4 = seg(0).bounding_box(), seg(4).bounding_box(); y = p0['y'] + 15
    g.mouse.move(p0['x'] + 17, y); g.mouse.down(); g.tick(30); g.mouse.move(p4['x'] + 17, y - 70, steps=1); g.tick(30); g.mouse.up(); g.tick(700)
    ok('a quick slide, even above the card, selects every set between with no gaps', sel() == [0, 1, 2, 3, 4], sel())
    g.mouse.move(p4['x'] + 17, y); g.mouse.down(); g.tick(30); g.mouse.move(p0['x'] + 17 + (p4['x'] - p0['x']) * 0.5, y - 30, steps=2); g.tick(30); g.mouse.up(); g.tick(700)
    ok('sliding back from a selected set deselects the range, judged by column only', sel() == [0, 1], sel())
    seg(0).click(); seg(1).click(); g.tick(100)
    q8 = seg(8).bounding_box(); g.mouse.move(p0['x'] + 17, y); g.mouse.down(); g.tick(30); g.mouse.move(q8['x'] + 17, q8['y'] + 15, steps=3); g.tick(30); g.mouse.up(); g.tick(700)
    ok('a slide stays on its own row: from set 1 toward set 9 selects 1 to 4 only', sel() == [0, 1, 2, 3], sel())
    for k in (0, 1, 2, 3): seg(k).click(); g.tick(50)
    g.mouse.move(p0['x'] + 17, y); g.mouse.down(); g.tick(30); g.mouse.move(p0['x'] + 20, y + 60, steps=4); g.tick(30); g.mouse.up(); g.tick(700)
    ok('moving up or down from a set does not select it (that is a scroll)', g.locator('.bar.ed').count() == 0, sel() if g.locator('.bar.ed').count() else [])
    g.evaluate('''()=>{const b=document.querySelector('.card [data-si="2"]'),r=b.getBoundingClientRect(),o={bubbles:true,pointerId:7,clientX:r.x+10,clientY:r.y+10,isPrimary:true};b.dispatchEvent(new PointerEvent('pointerdown',o));b.dispatchEvent(new PointerEvent('pointercancel',o))}'''); g.tick(700)
    ok('when the phone takes a touch for scrolling, the set is not selected', g.locator('.bar.ed').count() == 0)
    for k in (1, 6, 7, 8): seg(k).click(); g.tick(50)
    g.click('[aria-label="Remove this set"]'); g.tick(100)
    ok('the trash removes all selected sets, then sits on the set before', day(g, '2030-04-17')['n']['pushups'] == 5 and sel() == [0], (day(g, '2030-04-17').get('n'), sel()))
    ok('5 sets while editing: the + gets its own full row, same card size as with more sets', abs(pc.bounding_box()['height'] - H10) < 1.5 and pc.locator('.segs').count() == 2, (pc.bounding_box(), H10))
    seg(0).click(); seg(3).click(); seg(4).click(); g.tick(100); g.click('[aria-label="Remove this set"]'); g.tick(100)
    ok('back to 3 sets, on the set before', day(g, '2030-04-17')['n']['pushups'] == 3 and pc.locator('.segs').count() == 1 and sel() == [2], (day(g, '2030-04-17').get('n'), sel()))
    g.click('[aria-label="Done"]'); g.tick(100)
    ok('done closes the editor', g.locator('.bar.ed').count() == 0)
    d0 = day(g, '2030-04-17'); w0 = g.evaluate("()=>JSON.parse(localStorage.getItem('workout-tracker-v1'))['app/settings'].ex[0].wt")
    seg(1).click(); g.tick(100); g.click('[aria-label="More reps"]'); g.click('[aria-label="Heavier"]'); seg(2).click(); g.click('[aria-label="Remove this set"]'); g.tick(100)
    g.mouse.click(200, 650); g.tick(200)
    ok('tapping elsewhere while editing closes the editor and throws the changes away', g.locator('.bar.ed').count() == 0 and day(g, '2030-04-17') == d0 and g.evaluate("()=>JSON.parse(localStorage.getItem('workout-tracker-v1'))['app/settings'].ex[0].wt") == w0, (day(g, '2030-04-17'), d0))
    seg(1).click(); g.tick(100); g.click('[aria-label="More reps"]'); g.click('[aria-label="Done"]'); g.tick(100); d1 = day(g, '2030-04-17')
    ok('done keeps the changes and offers undo', d1 != d0 and g.locator('.und').count() == 1)
    g.click('[aria-label="Undo"]'); g.tick(100)
    ok('undo takes the whole edit back', day(g, '2030-04-17') == d0, (day(g, '2030-04-17'), d0))
    pc.locator('.art').click(); g.tick(50)
    ok('tapping a character makes it wiggle', 'hop' in (pc.locator('.art').get_attribute('style') or ''), pc.locator('.art').get_attribute('style'))
    ok('no rest timer after a set', g.locator('text=Resting').count() == 0 and g.locator('text=Ready when you are').count() == 0)
    g.tick(700); g.click('h2:text-is("Push-ups")'); g.tick(300)
    ok('tapping an exercise name on Today opens its detail screen', g.locator('.dhero').count() == 1 and 'Push-ups' in g.inner_text('.dhero') and g.locator('nav [aria-current=page]').inner_text().strip() == 'Today')
    g.click('[aria-label="Back"]'); g.tick(300)
    ok('back returns to the cards', g.locator('.dhero').count() == 0 and g.locator('h2:text-is("Curls")').count() == 1)
    g.click('h2:text-is("Push-ups")'); g.tick(200); g.click('nav >> text=Today'); g.tick(200)
    ok('the Today tab closes the detail screen, staying on the same day', g.locator('.dhero').count() == 0 and g.locator('h2:text-is("Curls")').count() == 1)
    ok('tapping elsewhere on a card opens nothing', g.locator('[role=dialog]').count() == 0)
    q = g.locator('h2:text-is("Curls")').bounding_box(); x, y = q['x'] + 120, q['y'] + 10
    g.mouse.move(x, y); g.mouse.down(); [g.mouse.move(x - 15 * i, y) for i in range(1, 18)]; g.mouse.up(); g.tick(700)
    ok('swiping left removes an exercise for the day', g.locator('h2:text-is("Curls")').count() == 0)
    fb = g.locator('.fab').bounding_box()
    ok('the + is the same round button in the same spot after removing one', g.locator('.fab').count() == 1 and g.locator('.pl').count() == 0 and abs(fb['x'] - FAB['x']) < 1 and abs(fb['y'] - FAB['y']) < 1, (fb, FAB))
    ok('removing shows no message bar, just the round undo button', g.locator('.slot .bar').count() == 0 and g.locator('.und').count() == 1)
    g.click('[aria-label="Undo"]'); g.tick(300); ok('undo brings it back', g.locator('h2:text-is("Curls")').count() == 1)
    ok('no "Bring back" link on Today', g.locator('text=Bring back').count() == 0)
    names = lambda: [t.strip() for t in g.locator('.mid .swp h2').all_inner_texts()]
    n0 = names(); d0 = day(g, '2030-04-17')['s']; q = g.locator('.mid .swp').first.bounding_box(); x, y = q['x'] + 150, q['y'] + 20
    g.mouse.move(x, y); g.mouse.down(); g.tick(500)
    ok('holding a card lifts it to be moved', g.evaluate("()=>!!document.querySelector('.mid .swp[style*=scale]')"))
    [g.mouse.move(x, y + 12 * i) for i in range(1, 11)]; g.tick(100); g.mouse.up(); g.tick(600)
    ok('dragging a held card down moves it below the next one, and logs nothing', names() == [n0[1], n0[0]] + n0[2:] and g.locator('.mid .swp[style*=scale]').count() == 0 and day(g, '2030-04-17')['s'] == d0, (n0, names()))
    ok('the new order is saved for later workouts', [e['name'] for e in g.evaluate("()=>JSON.parse(localStorage.getItem('workout-tracker-v1'))['app/settings'].ex")][:2] == [n0[1], n0[0]])
    q = g.locator('.mid .swp').nth(1).bounding_box(); x, y = q['x'] + 150, q['y'] + 20
    g.mouse.move(x, y); g.mouse.down(); g.tick(500); [g.mouse.move(x, y - 12 * i) for i in range(1, 11)]; g.tick(100); g.mouse.up(); g.tick(600)
    ok('and it can be moved back up', names() == n0, names())
    ok('moving a card can be undone', g.locator('.und').count() == 1)
    def finish():
        for _ in range(12):
            if not log(g).count(): break
            log(g).first.click(); g.tick(80)
        g.tick(3000)
    finish(); shot(g, '2 workout done'); ok('finishing celebrates', g.locator('text=Workout done!').count() == 1)
    tx = g.locator('[aria-label=Celebration]').inner_text(); ok('the summary shows reps and weight lifted for each exercise and in total', 'lifted' in tx and tx.count(' reps') >= 3 and ' lb' in tx and 'bodyweight' in tx, tx)
    g.click('text=Continue'); g.tick(300)
    dc = g.locator('.card.dn')
    ok('when all is done, the done card sits above the exercises', g.evaluate("()=>{const m=document.querySelector('.mid'),b=m.querySelector('.scn'),c=m.querySelector('.card');return !!b&&!!c&&b.getBoundingClientRect().top<c.getBoundingClientRect().top}") and g.locator('.scn .cf i').count() > 20)
    shot(g, '2b done card on top')
    g.click('.scn'); g.tick(3000)
    ok('tapping the done card shows the summary again', g.locator('text=Workout done!').count() == 1)
    g.click('text=Continue'); g.tick(300)
    a0 = g.locator('.card.dn .art').first.bounding_box(); c0 = g.locator('.card.dn').first.bounding_box()
    ok('a finished card keeps its character in the same spot', abs((a0['x'] - c0['x']) - 222) < 1.5 and abs((a0['y'] - c0['y']) - 11.5) < 1.5, (a0, c0))
    ok('a finished card keeps its sets, goes grey, has the DONE stamp and a plain check', dc.count() >= 1 and dc.first.locator('.stamp').inner_text() == 'DONE' and dc.first.locator('.segs span').count() >= 3 and dc.first.locator('.wb.ok').count() == 1 and g.locator('.fin').count() == 0, dc.count())
    nm = dc.first.locator('h2').inner_text().strip(); eid = {'Push-ups': 'pushups', 'Pull-ups': 'pullups', 'Curls': 'curls'}[nm]
    dc.first.locator('.wb.ok').click(); g.tick(300)
    ok('tapping the check on a finished card resets that exercise', g.locator('.card.dn').count() == dc.count() and day(g, '2030-04-17')['s'][eid] == [] and g.locator('.scn').count() == 0, day(g, '2030-04-17')['s'])
    g.click('[aria-label="Undo"]'); g.tick(300)
    ok('and undo puts its sets back', len(day(g, '2030-04-17')['s'][eid]) >= 3 and g.locator('.scn').count() == 1, day(g, '2030-04-17')['s'])
    g2 = g; g = page(); g.click('[aria-label="Add exercise"]'); g.tick(300)
    ok('Add exercise starts on Just today, listed first', g.locator('[role=dialog] [aria-pressed=true]').inner_text().startswith('Just') and g.locator('[role=dialog] [aria-pressed]').first.inner_text().startswith('Just'))
    g.locator('[role=dialog] .it[aria-label^="Remove "]').first.click(); g.tick(300)
    ok('removing one from your workouts keeps the page open', g.locator('[role=dialog]').count() == 1)
    ok('removing one from your workouts shows no message bar', g.locator('.bar.ok').count() == 0)
    ok('no "Bring it back" wording', g.locator('text=Bring it back').count() == 0)
    g.locator('[role=dialog] .it[aria-label^="Add "]').first.click(); g.tick(300)
    ok('adding shows no "is back" or "added" message', g.locator('text=is back').count() == 0 and g.locator('.bar.ok').count() == 0)
    g.keyboard.press('Escape'); g.tick(300)
    ok('on today there is no Today shortcut', g.locator('.tdy').count() == 0)
    g.locator('.week button').nth(1).click(); g.tick(300)
    ok('on another day a Today shortcut shows above the tabs', g.locator('.tdy').count() == 1 and g.locator('.tdy').bounding_box()['y'] + 44 <= g.locator('nav').bounding_box()['y'])
    g.click('.tdy'); g.tick(300)
    ok('the Today shortcut goes back to today', g.locator('.week .sel').inner_text().split()[-1] == '17' and g.locator('.tdy').count() == 0, g.locator('.week .sel').inner_text())
    g.close(); g = g2
    g.locator('.week button').nth(1).click(); g.tick(300); finish(); shot(g, '3 week complete')
    ok('reaching the weekly goal celebrates', g.locator('text=Week complete!').count() == 1)
    g.click('text=Continue'); g.tick(300); before = streak(g); ok('streak is 1 week', '1' in before, before)
    g.click('nav >> text=You'); g.click('#streak'); g.tick(300); shot(g, '4 streak'); g.click('[role=dialog] [aria-label="Raise goal"]'); g.tick(200); g.click('text=Keep going'); g.tick(300)
    ok('raising the goal never takes a week away', streak(g) == before, streak(g))
    for t in ('Progress', 'History', 'You'):
        g.click(f'nav >> text={t}'); shot(g, '5 ' + t); ok(t + ' fits the screen', inside(g))
    ok('no errors while training', not g.errs, g.errs)

    # progress: max tests as bars, no next max test box
    g = page(); g.click('nav >> text=Progress'); g.tick(300)
    ok('a picked goal has no outline', g.locator('.gz').first.evaluate("e=>getComputedStyle(e).boxShadow") == 'none')
    ok('progress is one page: no title, no Goals / Analytics switch', g.locator('header h1').count() == 0 and g.locator('.sg.ps').count() == 0)
    ok('one page order: goal and max chart, reps each week, the exercise details, all goals, training activity', [x.split('\n')[0].strip() for x in g.locator('.mid .box h2').all_inner_texts()][1:] == ['Last time', 'Strength', 'Records', 'All goals', 'Training activity'], g.locator('.mid .box h2').all_inner_texts())
    # volume chart: title outside the box, a button that cycles 1w / 1mo / 6mo / 1y / All, bars or a line, average line
    ok('volume title sits above its box', g.locator('h2.oth').inner_text() == 'Volume' and g.locator('.rbox h2').count() == 0)
    rc = g.locator('.rcyc:not(.ric)'); seen = [rc.inner_text()]
    for _ in range(4): rc.click(); g.tick(100); seen.append(rc.inner_text())
    ok('with under a year of history the button cycles 1w, 1mo, 6mo, 1y, then back (no All)', seen == ['1w', '1mo', '6mo', '1y', '1w'], seen)
    sub = lambda: g.locator('.rbox .rsub').inner_text()
    ok('1w runs Sunday to Saturday with its dates shown', g.locator('.rb > div').count() == 7 and ''.join(g.locator('.rx span').all_inner_texts()) == 'SMTWTFS' and 'Apr 14 – 20' in sub(), sub())
    ok("today's letter is white in 1w", g.locator('.rx span.on').inner_text() == 'W' and g.locator('.rx span.on').evaluate("e=>getComputedStyle(e).color") == 'rgb(255, 255, 255)')
    bb = g.locator('.rch').bounding_box(); g.mouse.move(bb['x'] + 30, bb['y'] + 60); g.mouse.down(); g.tick(50)
    ok('an empty day cannot be picked', g.locator('.rb > div.on').count() == 0 and 'Apr 14' in sub()); g.mouse.up()
    ok('no average text under the chart', g.locator('.rft').count() == 0 and g.locator('.rbox >> text=Average').count() == 0)
    rc.click(); g.tick(100)   # 1mo: Mar 19 - Apr 17, push-ups only on Apr 9 (bar 21)
    ok('1mo has a bar per day for 30 days', g.locator('.rb > div').count() == 30)
    bb = g.locator('.rch').bounding_box(); y = bb['y'] + bb['height'] / 2; X = lambda i: bb['x'] + bb['width'] * (i + .5) / 30
    g.mouse.move(X(21), y); g.mouse.down(); g.tick(50)
    ok('touching the chart picks that day and shows its date and reps', sub() == 'Tue, Apr 9' and g.locator('.rbox .rtot b').inner_text() == '48' and g.locator('.rb > div.on').count() == 1, sub())
    g.mouse.up(); g.tick(50)
    ok('lifting the finger goes back to the total', 'Mar 19' in sub() and g.locator('.rb > div.on').count() == 0, sub())
    g.mouse.move(X(20), y); g.mouse.down(); g.tick(50)
    ok('a day with no reps cannot be picked', g.locator('.rb > div.on').count() == 0 and 'Mar 19' in sub(), sub())
    g.mouse.move(X(21), y, steps=3); g.tick(50)
    ok('sliding across the chart picks the day with reps', sub() == 'Tue, Apr 9', sub())
    g.mouse.move(X(29), y, steps=6); g.tick(50)
    ok('sliding on over empty days keeps the last pick', sub() == 'Tue, Apr 9', sub())
    g.mouse.up(); g.tick(50)
    rc.click(); g.tick(100); ok('6mo has a bar per month', g.locator('.rb > div').count() == 6 and ' – Apr 2030' in sub(), sub())
    rc.click(); g.tick(100); ok('1y has a bar per month', g.locator('.rb > div').count() == 12)
    ok('the chart has an average line when there are reps', g.locator('.rch u').count() == 1)
    tops = g.evaluate("[...document.querySelectorAll('.rb i')].map(i=>[i.getBoundingClientRect().height,+i.style.height.replace('%','')])")
    ch = g.locator('.rch').evaluate("e=>e.clientHeight")
    ok('bars are as tall as their value says, so equal-to-average bars meet the average line', all(abs(h - p_ * ch / 100) < 1 for h, p_ in tops), (ch, tops))
    xb = lambda: [round(b['x'] + b['width'] / 2) for b in [s_.bounding_box() for s_ in g.locator('.rx span').all()]]
    lb = xb(); barx = g.locator('.rb > div').nth(11).bounding_box(); barx = barx['x'] + barx['width'] / 2
    g.click('.ric'); g.tick(100)
    cb = g.locator('.rch.ln svg circle').last.bounding_box()
    ok('switching to the line chart keeps the labels in place', xb() == lb, (lb, xb()))
    ok('line points sit over the bar centres', abs(cb['x'] + cb['width'] / 2 - barx) < 1.5, (cb, barx))
    bb = g.locator('.rch').bounding_box(); g.mouse.move(bb['x'] + bb['width'] - 4, bb['y'] + 60); g.mouse.down(); g.tick(50)
    ok('the line chart can be touched too: a line, no dot', g.locator('.rch .rsl').count() == 1 and sub() == 'April 2030', sub())
    g.mouse.up(); g.tick(50); ok('lifting the finger removes the line', g.locator('.rch .rsl').count() == 0)
    ok('the chart button switches to a line chart', g.locator('.rch.ln path').count() >= 1 and g.locator('.rb').count() == 0)
    g.click('.ric'); g.tick(100); ok('back to bars', g.locator('.rb').count() == 1)
    rc.click(); g.tick(100); ok('after 1y comes 1w when there is no All', rc.inner_text() == '1w')
    ok('no repeated max by test chart', g.locator('text=max by test').count() == 0)
    ok('progress has no next max test box', g.locator('.mid >> text=Next max test').count() == 0)
    ok('max tests show as a chart with their value', g.locator('.mtc circle').count() == 1 and '20' in g.locator('.mtc').text_content(), g.locator('.mtc').count())
    ok('goal half circles are solid arcs', g.locator('.gz path').count() >= 4)
    g.locator('.gz').nth(1).click(); g.tick(400)
    ok('tapping a goal opens that exercise', g.locator('.box h2').first.inner_text() == 'Pull-ups', g.locator('.box h2').first.inner_text())
    ok('no errors on progress', not g.errs, g.errs); g.close()

    # progress lists every exercise he has done, even one removed from his workouts; the chart dates start at the first test
    S7 = json.loads(json.dumps(SEED)); S7['app/settings']['ex'][2]['off'] = True
    S7['app/settings']['ex'].append(ex('dips', 'Dips', 'slate', 30)); S7['app/settings']['ex'][-1]['off'] = True
    for i, dd in enumerate(['2030-02-03', '2030-02-10', '2030-02-17', '2030-02-24', '2030-03-03', '2030-03-10', '2030-03-17']):
        S7.setdefault('log/' + dd[:7], {'days': {}})['days'][dd] = {'type': 'max', 's': {}, 'm': {'pushups': 12 + i}}
    g = page(S7); g.click('nav >> text=Progress'); g.tick(300)
    ok('progress shows a pill for each exercise done, removed or not', [x.strip() for x in g.locator('.pick button').all_inner_texts()] == ['Push-ups', 'Pull-ups', 'Curls'], g.locator('.pick button').all_inner_texts())
    ok('the max test chart starts its dates at the first test', 'Feb 3' in g.locator('.mtc').text_content() and 'Apr 7' in g.locator('.mtc').text_content(), g.locator('.mtc').text_content())
    g.locator('.gz').nth(2).click(); g.tick(600)
    ok('picking a goal scrolls the pills to it', g.evaluate("(()=>{const k=document.querySelector('.pick'),b=k.querySelector('[aria-pressed=true]'),q=b.getBoundingClientRect(),z=k.getBoundingClientRect();return q.left>=z.left-1&&q.right<=z.right+1})()") and g.locator('.pick [aria-pressed=true]').inner_text() == 'Curls')
    ok('max tests are a line chart', g.locator('.mtc circle').count() >= 1 and g.locator('.mtc rect').count() == 0)
    g.close()
    S8 = json.loads(json.dumps(SEED)); S8['app/settings']['ex'][1]['goal'] = 0
    g = page(S8); g.click('nav >> text=Progress'); g.tick(300)
    ok('a goal that is not set says so', 'No goal' in g.locator('.gz').nth(1).text_content() and g.locator('.gz').nth(1).locator('path').count() == 1, g.locator('.gz').nth(1).text_content())
    g.click('.pick >> text=Pull-ups'); g.tick(200)
    ok('an exercise without a goal shows no percentage', 'No goal set' in g.locator('.box').first.inner_text() and '%' not in g.locator('.box h2').first.evaluate('e=>e.parentElement.innerText'), g.locator('.box').first.inner_text())
    ok('no errors without a goal', not g.errs, g.errs); g.close()

    # max tests: weight on rep maxes, weight-only maxes, and goals as 29/100
    S6 = json.loads(json.dumps(SEED)); S6['app/settings']['ex'].append(ex('bench', 'Bench press', 'slate', 225)); S6['app/settings']['ex'][-1]['mk'] = 'lb'
    g = page(S6); hold(g, g.locator('.week button.now')); g.tick(300); g.locator('.it >> text=Max test').click(); g.tick(300); shot(g, '6b max test with weight')
    ok('max test cards look like training cards', g.locator('.card.one.nb').count() == 4 and g.locator('.segs.mx').count() == 4)
    ok('max cards show the number to beat above the bar and the weight below', g.locator('.segs.mx b').first.inner_text() == '20' and g.locator('.wts button').first.inner_text() == 'BW' and g.locator('.wts button').nth(3).inner_text() == 'lb')
    g.locator('.segs.mx button').nth(1).click(); g.tick(200)
    ok('tapping a max opens the edit bar', g.locator('.bar.ed').count() == 1 and g.locator('.bar.ed [aria-label="Remove this set"]').count() == 0)
    g.click('.bar.ed [aria-label="More"]'); g.tick(100)
    for _ in range(2): g.click('.bar.ed [aria-label="More weight"]'); g.tick(100)
    ok('the edit bar changes the max and its weight', g.locator('.bar.ed .num').nth(0).inner_text() == '6 reps' and g.locator('.bar.ed .num').nth(1).inner_text() == '10 lb', g.locator('.bar.ed').inner_text())
    g.mouse.click(200, 120); g.tick(200)
    ok('tapping elsewhere closes the edit bar and puts the number back', g.locator('.bar.ed').count() == 0 and g.locator('.segs.mx b').nth(1).inner_text() == '5' and g.locator('.wts button').nth(1).inner_text() == 'BW', g.locator('.segs.mx').nth(1).inner_text())
    g.locator('.segs.mx button').nth(1).click(); g.tick(200); g.click('.bar.ed [aria-label="More"]'); g.tick(100)
    for _ in range(2): g.click('.bar.ed [aria-label="More weight"]'); g.tick(100)
    g.click('.bar.ed [aria-label="Done"]'); g.tick(300)
    ok('the edit bar check keeps the change without saving the max', not day(g, '2030-04-17')['m'].get('pullups') and g.locator('.segs.mx b').nth(1).inner_text() == '6' and g.locator('.wts button').nth(1).inner_text() == '10', (day(g, '2030-04-17'), g.locator('.segs.mx').nth(1).inner_text()))
    g.locator('.card').nth(1).locator('.wb').click(); g.tick(300)
    ok('a max test saves its weight', day(g, '2030-04-17').get('mw', {}).get('pullups') == 10 and day(g, '2030-04-17')['m'].get('pullups') == 6, day(g, '2030-04-17'))
    ok('a saved max shows as done, like a finished training card', g.locator('.card').nth(1).get_attribute('class').count('dn') == 1 and g.locator('.wts button').nth(1).inner_text() == '10', g.locator('.card').nth(1).get_attribute('class'))
    g.locator('.card').nth(3).locator('.segs.mx button').click(); g.tick(200)
    ok('a weight max is changed in pounds, with no weight button', g.locator('.bar.ed .num').count() == 1 and g.locator('.bar.ed .num').inner_text() == '225 lb' or 'lb' in g.locator('.bar.ed .num').inner_text(), g.locator('.bar.ed').inner_text())
    g.mouse.click(200, 120); g.tick(200)
    g.locator('.card').nth(1).locator('.segs.mx button').click(); g.tick(200); g.click('.bar.ed [aria-label="More"]'); g.tick(100); g.click('.bar.ed [aria-label="Done"]'); g.tick(200)
    ok('changing a saved max in the edit bar updates it', day(g, '2030-04-17')['m'].get('pullups') == 7, day(g, '2030-04-17'))
    g.locator('.card').nth(1).locator('.wb').click(); g.tick(300)
    ok('tapping the check on a saved max clears it', not day(g, '2030-04-17')['m'].get('pullups') and g.locator('.und').count() == 1, day(g, '2030-04-17'))
    ok('max cards with weight stay inside the screen', inside(g)); ok('no errors on weighted max tests', not g.errs, g.errs)
    g.click('nav >> text=Progress'); g.tick(300)
    ok('goals show the percentage and name only', g.locator('.gz .mu').count() == 0 and '20/50' not in g.locator('.gz').first.inner_text())
    g.click('nav >> text=You'); g.tick(200)
    ok('each exercise can choose its max test type', g.locator('select[id^=mk-]').count() == 4)
    g.close()

    # more than 3 exercises: every card turns into one line so all fit
    S5 = json.loads(json.dumps(SEED)); S5['app/settings']['ex'] += [ex('squats', 'Squats', 'green', 60), ex('dips', 'Dips', 'gold', 30)]
    g = page(S5); shot(g, '1c five exercises')
    ok('5 exercises use one-line cards', g.locator('.card.one').count() == 5)
    ok('5 exercises fit without scrolling', over(g) <= 0, over(g))
    lc, fb = g.locator('.card.one').last.bounding_box(), g.locator('.fab').bounding_box()
    ok('the floating button covers no card', lc['y'] + lc['height'] <= fb['y'], (lc, fb))
    ok('one-line log buttons are easy to tap', all(min(x['width'], x['height']) >= 44 for x in (g.locator('.card.one .wb').nth(i).bounding_box() for i in range(5))))
    log(g).nth(3).click(); g.tick(200)
    ok('logging from a one-line card saves it', len(day(g, '2030-04-17')['s'].get('squats', [])) == 1, day(g, '2030-04-17'))
    ok('no errors with one-line cards', not g.errs, g.errs)

    # max test day, set by hand
    g = page(); hold(g, g.locator('.week button.now')); g.tick(300); g.locator('.it >> text=Max test').click(); g.tick(300); shot(g, '6 max test')
    ok('max tests fit without scrolling', over(g) <= 0, over(g))
    ok('max test buttons stay inside their cards', g.evaluate("[...document.querySelectorAll('.card')].every(c=>c.getBoundingClientRect().bottom-c.querySelector('.wb').getBoundingClientRect().bottom>=8)"))
    g.locator('.segs.mx button').first.click(); g.tick(200)
    for _ in range(5): g.click('.bar.ed [aria-label="More"]'); g.tick(50)
    g.click('.bar.ed [aria-label="Done"]'); g.tick(100)
    ok('the edit bar check does not log the max', not day(g, '2030-04-17')['m'].get('pushups'), day(g, '2030-04-17'))
    g.locator('.card').nth(0).locator('.wb').click(); g.tick(100)
    for _ in range(2): g.locator('.card').nth(_ + 1).locator('.wb').click(); g.tick(100)
    g.tick(3000); shot(g, '7 new max'); ok('a new max celebrates', g.locator('text=New max!').count() == 1)
    ok('the max is saved', day(g, '2030-04-17')['m']['pushups'] == 25 and not g.errs, g.errs)

    # sizes and first open
    for w, hh in ((360, 640), (375, 667), (440, 894), (1000, 700)):
        g = page(None if w == 360 else SEED, w, hh); shot(g, f'8 {w}'); ok(f'fits {w}x{hh}', inside(g) and not g.errs, g.errs)

    # backup, restore, offline (service worker needs the real clock)
    g = page(None, real_clock=True); g.click('nav >> text=You'); good = shots / 'workout-backup.json'; bad = shots / 'bad.json'
    good.write_text(json.dumps({'app': 'workout-tracker', 'v': 1, 'docs': SEED})); bad.write_text('{}')
    g.set_input_files('#rst', str(bad)); g.tick(300); ok('a wrong file is refused', g.locator('text=That isn’t a workout backup').count() == 1); g.click('text=OK')
    g.set_input_files('#rst', str(good)); g.tick(300); g.click('[role=dialog] >> text=Restore'); g.tick(1500)
    ok('a backup restores', db(g) == SEED)
    with g.expect_download() as d: g.click('nav >> text=You'); g.click('button:has-text("Save a backup")')
    ok('a backup saves everything', json.loads(pathlib.Path(d.value.path()).read_text())['docs'] == SEED)
    g.evaluate('navigator.serviceWorker.ready.then(()=>1)'); g.context.set_offline(True); g.reload(); g.tick(3500)
    ok('opens with no signal', g.locator('nav').count() == 1 and db(g) == SEED and not g.errs, g.errs)
    # ?demo: a separate made-up log; the real one is never read or written
    g = page(); real = g.evaluate(f"localStorage.getItem('{KEY}')")
    g.goto(URL + '?demo'); g.tick(900)
    dm = json.loads(g.evaluate("localStorage.getItem('workout-tracker-demo')") or '{}')
    ok('demo mode fills its own log', len(dm.get('app/settings', {}).get('ex', [])) == 5 and sum(k.startswith('log/') for k in dm) >= 3)
    ok('demo mode leaves the real log alone', g.evaluate(f"localStorage.getItem('{KEY}')") == real and 'Bench press' in g.inner_text('body'))
    g.click('nav >> text=Progress'); g.tick(400)
    ok('demo Progress shows a max test chart', g.locator('.mtc circle').count() >= 5, str(g.errs))
    g.locator('.pick button', has_text='Bench press').click(); g.tick(300)
    ok('a weight goal counts lb, not reps', '40 more lb to reach 225 lb' in ' '.join(g.inner_text('body').split()), g.inner_text('body')[:300])
    # weighted lifts are one rep max tests; an old log with reps-style curls moves over once
    old = json.loads(json.dumps(SEED)); del old['app/settings']['kv']
    g = page(old); cu = [e for e in db(g)['app/settings']['ex'] if e['id'] == 'curls'][0]
    ok('curls become a one rep max, with no goal in the old unit', cu.get('mk') == 'lb' and cu.get('goal') == 0 and cu.get('kd') == '2030-04-17' and db(g)['app/settings'].get('kv') == 1, cu)
    pu = [e for e in db(g)['app/settings']['ex'] if e['id'] == 'pushups'][0]
    ok('push-ups stay max reps', 'mk' not in pu and pu['goal'] == 50)
    ok('old curl tests stay in the log', day(g, '2030-04-07')['m']['curls'] == 10)
    g.click('nav >> text=Progress'); g.tick(300); g.locator('.pick button', has_text='Curls').click(); g.tick(300)
    ok('curls chart starts fresh, labelled one rep max', 'One rep max' in g.inner_text('.mid') and g.locator('.mtc').count() == 0, g.inner_text('.mid')[:200])
    g.locator('.pick button', has_text='Push-ups').click(); g.tick(300)
    ok('push-ups chart is labelled max reps', 'Max reps' in g.inner_text('.mid'))
    g.click('nav >> text=Today'); g.tick(200)
    for n, want in (('Hammer curls', 'lb'), ('Wall sit', 'time'), ('Burpees', 'reps')):
        g.locator('.fab, [aria-label="Add exercise"]').first.click(); g.tick(300); g.fill('#own', n); g.click('text=Add >> nth=-1'); g.tick(400)
        x = [e for e in db(g)['app/settings']['ex'] if e['name'] == n]
        got = x and ('time' if x[0].get('sec') else x[0].get('mk', 'reps'))
        ok(f'a new "{n}" gets the right max test type', got == want, x)
    ok('no errors with max test types', not g.errs, g.errs)
    # exercise details: max, goal, max tests and history from a name on Today; the rest on Progress
    g = page(); g.goto(URL + '?demo'); g.tick(900); g.click('nav >> text=Progress'); g.tick(300)
    rc = g.locator('.rcyc:not(.ric)'); seen = [rc.inner_text()]
    for _ in range(5): rc.click(); g.tick(100); seen.append(rc.inner_text())
    ok('with over a year of history All comes after 1y', seen == ['1w', '1mo', '6mo', '1y', 'All', '1w'], seen)
    for _ in range(4): rc.click(); g.tick(100)
    yrs = g.locator('.rx span').all_inner_texts()
    ok('All shows a bar per year', len(yrs) == 6 and all(len(y) == 4 and y.isdigit() for y in yrs) and g.locator('.rbox .rsub').inner_text().startswith('Since '), (yrs, g.locator('.rbox .rsub').inner_text()))
    rc.click(); g.tick(100)
    g.locator('.pick button', has_text='Curls').click(); g.tick(300)
    hs = [x.split('\n')[0].strip() for x in g.locator('.mid .box h2').all_inner_texts()]
    ok('Progress shows last time, strength, records and pounds lifted', hs[1:6] == ['Last time', 'Strength', 'Records', 'Pounds lifted', 'All goals'] and g.locator('.dst:not(.in)').count() == 1 and g.locator('.dhero').count() == 0, (hs, g.locator('.dst').count(), g.locator('.dhero').count()))
    ok('records list best max test, heaviest set, best set, estimated max', [x.strip() for x in g.locator('.drc .g b').all_inner_texts()] == ['Best max test', 'Heaviest set', 'Best set', 'Estimated max'], g.locator('.drc .g b').all_inner_texts())
    ok('strength chart has max test dots', g.locator('.dtc circle').count() >= 4)
    g.locator('.pick button', has_text='Push-ups').click(); g.tick(300)
    ok('no pounds lifted box without weight', 'Pounds lifted' not in g.inner_text('.mid'))
    g.click('nav >> text=Today'); g.tick(300); g.click('h2:text-is("Curls")'); g.tick(300)
    tx = ' '.join(g.inner_text('.mid').split())
    ok('Today: a name shows current max, goal, max tests and history only', 'ONE REP MAX 55 lb' in tx and '15 more lb to reach 70 lb' in tx and g.locator('.dbk').count() == 1 and [x.strip() for x in g.locator('.dsec h2').all_inner_texts()] == ['Max tests', 'History'] and g.locator('.mtc circle').count() >= 4, tx[:200])
    ok('the header card is not squashed', g.locator('.dhero').bounding_box()['height'] > 150)
    ok('history shows reps and weight totals', bool(re.search(r'\b\d+ reps\b', g.inner_text('.dh'))) and bool(re.search(r'\b\d{1,2},\d{3} lb\b', g.inner_text('.dh'))), g.inner_text('.dh')[:200])
    n0 = g.locator('.dh > .row').count(); g.click('text=See all'); g.tick(200)
    ok('history shows 6, then all', n0 == 6 and g.locator('.dh > .row').count() > 6)
    g.click('[aria-label="Back"]'); g.tick(300); g.click('h2:text-is("Plank")'); g.tick(300)
    ok('a timed exercise counts seconds', 'LONGEST HOLD' in g.inner_text('.dhero') and 'sec' in g.inner_text('.dhero'))
    ok('no errors on the detail screens', not g.errs, g.errs)
    # the You tab switch does the same inside the Home Screen app
    g = page(); real = g.evaluate(f"localStorage.getItem('{KEY}')")
    g.click('nav >> text=You'); g.tick(200); g.click('text=Show demo data'); g.wait_for_timeout(600); g.tick(900)
    ok('You tab switches to demo data', 'Bench press' in g.inner_text('body') and g.evaluate(f"localStorage.getItem('{KEY}')") == real)
    g.click('nav >> text=You'); g.tick(200)
    ok('demo shows it is on at the top of You', g.locator('.box:visible').first.inner_text().strip().startswith('Demo data is on'), g.locator('.box:visible').first.inner_text()[:80])
    g.click('text=Back to my log'); g.wait_for_timeout(600); g.tick(900)
    ok('Back to my log brings the real log back', 'Bench press' not in g.inner_text('body') and g.evaluate("localStorage.getItem('workout-demo')") is None, str(g.errs))
    b.close()

W, H = 300, 606; sheet = Image.new('RGB', (W * 7, H * ((len(pics) + 6) // 7)), 'gray')
for i, f in enumerate(pics):
    im = Image.open(f).convert('RGB'); im.thumbnail((W - 6, H - 6)); sheet.paste(im, (W * (i % 7), H * (i // 7)))
sheet.save(shots / 'all.png')
print('\nALL PASSED' if not fails else f'\n{len(fails)} FAILED: ' + ', '.join(fails)); sys.exit(bool(fails))
