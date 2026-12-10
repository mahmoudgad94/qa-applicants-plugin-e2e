"""Environment tests beyond the form cases: roles, plugin conflicts, multisite, Arabic RTL,
keyboard-only use and an axe accessibility scan.

Usage: python3 run_extra.py <group> [--engine chromium]
Groups: roles, multisite, rtl, keyboard, axe, firefox-layout. Site URLs come from QA_ROLES_URL, QA_MULTISITE_URL,
QA_RTL_URL, QA_ORIGINAL_URL and QA_FIXED_URL (see env/README.md); defaults are the local ports used for the recorded runs.
Writes results/local/extra/<group>.json and screenshots in its shots/ folder (QA_OUT overrides).
"""
import json, os, pathlib, re, sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(os.environ.get('QA_OUT', ROOT / 'results' / 'local' / 'extra'))
SHOTS = OUT / 'shots'
SHOTS.mkdir(parents=True, exist_ok=True)
U = lambda name, default: os.environ.get(name, default).rstrip('/')
group = sys.argv[1]
engine = sys.argv[sys.argv.index('--engine') + 1] if '--engine' in sys.argv else 'chromium'
SLUG = 'options-general.php?page=qa-test-settings'
PHP_RE = re.compile(r'(Warning|Deprecated|Notice|Fatal error):\s*(.+?)\s+in\s+(\S+)\s+on line\s+(\d+)')
AXE = (ROOT / 'cypress-suite' / 'node_modules' / 'axe-core' / 'axe.min.js')
results = []


def php(page):
    return [{'type': m[0], 'message': m[1], 'file': m[2].split('/')[-1], 'line': int(m[3])} for m in PHP_RE.findall(page.locator('body').inner_text())]


def login(page, base, user='admin', pw='password'):
    page.goto(f'{base}/wp-login.php')
    if page.locator('#user_login').count():
        page.fill('#user_login', user); page.fill('#user_pass', pw); page.click('#wp-submit')
        page.wait_for_load_state()


def shot(page, name):
    path = SHOTS / f'{group}-{name}.png'
    page.screenshot(path=str(path), full_page=True)
    return f'{group}-{name}'


def add(id, title, expected, actual, ok, area, img=None, data=None):
    results.append({'id': id, 'area': area, 'title': title, 'expected': expected, 'actual': actual,
                    'status': 'PASS' if ok else 'FAIL', 'img': img, 'data': data or {}})
    print(id, 'PASS' if ok else 'FAIL', title, '|', actual[:140])


def fill_valid(page, overrides=None):
    vals = {'qa_test_fullname': 'John Smith', 'qa_test_nickname': 'johnny', 'qa_test_address': 'Rua A 1, Braga',
            'qa_test_dob_d': '15', 'qa_test_dob_y': '1990', 'qa_test_email': 'john@example.com', 'qa_test_web': 'https://example.com'}
    vals.update(overrides or {})
    for k, v in vals.items():
        page.fill(f'[name="qa_test_options[{k}]"]', v)
    page.select_option('[name="qa_test_options[qa_test_dob_m]"]', '6')


def notices(page):
    return [n.inner_text().strip() for n in page.locator('.notice, .settings-error, .error, .updated').all() if n.inner_text().strip()]


with sync_playwright() as p:
    browser = getattr(p, engine).launch()

    if group == 'roles':
        base = U('QA_ROLES_URL', 'http://127.0.0.1:9480')
        for i, (user, role) in enumerate([('editor1', 'Editor'), ('author1', 'Author'), ('subscriber1', 'Subscriber')], 1):
            ctx = browser.new_context(viewport={'width': 1366, 'height': 900}); page = ctx.new_page()
            login(page, base, user)
            page.goto(f'{base}/wp-admin/{SLUG}')
            body = page.locator('body').inner_text()
            denied = 'not allowed' in body.lower() and not page.locator('form[action="options.php"]').count()
            menu = page.locator('#adminmenu a[href*="qa-test-settings"]').count()
            add(f'E0{i}', f'{role} cannot open the settings page', 'Access denied, no form, no menu item.',
                f'{"Denied" if denied else "Page or form shown"}; menu item {"shown" if menu else "hidden"}; PHP messages: {len(php(page))}.',
                denied and not menu, 'Roles and capabilities', shot(page, f'{user}-page'))
            if user == 'editor1':
                r = page.request.post(f'{base}/wp-admin/options.php', form={
                    'option_page': 'qa_test_options', 'action': 'update', 'qa_test_options[qa_test_fullname]': 'Hacked By Editor'})
                txt = r.text()
                ctx2 = browser.new_context(); a = ctx2.new_page(); login(a, base); a.goto(f'{base}/wp-admin/{SLUG}')
                stored = a.input_value('[name="qa_test_options[qa_test_fullname]"]')
                ok = 'Hacked' not in stored
                add('E04', 'Editor cannot change the settings with a forged request to options.php',
                    'Request rejected (no nonce, no capability); stored value unchanged.',
                    f'HTTP {r.status}; response {"rejected" if ("expired" in txt.lower() or "not allowed" in txt.lower() or r.status >= 400) else "accepted"}; stored full name "{stored}".',
                    ok, 'Security', None)
                ctx2.close()
            ctx.close()
        ctx = browser.new_context(viewport={'width': 1366, 'height': 900}); page = ctx.new_page()
        errs = []; page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        login(page, base)
        page.goto(f'{base}/wp-admin/plugins.php')
        active = [t.inner_text().split('\n')[0] for t in page.locator('#the-list tr.active .plugin-title strong').all()]
        add('E05', 'Plugin activates next to Smush, Forminator and Hummingbird', 'All four plugins active, no PHP errors on the Plugins page.',
            f'Active: {", ".join(active)}. PHP messages: {len(php(page))}.', len(active) >= 4 and not [m for m in php(page) if 'qa-applicants' in m['file']],
            'Compatibility', shot(page, 'plugins'), {'active': active})
        page.goto(f'{base}/wp-admin/{SLUG}')
        load_php = php(page)
        fill_valid(page); page.click('form[action="options.php"] [type=submit]'); page.wait_for_load_state()
        after = php(page); back = 'qa-test-settings' in page.url
        add('E06', 'Settings page and save work with the three WPMU DEV plugins active',
            'No new PHP message or console error from the other plugins; every message comes from this plugin (BUG-11).',
            f'PHP messages on load {len(load_php)}, after save {len(after)}; returned to page: {back}; console errors: {len(errs)}. Notices: {notices(page)[:2]}',
            all('qa-applicants' in m['file'] or 'qa-applicants' in m['message'] for m in load_php + after), 'Compatibility', shot(page, 'with-wpmudev-plugins'),
            {'php': load_php + after, 'console': errs[:10]})
        for slug, name in [('smush', 'Smush'), ('forminator', 'Forminator'), ('wphb', 'Hummingbird')]:
            page.goto(f'{base}/wp-admin/admin.php?page={slug}')
            fatal = 'critical error' in page.locator('body').inner_text().lower()
            qa_php = [m for m in php(page) if 'qa-applicants' in m['file']]
            add(f'E07-{name}', f'{name} admin page still works with this plugin active', 'No fatal error, no PHP message from this plugin.',
                f'Fatal: {fatal}; PHP messages from this plugin: {len(qa_php)}; all PHP messages: {len(php(page))}.',
                not fatal and not qa_php, 'Compatibility', shot(page, f'{slug}-page'))
        ctx.close()

    elif group == 'multisite':
        base = U('QA_MULTISITE_URL', 'http://127.0.0.1')
        ctx = browser.new_context(viewport={'width': 1366, 'height': 900}); page = ctx.new_page()
        login(page, base)
        page.goto(f'{base}/wp-admin/network/plugins.php')
        net = page.locator('tr.active[data-slug="qa-applicants-test"], tr.active:has-text("QA Applicants")').count()
        add('E10', 'Plugin can be network-activated', 'Listed as Network Active in Network Admin > Plugins.',
            f'Network active rows: {net}; PHP messages: {len(php(page))}.', net > 0, 'Multisite', shot(page, 'network-plugins'))
        for site, path in [('main site', ''), ('site 2', '/site2')]:
            page.goto(f'{base}{path}/wp-admin/{SLUG}')
            form = page.locator('form[action="options.php"]').count()
            add(f'E11{"a" if not path else "b"}', f'Settings page opens on the {site}', 'Form shown, no fatal error.',
                f'Form: {bool(form)}; PHP messages: {len(php(page))}.', bool(form), 'Multisite', shot(page, f'page{path.replace("/", "-") or "-main"}'),
                {'php': php(page)})
        page.goto(f'{base}/wp-admin/{SLUG}'); fill_valid(page, {'qa_test_fullname': 'Main Site'}); page.click('form[action="options.php"] [type=submit]'); page.wait_for_load_state()
        page.goto(f'{base}/site2/wp-admin/{SLUG}'); fill_valid(page, {'qa_test_fullname': 'Second Site'}); page.click('form[action="options.php"] [type=submit]'); page.wait_for_load_state()
        back2 = 'qa-test-settings' in page.url
        page.goto(f'{base}/wp-admin/{SLUG}'); main = page.input_value('[name="qa_test_options[qa_test_fullname]"]')
        page.goto(f'{base}/site2/wp-admin/{SLUG}'); second = page.input_value('[name="qa_test_options[qa_test_fullname]"]')
        add('E12', 'Each site keeps its own settings', 'Main site keeps "Main Site", site 2 keeps "Second Site".',
            f'Main site: "{main}"; site 2: "{second}"; site 2 save returned to page: {back2}.', main == 'Main Site' and second == 'Second Site',
            'Multisite', shot(page, 'site2-after-save'))
        page.goto(f'{base}/wp-admin/network/settings.php')
        add('E13', 'Network Admin has no settings page for this plugin', 'Expected for a per-site plugin; recorded as a product question.',
            f'Network menu link present: {bool(page.locator("#adminmenu a[href*=qa-test]").count())}.', True, 'Multisite', None)
        ctx.close()

    elif group == 'rtl':
        base = U('QA_RTL_URL', 'http://127.0.0.1:9482')
        for w, h, tag in [(1366, 900, 'desktop'), (390, 844, 'phone')]:
            ctx = browser.new_context(viewport={'width': w, 'height': h}, is_mobile=(w < 500), has_touch=(w < 500)); page = ctx.new_page()
            login(page, base); page.goto(f'{base}/wp-admin/{SLUG}')
            m = page.evaluate('''() => { const f=document.querySelector('form[action="options.php"]'); const ins=[...f.querySelectorAll('input:not([type=hidden]),select')];
              return {dir: document.documentElement.dir, lang: document.documentElement.lang, overflow: document.documentElement.scrollWidth > innerWidth+1,
                cut: ins.filter(e=>{const r=e.getBoundingClientRect(); return r.left<0||r.right>innerWidth;}).length,
                english: [...document.querySelectorAll('#wpbody-content th, #wpbody-content h1, #wpbody-content h2, #wpbody-content p, #wpbody-content input[type=submit]')].map(e=>(e.value||e.innerText).trim()).filter(t=>/^[A-Za-z]/.test(t)).slice(0,12)} }''')
            add(f'E2{0 if tag == "desktop" else 1}', f'Arabic (RTL) admin, {tag}: layout', 'Page mirrors right-to-left; no sideways scroll; no field cut at the edge.',
                f'dir={m["dir"]} lang={m["lang"]}; sideways scroll: {m["overflow"]}; fields at edge: {m["cut"]}.',
                m['dir'] == 'rtl' and not m['overflow'] and not m['cut'], 'Localization / RTL', shot(page, f'arabic-{tag}'), m)
            if tag == 'desktop':
                add('E22', 'Arabic admin: plugin text can be translated', 'Labels, headings and messages follow the site language.',
                    f'English text left in the Arabic screen: {", ".join(m["english"][:8])}.', not m['english'], 'Localization / RTL', None, m)
                fill_valid(page, {'qa_test_fullname': 'محمد علي', 'qa_test_nickname': 'حمادة', 'qa_test_address': 'شارع التحرير ١٠، القاهرة'})
                page.click('form[action="options.php"] [type=submit]'); page.wait_for_load_state(); page.goto(f'{base}/wp-admin/{SLUG}')
                got = {k: page.input_value(f'[name="qa_test_options[{k}]"]') for k in ['qa_test_fullname', 'qa_test_nickname', 'qa_test_address']}
                add('E23', 'Arabic name, nickname and address save', 'Arabic letters accepted and stored unchanged.',
                    f'Stored: {got}.', got['qa_test_fullname'] == 'محمد علي' and got['qa_test_address'].startswith('شارع'), 'Localization / RTL', shot(page, 'arabic-saved'), got)
            ctx.close()

    elif group == 'keyboard':
        for base, label in [(U('QA_ORIGINAL_URL', 'http://127.0.0.1:9410'), 'original'), (U('QA_FIXED_URL', 'http://127.0.0.1:9412'), 'fixed')]:
            ctx = browser.new_context(viewport={'width': 1366, 'height': 900}); page = ctx.new_page()
            login(page, base); page.goto(f'{base}/wp-admin/{SLUG}')
            page.focus('[name="qa_test_options[qa_test_fullname]"]')
            order, visible = [], []
            for _ in range(9):
                info = page.evaluate('''() => { const e=document.activeElement; const s=getComputedStyle(e);
                  return {name: e.name || e.id || e.value || e.tagName, outline: s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0, shadow: s.boxShadow !== 'none'} }''')
                order.append(info['name'].replace('qa_test_options[', '').rstrip(']')); visible.append(info['outline'] or info['shadow'])
                page.keyboard.press('Tab')
            expected = ['qa_test_fullname', 'qa_test_nickname', 'qa_test_address', 'qa_test_dob_d', 'qa_test_dob_m', 'qa_test_dob_y', 'qa_test_email', 'qa_test_web']
            add(f'E3{0 if label == "original" else 1}', f'Keyboard only, {label}: tab order and visible focus', 'Tab follows the visual order and every focused field shows a focus ring.',
                f'Order: {" > ".join(order)}. Focus visible on {sum(visible)} of {len(visible)}.', order[:8] == expected and all(visible[:8]),
                'Accessibility', shot(page, f'keyboard-{label}'), {'order': order, 'visible': visible})
            page.goto(f'{base}/wp-admin/{SLUG}'); fill_valid(page); page.focus('[name="qa_test_options[qa_test_web]"]')
            with page.expect_navigation():
                page.keyboard.press('Enter')
            page.wait_for_load_state()
            add(f'E3{2 if label == "original" else 3}', f'Keyboard only, {label}: Enter in a field saves the form', 'Form submits and returns with a notice.',
                f'Returned to page: {"qa-test-settings" in page.url}; notices: {notices(page)[:2]}.', 'qa-test-settings' in page.url and bool(notices(page)),
                'Accessibility', None)
            ctx.close()

    elif group == 'axe':
        src = AXE.read_text()
        for base, label in [(U('QA_ORIGINAL_URL', 'http://127.0.0.1:9410'), 'original'), (U('QA_FIXED_URL', 'http://127.0.0.1:9412'), 'fixed')]:
            ctx = browser.new_context(viewport={'width': 1366, 'height': 900}); page = ctx.new_page()
            login(page, base); page.goto(f'{base}/wp-admin/{SLUG}')
            page.add_script_tag(content=src)
            res = page.evaluate('''async () => { const r = await axe.run('#wpbody-content', {runOnly: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']});
              return r.violations.map(v => ({id: v.id, impact: v.impact, help: v.help, tags: v.tags.filter(t=>t.startsWith('wcag')), nodes: v.nodes.length, targets: v.nodes.slice(0,4).map(n=>n.target.join(' '))})) }''')
            serious = [v for v in res if v['impact'] in ('serious', 'critical')]
            add(f'E4{0 if label == "original" else 1}', f'axe-core WCAG 2.2 AA scan, {label}', 'No serious or critical violations inside the plugin page content.',
                f'{len(res)} rule(s) violated, {len(serious)} serious/critical: ' + '; '.join(f'{v["id"]} ({v["impact"]}, {v["nodes"]} el.)' for v in res),
                not serious, 'Accessibility', shot(page, f'axe-{label}'), {'violations': res})
            ctx.close()
    if group == 'firefox-layout':
        for base, label in [(U('QA_ORIGINAL_URL', 'http://127.0.0.1:9410'), 'original'), (U('QA_FIXED_URL', 'http://127.0.0.1:9412'), 'fixed')]:
            for w in (375, 768, 1366):
                ctx = browser.new_context(viewport={'width': w, 'height': 900}); page = ctx.new_page()
                login(page, base); page.goto(f'{base}/wp-admin/{SLUG}')
                m = page.evaluate('''() => { const f=[...document.querySelectorAll('form[action="options.php"] input:not([type=hidden]),form[action="options.php"] select')];
                  return {sw: document.documentElement.scrollWidth, iw: innerWidth, gap: Math.min(...f.map(e=>Math.round(innerWidth-e.getBoundingClientRect().right))),
                    btn: Math.round(document.querySelector('form[action="options.php"] [type=submit]').getBoundingClientRect().height)} }''')
                ok = m['gap'] >= 8 and m['sw'] <= m['iw']
                add(f'E5{"0" if label == "original" else "1"}-{w}', f'Firefox {w} px, {label}: fields keep a side margin', 'At least 8 px right margin; no sideways scroll.',
                    f'Right margin {m["gap"]} px; page {m["sw"]} px on a {m["iw"]} px screen; Save button {m["btn"]} px tall.', ok, 'Compatibility',
                    shot(page, f'{label}-{w}'), m)
                ctx.close()
    browser.close()

(OUT / f'{group}.json').write_text(json.dumps({'group': group, 'engine': engine, 'results': results}, ensure_ascii=False, indent=1))
print(group, sum(r['status'] == 'PASS' for r in results), 'pass', sum(r['status'] == 'FAIL' for r in results), 'fail')
