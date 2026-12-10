"""Run every case in cases.json through the real settings form and record the evidence.

Usage: python3 run_cases.py <base_url> <out_dir> [--engine chromium|webkit|firefox]
Each case: open the form, type the values, click Save Changes, record the page after save
(URL, notices, PHP messages, screenshot), reload the form, read back what was stored, and
compare it with the expected result.
"""
import json, re, sys, time, pathlib
from playwright.sync_api import sync_playwright

base, out = sys.argv[1].rstrip('/'), pathlib.Path(sys.argv[2])
engine = sys.argv[sys.argv.index('--engine') + 1] if '--engine' in sys.argv else 'chromium'
suite = json.loads((pathlib.Path(__file__).parent / 'cases.json').read_text())
FIELDS = ['fullname', 'nickname', 'address', 'dob_d', 'dob_m', 'dob_y', 'email', 'web']
PAGE = base + '/wp-admin/options-general.php?page=qa-test-settings'
PHP_RE = re.compile(r'(Warning|Deprecated|Notice|Fatal error):\s*(.+?)\s+in\s+(\S+)\s+on line\s+(\d+)')
(out / 'shots').mkdir(parents=True, exist_ok=True)


def name(f):
    return f'qa_test_options[qa_test_{f}]'


def php_messages(text):
    return [{'type': m[0], 'message': m[1], 'file': m[2].split('/')[-1], 'line': int(m[3])} for m in PHP_RE.findall(text)]


def read_form(page):
    vals = {}
    for f in FIELDS:
        el = page.locator(f'[name="{name(f)}"]')
        if el.count() == 0:
            vals[f] = None
        elif f == 'dob_m':
            vals[f] = el.evaluate("e => { const o = e.querySelector('option[selected]'); return o ? o.value : '' }")
        else:
            vals[f] = el.input_value()
    return vals


def notices(page):
    items = page.locator('.notice, .settings-error, .updated, .error').all()
    res = []
    for n in items:
        t = n.inner_text().strip()
        if t:
            cls = n.get_attribute('class') or ''
            res.append({'text': t.replace('Dismiss this notice.', '').strip(), 'kind': 'error' if ({'notice-error', 'error'} & set(cls.split())) else 'success', 'class': cls})
    return res


def judge(case, after, stored, xss):
    exp, reasons = case['expect'], []
    errs = [n for n in after['notices'] if n['kind'] == 'error']
    if 'error' in exp:
        if exp['error'] and not errs:
            reasons.append('expected a validation error, none shown')
        if not exp['error'] and errs:
            reasons.append('unexpected error: ' + ' | '.join(e['text'] for e in errs))
    if 'error_count' in exp and len(errs) != exp['error_count']:
        reasons.append(f"expected {exp['error_count']} error message(s), got {len(errs)}")
    for k, v in exp.get('stored', {}).items():
        if stored.get(k) != v:
            reasons.append(f'{k}: expected stored "{v}", got "{stored.get(k)}"')
    for k, v in exp.get('stored_not', {}).items():
        if stored.get(k) == v:
            reasons.append(f'{k}: invalid value "{v}" was stored')
    if exp.get('no_xss') and xss:
        reasons.append('script executed')
    if after['php']:
        reasons.append(f"{len(after['php'])} PHP message(s) on the page after save")
    if not after['back_on_settings']:
        reasons.append('after save the user was not returned to the settings page')
    return ('PASS' if not reasons else 'FAIL'), reasons


results = []
with sync_playwright() as p:
    browser = getattr(p, engine).launch()
    ctx = browser.new_context(viewport={'width': 1366, 'height': 900})
    page = ctx.new_page()
    console = []
    page.on('console', lambda m: console.append(m.text) if m.type == 'error' else None)
    page.goto(PAGE)
    if 'wp-login.php' in page.url:
        page.fill('#user_login', 'admin'); page.fill('#user_pass', 'password'); page.click('#wp-submit')
        page.wait_for_load_state(); page.goto(PAGE)
    first_load_php = php_messages(page.locator('body').inner_text())
    page.screenshot(path=str(out / 'shots' / 'TC-000-first-load.png'), full_page=True)
    for case in suite['cases']:
        vals = {**suite['base'], **case['set']}
        if vals['address'] == 'LONG5000':
            vals['address'] = ('Rua das Flores 123, ' * 260)[:5000]
        t0 = time.time()
        page.goto(PAGE)
        before = read_form(page)
        tampered = False
        page.evaluate('() => document.querySelectorAll(\'form[action="options.php"] [maxlength]\').forEach(e => e.removeAttribute("maxlength"))')
        for f in FIELDS:
            loc = page.locator(f'[name="{name(f)}"]')
            if f == 'dob_m':
                if loc.locator(f'option[value="{vals[f]}"]').count() == 0:
                    tampered = True
                    loc.evaluate('(e, v) => { const o = document.createElement("option"); o.value = v; o.text = v; e.appendChild(o) }', vals[f])
                loc.select_option(vals[f])
            else:
                loc.fill(vals[f])
        # Skip the browser's own required/type checks so the server-side validation is what gets tested.
        browser_blocks = page.evaluate('() => !document.querySelector(\'form[action="options.php"]\').checkValidity()')
        page.evaluate('() => { document.querySelector(\'form[action="options.php"]\').noValidate = true }')
        page.locator('form[action="options.php"] [type=submit]').click()
        page.wait_for_load_state()
        body = page.locator('body').inner_text()
        after = {'url': page.url.replace(base, ''), 'back_on_settings': 'page=qa-test-settings' in page.url,
                 'notices': notices(page), 'php': php_messages(body), 'title': page.title()}
        page.screenshot(path=str(out / 'shots' / f"{case['id']}-after-save.png"), full_page=True)
        page.goto(PAGE)
        stored = read_form(page)
        xss = page.evaluate('() => !!window.__xss')
        reload_php = php_messages(page.locator('body').inner_text())
        page.screenshot(path=str(out / 'shots' / f"{case['id']}-reloaded.png"), full_page=True)
        status, reasons = judge(case, after, stored, xss)
        results.append({**{k: case[k] for k in ('id', 'area', 'priority', 'title', 'why')}, 'input': case['set'],
                        'expected': case['expect'], 'tampered_request': tampered, 'browser_would_block': browser_blocks, 'before': before,
                        'after_save': after, 'stored_after_reload': stored, 'php_on_reload': reload_php,
                        'script_ran': xss, 'status': status, 'reasons': reasons, 'ms': int((time.time() - t0) * 1000)})
        print(f"{case['id']} {status:4} {case['title'][:60]}  {'; '.join(reasons)[:120]}", flush=True)
    browser.close()

summary = {'base_url': base, 'engine': engine, 'first_load_php': first_load_php, 'console_errors': console,
           'total': len(results), 'pass': sum(r['status'] == 'PASS' for r in results),
           'fail': sum(r['status'] == 'FAIL' for r in results), 'results': results}
(out / 'results.json').write_text(json.dumps(summary, indent=1, ensure_ascii=False))
print(f"\n{summary['pass']} passed, {summary['fail']} failed of {summary['total']}")
