"""Compare a new test run with baselines/expected.json.

  python3 scripts/check_baseline.py playwright <results.json> <original-debug-off|original-debug-on|fixed>
  python3 scripts/check_baseline.py cypress <reporter-output.txt> <original|fixed>
  python3 scripts/check_baseline.py unit <unit-output.txt> original

For the original plugin a FAIL is expected: it is a confirmed bug that must still reproduce.
For the fixed plugin every check must pass. Any difference from the baseline exits with 1, so a
bug that stops reproducing, or a regression in the fix, is caught. A summary is written to
$GITHUB_STEP_SUMMARY when it is set.
"""
import json
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXPECTED = json.loads((ROOT / 'baselines' / 'expected.json').read_text())


def load_playwright(path):
    return {r['id']: r['status'] for r in json.loads(pathlib.Path(path).read_text())['results']}


def load_cypress(path):
    text = pathlib.Path(path).read_text()
    data = json.loads(text[text.index('{'):text.rindex('}') + 1])
    out = {t['title']: 'PASS' for t in data['passes']}
    out.update({t['title']: 'FAIL' for t in data['failures']})
    return out


def load_unit(path):
    pattern = r'^(PASS|FAIL)\s+(U\d+)\s+(.*?)(?:\s+->.*)?$'
    return {f'{m[2]} {m[3]}': m[1] for m in re.finditer(pattern, pathlib.Path(path).read_text(), re.M)}


LOADERS = {'playwright': load_playwright, 'cypress': load_cypress, 'unit': load_unit}


def main():
    if len(sys.argv) != 4 or sys.argv[1] not in LOADERS:
        sys.exit(__doc__)
    kind, path, profile = sys.argv[1:]
    expected = EXPECTED[kind][profile]
    actual = LOADERS[kind](path)
    rows, diffs = [], 0
    for key, want in expected.items():
        got = actual.get(key, 'MISSING')
        ok = got == want
        diffs += not ok
        rows.append((key, want, got, ok))
    extra = sorted(set(actual) - set(expected))
    diffs += len(extra)

    bugs = sum(w == 'FAIL' for _, w, _, _ in rows)
    title = f'{kind} / {profile}: {len(rows) - diffs} of {len(rows)} match the baseline'
    lines = [f'### {title}', '',
             f'{bugs} expected failures (confirmed bugs), {len(rows) - bugs} expected passes.', '']
    if diffs:
        lines += ['| Check | Expected | Actual |', '|---|---|---|']
        lines += [f'| {k} | {w} | **{g}** |' for k, w, g, ok in rows if not ok]
        lines += [f'| {k} | (not in baseline) | **{actual[k]}** |' for k in extra]
    else:
        lines.append('No differences.')
    report = '\n'.join(lines)
    print(report)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as fh:
            fh.write(report + '\n\n')
    sys.exit(1 if diffs else 0)


if __name__ == '__main__':
    main()
