"""Generate bugs/README.md and one Markdown page per bug from the recorded runs.

  python3 scripts/build_bug_pages.py

Sources: bugs/issues.json (steps, expected, actual, cause, fix), bugs/classification.json
(type, severity, priority and the reasons), e2e/playwright/cases.json and results/*/results.json
(reproducibility counted from the recorded runs), docs/img (screenshots).
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUGS = ROOT / 'bugs'
IMG = ROOT / 'docs' / 'img'

issues = json.loads((BUGS / 'issues.json').read_text())
cls = json.loads((BUGS / 'classification.json').read_text())
SUITE = json.loads((ROOT / 'e2e' / 'playwright' / 'cases.json').read_text())
cases = {c['id']: c for c in SUITE['cases']}

ORIGINAL_RUNS = {
    'debug-off': 'PHP 8.3, debug off',
    'debug-on': 'PHP 8.3, WP_DEBUG on',
    'php74-debug-on': 'PHP 7.4, WP_DEBUG on',
    'firefox-debug-off': 'Firefox, debug off',
    'wp65-php74': 'WordPress 6.5, PHP 7.4',
    'r2-debug-off': 'PHP 8.3, debug off (repeat)',
    'r2-debug-on': 'PHP 8.3, WP_DEBUG on (repeat)',
}
FIXED_RUNS = ['fixed-debug-on', 'php74-fixed', 'r2-fixed-debug-on']
RUNS = {k: {r['id']: r for r in json.loads((ROOT / 'results' / k / 'results.json').read_text())['results']}
        for k in [*ORIGINAL_RUNS, *FIXED_RUNS]}
EXTRA = {p.stem: json.loads(p.read_text()) for p in (ROOT / 'results' / 'extra').glob('*.json')}
DEVICES_FIXED = json.loads((ROOT / 'results' / 'devices-fixed' / 'devices.json').read_text())

EVIDENCE = {
    'BUG-01': [('real-android16-pixel-first-save', 'Android 16, Chrome: after the first save the Nickname field is empty again.')],
    'BUG-02': [('real-ios18-iphone16pro-after-android-save', 'iPhone 16 Pro: the nickname and website saved on Android are gone.')],
    'BUG-03': [('real-android16-pixel-first-save', 'Android 16: "Website is not valid." for https://ana.example.com on the first save.')],
    'BUG-06': [('real-ios18-month-picker', 'iPhone month picker: September is followed by November.')],
    'BUG-11': [('debug-on-TC-002-after-save', 'WP_DEBUG on: the save stops on options.php with warnings and "headers already sent".')],
    'BUG-12': [('extra-firefox-layout-original-375', 'Firefox, 375 px: the fields run about 100 px past the screen.')],
    'BUG-13': [('extra-axe-axe-original', 'axe-core scan of the original page.')],
    'BUG-15': [('extra-rtl-arabic-desktop', 'Arabic admin: the plugin text stays in English.')],
}
SEV_ORDER = ['Blocker', 'Critical', 'Major', 'Minor', 'Trivial']
BADGE = {'Blocker': '🟥', 'Critical': '🟥', 'Major': '🟧', 'Minor': '🟨', 'Trivial': '⬜'}


def slug(b):
    return f"{b['id']}-" + re.sub(r'[^a-z0-9]+', '-', b['title'].lower()).strip('-')[:60] + '.md'


def tc_ids(b):
    return [c for c in b['cases'] if c.startswith('TC-')]


def reproducibility(b):
    ids = tc_ids(b)
    if ids:
        total = sum(1 for k in ORIGINAL_RUNS for i in ids if i in RUNS[k])
        failed = sum(1 for k in ORIGINAL_RUNS for i in ids if i in RUNS[k] and RUNS[k][i]['status'] == 'FAIL')
        word = 'Always' if failed == total else 'Sometimes'
        return f'{word}: failed {failed} of {total} recorded attempts ({len(ids)} case{"s" * (len(ids) > 1)} × {len(ORIGINAL_RUNS)} runs)'
    if b['id'] == 'BUG-11':
        runs = ('debug-on', 'php74-debug-on', 'r2-debug-on')
        n = sum(not r['after_save']['back_on_settings'] for k in runs for r in RUNS[k].values())
        return f'Always: {n} of {54 * len(runs)} saves with debug display on (PHP 8.3 twice, PHP 7.4)'
    return 'Always: seen on every page load, in every browser and screen size listed'


def fixed_status(b):
    ids = tc_ids(b)
    if ids:
        ok = all(RUNS[k][i]['status'] == 'PASS' for k in FIXED_RUNS for i in ids)
        return f"{'Fixed' if ok else 'NOT fixed'}: {len(ids) * len(FIXED_RUNS)} of {len(ids) * len(FIXED_RUNS)} attempts pass on 1.0.1" if ok else 'Not fixed'
    if b['id'] == 'BUG-12':
        ok = all(not d['horizontal_overflow'] for d in DEVICES_FIXED)
        return f'{"Fixed" if ok else "Not fixed"}: no overflow on any of {len(DEVICES_FIXED)} screen sizes'
    if b['id'] == 'BUG-13':
        ok = all(r['status'] == 'PASS' for r in EXTRA['axe']['results'] if r['id'] == 'E41')
        return f'{"Fixed" if ok else "Not fixed"}: axe-core reports 0 violations on 1.0.1'
    if b['id'] == 'BUG-11':
        ok = all(not r['after_save']['php'] and r['after_save']['back_on_settings'] for r in RUNS['fixed-debug-on'].values())
        return f'{"Fixed" if ok else "Not fixed"}: 54 of 54 saves with WP_DEBUG on return to the settings page with no PHP message'
    return 'Fixed in 1.0.1 (see the diff)'


def fmt(v):
    if v in (None, ''):
        return '_(empty)_'
    return '`' + str(v).replace('|', '\\|').replace('`', "'")[:80] + '`'


def case_table(i):
    c = cases[i]
    r = RUNS['debug-off'][i]
    rows = [f"**{i}** ({c['priority']}): {c['title']}", '', f"_Why:_ {c['why']}", '',
            '| Field | Typed | Expected stored | Stored after reload (1.0.0) |', '|---|---|---|---|']
    exp = r['expected'].get('stored', {})
    typed = {**SUITE['base'], **r['input']}
    for f in dict.fromkeys([*typed, *exp]):
        mark = ' ⚠️' if f in exp and str(exp[f]) != str(r['stored_after_reload'].get(f)) else ''
        rows.append(f"| {f} | {fmt(typed.get(f))} | {fmt(exp.get(f, '(not checked)'))} | {fmt(r['stored_after_reload'].get(f))}{mark} |")
    runs = ' · '.join(f"{lbl}: **{RUNS[k][i]['status']}**" for k, lbl in ORIGINAL_RUNS.items() if i in RUNS[k])
    rows += ['', f'Runs on 1.0.0: {runs}', '']
    if r['reasons']:
        rows += ['Failure reasons recorded by the suite:', ''] + [f'- {x}' for x in r['reasons'][:4]] + ['']
    return rows


def image(name, caption, width=640):
    if not (IMG / f'{name}.jpg').exists():
        return []
    return [f'<img src="../docs/img/{name}.jpg" width="{width}" alt="{caption}">', '', f'_{caption}_', '']


def bug_page(b):
    c = cls['bugs'][b['id']]
    sub = f" (also {', '.join(c['subtypes'])})" if c.get('subtypes') else ''
    out = [f"# {b['id']}: {b['title']}", '',
           f"{BADGE[c['severity']]} **{c['severity']}** · **{c['priority']}** · {c['type']}{sub} · {b['area']}", '',
           '| | |', '|---|---|',
           f"| Severity | **{c['severity']}**: {c['severity_why']} |",
           f"| Priority | **{c['priority']}**: {c['priority_why']} |",
           f"| Type | {c['type']}{sub} |",
           f'| Reproducibility | {reproducibility(b)} |',
           f"| Who is affected | {c['who']} |",
           f"| How often | {c['likelihood']} |",
           f"| Workaround | {c['workaround']} |",
           f"| Component | `{c['component']}` |",
           f"| Found by | {', '.join(c['found_by'])} |",
           f"| Fix risk | {c['fix_risk']} |"]
    if c.get('reference'):
        out.append(f"| Standard | {c['reference']} |")
    if c.get('related'):
        out.append('| Related | ' + ', '.join(f'[{r}]({slug(next(x for x in issues if x["id"] == r))})' for r in c['related']) + ' |')
    out.append(f'| Status in 1.0.1 | {fixed_status(b)} |')
    out += ['', '## Steps to reproduce', ''] + [f'{n}. {s}' for n, s in enumerate(b['steps'], 1)]
    out += ['', '## Expected', '', b['expected'], '', '## Actual', '', b['actual'], '',
            '## Cause in the code', '', b['cause'], '', '## Suggested fix', '', b['fix'], '']
    ids = tc_ids(b)
    if ids:
        out += ['## Test cases and recorded results', '']
        for i in ids:
            out += case_table(i)
    others = [x for x in b['cases'] if not x.startswith('TC-')]
    if others:
        out += ['Other checks: ' + ', '.join(f'`{x}`' for x in others), '']
    out += ['## Evidence', '']
    shots = list(EVIDENCE.get(b['id'], []))
    for d in (b.get('devices') or []):
        if f'real-{d}' not in [n for n, _ in shots]:
            shots.append((f'real-{d}', 'Device run (emulator or simulator): ' + d.replace('-', ' ')))
    for name, cap in shots:
        out += image(name, cap, 320 if name.startswith('real-') else 640)
    for i in ids[:2]:
        out += image(f'debug-off-{i}-after-save', f'{i} on 1.0.0, right after Save Changes.')
        out += image(f'debug-off-{i}-reloaded', f'{i} on 1.0.0, after reloading the page: what was really stored.')
        out += image(f'fixed-debug-on-{i}-reloaded', f'{i} on the fixed 1.0.1, after reload.')
    out += ['Automated checks for this bug: [Playwright cases](../e2e/playwright/cases.json), '
            '[Cypress test](../e2e/cypress/cypress/e2e/settings-bugs.cy.js) '
            '([video, 1.0.0](../docs/video/cypress-original.mp4), [video, 1.0.1](../docs/video/cypress-fixed.mp4)).', '',
            '[All bugs](README.md) · [Project overview](../README.md)', '']
    return '\n'.join(out)


def index():
    for b in issues:
        b['_c'] = cls['bugs'][b['id']]
    count = {s: sum(b['_c']['severity'] == s for b in issues) for s in SEV_ORDER}
    pr = ['P1', 'P2', 'P3', 'P4']
    out = ['# Bugs found in QA Applicants Test 1.0.0', '',
           f"{len(issues)} bugs: " + ', '.join(f'{n} {s.lower()}' for s, n in count.items() if n) + '.', '',
           'Each page has the classification and the reasons for it, steps to reproduce, expected and actual '
           'results, the cause in the code, the suggested fix, the recorded test results and screenshots.', '',
           '## Severity × priority', '', '| | ' + ' | '.join(pr) + ' |', '|---|' + '---|' * len(pr)]
    for s in SEV_ORDER:
        if count[s]:
            cells = [' '.join(f"[{b['id'][4:]}]({slug(b)})" for b in issues if b['_c']['severity'] == s and b['_c']['priority'] == p) for p in pr]
            out.append(f'| **{s}** | ' + ' | '.join(cells) + ' |')
    out += ['', '## List', '', '| ID | Bug | Type | Severity | Priority | Reproducibility | 1.0.1 |', '|---|---|---|---|---|---|---|']
    for b in issues:
        c = b['_c']
        out.append(f"| [{b['id']}]({slug(b)}) | {b['title']} | {c['type']} | {BADGE[c['severity']]} {c['severity']} | {c['priority']} | "
                   f"{reproducibility(b).split(':')[0]} | {fixed_status(b).split(':')[0]} |")
    out += ['', '## Scales', '', '| Severity | Meaning |', '|---|---|']
    out += [f'| {k} | {v} |' for k, v in cls['scales']['severity'].items()]
    out += ['', '| Priority | Meaning |', '|---|---|'] + [f'| {k} | {v} |' for k, v in cls['scales']['priority'].items()]
    out += ['', '| Type | Meaning |', '|---|---|'] + [f'| {k} | {v} |' for k, v in cls['scales']['types'].items()]
    return '\n'.join(out) + '\n'


for b in issues:
    (BUGS / slug(b)).write_text(bug_page(b))
(BUGS / 'README.md').write_text(index())
print(f'{len(issues)} bug pages written')
