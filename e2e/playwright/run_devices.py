"""Open the settings page on many device profiles and measure layout problems.

Usage: python3 run_devices.py <base_url> <out_dir>
For each device: full-page screenshot plus measurements: horizontal overflow, fields cut at the
right edge, tap targets under 44 px high, text under 12 px, inputs without an accessible name.
"""
import json, sys, pathlib
from playwright.sync_api import sync_playwright

base, out = sys.argv[1].rstrip('/'), pathlib.Path(sys.argv[2])
(out / 'shots').mkdir(parents=True, exist_ok=True)
PAGE = base + '/wp-admin/options-general.php?page=qa-test-settings'
# (label, playwright device or None, engine, custom viewport)
DEVICES = [
    ('Small phone 320', None, 'chromium', {'width': 320, 'height': 640, 'mobile': True}),
    ('iPhone SE', 'iPhone SE', 'webkit', None),
    ('iPhone 15 Pro', 'iPhone 15 Pro', 'webkit', None),
    ('iPhone 15 Pro Max', 'iPhone 15 Pro Max', 'webkit', None),
    ('Pixel 7', 'Pixel 7', 'chromium', None),
    ('Galaxy S9+', 'Galaxy S9+', 'chromium', None),
    ('iPhone 15 Pro landscape', 'iPhone 15 Pro landscape', 'webkit', None),
    ('iPad Mini', 'iPad Mini', 'webkit', None),
    ('iPad Pro 11 landscape', 'iPad Pro 11 landscape', 'webkit', None),
    ('Galaxy Tab S4', 'Galaxy Tab S4', 'chromium', None),
    ('Laptop 1280', None, 'chromium', {'width': 1280, 'height': 800}),
    ('Desktop 1920', None, 'chromium', {'width': 1920, 'height': 1080}),
    ('Desktop 1366', None, 'chromium', {'width': 1366, 'height': 768}),
]
MEASURE = """() => {
  const vw = document.documentElement.clientWidth;
  const form = document.querySelector('form[action="options.php"]');
  const fields = [...form.querySelectorAll('input:not([type=hidden]), select')];
  const name = el => el.labels?.length ? el.labels[0].innerText.trim() : (el.getAttribute('aria-label') || el.getAttribute('aria-labelledby') || '');
  const cut = fields.filter(el => { const r = el.getBoundingClientRect(); return r.right > vw - 1 || r.left < 0; })
                    .map(el => ({name: el.name.replace(/qa_test_options\\[qa_test_|\\]/g, ''), right: Math.round(el.getBoundingClientRect().right), vw}));
  const small = fields.filter(el => el.getBoundingClientRect().height < 44).map(el => ({name: el.name.replace(/qa_test_options\\[qa_test_|\\]/g, '') || el.value, h: Math.round(el.getBoundingClientRect().height)}));
  const tiny = [...form.querySelectorAll('*')].filter(e => e.childNodes.length && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && parseFloat(getComputedStyle(e).fontSize) < 12)
                    .map(e => ({text: e.innerText.trim().slice(0, 50), px: parseFloat(getComputedStyle(e).fontSize)}));
  const btn = form.querySelector('[type=submit]'); const br = btn.getBoundingClientRect();
  const wrap = document.querySelector('.wrap'); const wr = wrap.getBoundingClientRect(); const fr = form.getBoundingClientRect();
  return {viewport: vw, scrollWidth: document.documentElement.scrollWidth, horizontal_overflow: document.documentElement.scrollWidth > vw,
          fields_cut_at_edge: cut, tap_targets_under_44px: small, text_under_12px: tiny,
          unnamed_fields: fields.filter(el => !name(el)).length, total_fields: fields.length,
          save_button: {w: Math.round(br.width), h: Math.round(br.height), wp_class: btn.classList.contains('button-primary')},
          form_inside_wrap: wrap.contains(form), wrap_left: Math.round(wr.left), form_left: Math.round(fr.left), form_right_gap: Math.round(vw - fr.right)};
}"""
res = []
with sync_playwright() as p:
    for label, dev, engine, vp in DEVICES:
        b = getattr(p, engine).launch()
        opts = dict(p.devices[dev]) if dev else {'viewport': {k: v for k, v in vp.items() if k != 'mobile'}}
        if engine == 'firefox':
            opts.pop('is_mobile', None)
        ctx = b.new_context(**opts)
        pg = ctx.new_page(); pg.goto(PAGE)
        for _ in range(3):
            if pg.locator('form[action="options.php"]').count():
                break
            if 'wp-login.php' in pg.url:
                pg.fill('#user_login', 'admin'); pg.fill('#user_pass', 'password'); pg.click('#wp-submit')
                pg.wait_for_url(lambda u: 'wp-login.php' not in u, timeout=30000)
            pg.goto(PAGE)
        m = pg.evaluate(MEASURE)
        slug = label.lower().replace(' ', '-')
        pg.locator('form[action="options.php"]').screenshot(path=str(out / 'shots' / f'{slug}-form.png'))
        pg.screenshot(path=str(out / 'shots' / f'{slug}-full.png'), full_page=True)
        res.append({'device': label, 'engine': engine, 'playwright_profile': dev, **m})
        print(f"{label:26} {engine:8} vw={m['viewport']:4} overflow={m['horizontal_overflow']!s:5} cut={len(m['fields_cut_at_edge'])} small_targets={len(m['tap_targets_under_44px'])} tiny_text={len(m['text_under_12px'])} gap_right={m['form_right_gap']}", flush=True)
        b.close()
(out / 'devices.json').write_text(json.dumps(res, indent=1))
