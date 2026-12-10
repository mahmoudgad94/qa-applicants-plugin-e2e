# QA Applicants Test plugin: E2E test suite and bug evidence

[![QA](https://github.com/mahmoudgad94/qa-applicants-plugin-e2e/actions/workflows/qa.yml/badge.svg)](https://github.com/mahmoudgad94/qa-applicants-plugin-e2e/actions/workflows/qa.yml)

Test work on **QA Applicants Test 1.0.0**, the WordPress plugin from the WPMU DEV *QA – WordPress Plugin Tester* task. The plugin adds a settings page (Settings › QA Test) with eight fields. I tested it as an end user and as a developer, wrote end-to-end tests that prove every bug, and wrote a fixed version (1.0.1) that passes all of them.

**[Bug list](bugs/README.md)** · **[Test report (PDF)](report/QA-Test-Results.pdf)** · **[Evidence site](docs/index.html)** · **[Fix diff](fix/1.0.0-to-1.0.1.diff)**

## At a glance

| | |
|---|---|
| Bugs | **15**: 3 critical, 7 major, 4 minor, 1 trivial, each with type, severity, priority and the reason for each |
| E2E cases (Playwright) | **54**, run **10 times** across PHP 7.4 / 8.3, WP_DEBUG on / off, WordPress 6.5 / 7.2, Chromium / Firefox. Repeats match 100% |
| Result on 1.0.0 | 12 pass, 42 fail with debug off; **0 of 54** with WP_DEBUG on, because every save breaks |
| E2E per bug (Cypress) | 11 tests with video (BUG-03 and BUG-14 are covered by Playwright cases, BUG-11 by the WP_DEBUG runs, BUG-15 by the RTL check and code review): **0 / 11** pass on 1.0.0, **11 / 11** on 1.0.1 |
| Unit (white-box) | 27 checks of `plugin_options_validate()` on PHP 7.4, 8.0, 8.1, 8.2, 8.4, 8.5: 4 pass, 23 fail on every version |
| Devices | 13 screen sizes (320–1920 px, Chromium and WebKit), Firefox at 375/768/1366 px, Android 16 emulator, iPhone 16 Pro simulator |
| Environments | Editor / Author / Subscriber roles, Multisite, next to Smush, Forminator and Hummingbird, Arabic right-to-left admin, keyboard only, axe-core WCAG 2.2 AA |
| Fixed version 1.0.1 | 54 / 54 E2E, 11 / 11 Cypress, 0 PHP messages, 0 axe violations |

## The bugs

| ID | Bug | Type | Severity | Priority |
|---|---|---|---|---|
| [BUG-01](bugs/BUG-01-nickname-is-never-saved.md) | Nickname is never saved | Data integrity | 🟥 Critical | P1 |
| [BUG-02](bugs/BUG-02-website-can-never-be-saved-or-changed.md) | Website can never be saved or changed | Data integrity | 🟥 Critical | P1 |
| [BUG-11](bugs/BUG-11-with-wp-debug-on-every-save-breaks.md) | With WP_DEBUG on, every save breaks | Error handling | 🟥 Critical | P1 |
| [BUG-03](bugs/BUG-03-first-save-on-a-fresh-install-says-website-is-not-valid-for-.md) | First save on a fresh install says "Website is not valid." for a valid URL | Validation | 🟧 Major | P1 |
| [BUG-04](bugs/BUG-04-invalid-values-are-stored-even-when-an-error-is-shown.md) | Invalid values are stored even when an error is shown | Data integrity | 🟧 Major | P1 |
| [BUG-06](bugs/BUG-06-october-is-missing-from-the-month-list.md) | October is missing from the month list | Functional | 🟧 Major | P1 |
| [BUG-05](bugs/BUG-05-required-markers-do-not-match-the-validation.md) | Required markers do not match the validation | Validation | 🟧 Major | P2 |
| [BUG-07](bugs/BUG-07-year-range-and-its-message-disagree-non-numeric-years-pass.md) | Year range and its message disagree; non-numeric years pass | Validation | 🟧 Major | P2 |
| [BUG-08](bugs/BUG-08-day-and-full-date-are-not-validated.md) | Day and full date are not validated | Validation | 🟧 Major | P2 |
| [BUG-09](bugs/BUG-09-full-name-rules-are-wrong-in-both-directions.md) | Full Name rules are wrong in both directions | Validation | 🟧 Major | P2 |
| [BUG-10](bugs/BUG-10-javascript-and-ftp-urls-are-accepted-as-a-website.md) | javascript: and ftp: URLs are accepted as a website | Security (CWE-20) | 🟨 Minor | P2 |
| [BUG-12](bugs/BUG-12-on-phones-and-portrait-tablets-the-fields-run-into-the-scree.md) | On phones and portrait tablets the fields run into the screen edge | Visual / UI | 🟨 Minor | P3 |
| [BUG-13](bugs/BUG-13-no-field-has-a-label-save-button-is-23-px-tall.md) | No field has a label; Save button is 23 px tall | Accessibility (WCAG) | 🟨 Minor | P3 |
| [BUG-14](bugs/BUG-14-spaces-and-invisible-characters-are-not-handled.md) | Spaces and invisible characters are not handled | Validation | 🟨 Minor | P3 |
| [BUG-15](bugs/BUG-15-markup-i18n-and-housekeeping.md) | Markup, i18n and housekeeping | Code quality | ⬜ Trivial | P4 |

Each bug page has: severity and priority with the reason for each, reproducibility counted from the recorded runs, who is affected and how often, the workaround, the component and line, steps to reproduce, expected and actual results, the cause in the code, the suggested fix and its risk, the typed vs stored values for every case, and screenshots.

## How the tests prove the bugs

The tests are written as the **correct** behaviour. On 1.0.0 a failing test is a confirmed bug; on 1.0.1 every test must pass.

[`baselines/expected.json`](baselines/expected.json) holds the expected result of every check, and [`scripts/check_baseline.py`](scripts/check_baseline.py) compares each new run with it. CI fails if a bug stops reproducing on 1.0.0 (the evidence is stale) or if anything fails on 1.0.1 (the fix regressed), and writes the comparison to the job summary.

| Layer | Tool | What it checks |
|---|---|---|
| E2E form cases | Playwright (Python) | Types each case into the real form, clicks Save Changes, records the notices and PHP messages, reloads, and reads back what was stored. Two screenshots per case |
| E2E per bug | Cypress | One test for 11 of the 15 bugs, recorded on video |
| White-box | PHP | `plugin_options_validate()` called directly with minimal WordPress stubs |
| Devices | Playwright | Overflow, margins, tap-target size and screenshots at 13 sizes |
| Environments | Playwright | Roles and forged requests, Multisite, plugin conflicts, RTL, keyboard, axe-core |
| Exploratory | Manual | 31 cases by hand, every save followed by a reload |

## Recorded results

| Run | Plugin | Pass / 54 |
|---|---|---|
| PHP 8.3, debug off | 1.0.0 | 12 |
| PHP 8.3, debug off (repeat) | 1.0.0 | 12 |
| Firefox, PHP 8.3, debug off | 1.0.0 | 12 |
| WordPress 6.5, PHP 7.4, debug off | 1.0.0 | 12 |
| PHP 8.3, WP_DEBUG on | 1.0.0 | 0 |
| PHP 8.3, WP_DEBUG on (repeat) | 1.0.0 | 0 |
| PHP 7.4, WP_DEBUG on | 1.0.0 | 0 |
| PHP 8.3, WP_DEBUG on | 1.0.1 | 54 |
| PHP 8.3, WP_DEBUG on (repeat) | 1.0.1 | 54 |
| PHP 7.4, WP_DEBUG on | 1.0.1 | 54 |

| Environment check | Result |
|---|---|
| Roles (Editor, Author, Subscriber, forged Editor request) and WPMU DEV plugins | 9 / 9 pass |
| Multisite (network activation, settings per site) | 5 / 5 pass |
| Arabic RTL admin | 3 / 4: plugin text cannot be translated (BUG-15) |
| Keyboard only | 4 / 4 pass |
| axe-core WCAG 2.2 AA | 1.0.0: 8 elements fail (BUG-13); 1.0.1: 0 violations |
| Firefox layout | 1.0.0 overflows by 101 px at 375 px (BUG-12); 1.0.1 passes |

Raw results for every run are in [`results/`](results/): one `results.json` per run, unit output per PHP version, Cypress reporter output, and the environment checks.

## Run it

Requirements: Node 22, Python 3.12, PHP (any of 7.4–8.5) for the unit tests. WordPress runs in [WordPress Playground](https://wordpress.github.io/wordpress-playground/), so there is no database or server to set up.

```bash
# 1. Start WordPress with the plugin (original = 1.0.0, fixed = 1.0.1). Login: admin / password
env/start.sh original --port 9400            # add --debug for WP_DEBUG, --php 7.4, --wp 6.5

# 2. Playwright: 54 cases, then compare with the baseline
pip install -r e2e/playwright/requirements.txt && python -m playwright install chromium
python e2e/playwright/run_cases.py http://127.0.0.1:9400 results/local/playwright
python scripts/check_baseline.py playwright results/local/playwright/results.json original-debug-off

# 3. Cypress: 11 bug tests, with video
cd e2e/cypress && npm ci && QA_BASE_URL=http://127.0.0.1:9400 npx cypress run --reporter json > ../../results/local/cypress.txt; cd ../..
python scripts/check_baseline.py cypress results/local/cypress.txt original

# 4. Unit tests
php -n unit/validate_test.php plugin/qa-applicants-task/qa-applicants-task.php > results/local/unit.txt
python scripts/check_baseline.py unit results/local/unit.txt original
```

Other runners: `e2e/playwright/run_devices.py` (screen sizes) and `e2e/playwright/run_extra.py <roles|multisite|rtl|keyboard|axe|firefox-layout>`; the site setups used for those are in [`env/recorded/`](env/recorded/).

## Repository layout

```
plugin/                  QA Applicants Test 1.0.0, as provided with the task
fix/                     proposed 1.0.1 and the diff from 1.0.0
bugs/                    one page per bug, index, issues.json and classification.json
e2e/playwright/          54-case form suite, device and environment runners
e2e/cypress/             one Cypress test per bug
unit/                    white-box tests of the validation function
baselines/expected.json  expected result of every check
scripts/                 baseline check and the bug-page generator
env/                     Playground start script and the recorded site setups
results/                 raw results of every recorded run
docs/                    evidence site: every case, screenshot and video
report/                  test report (PDF)
```

## About the fix

1.0.1 is a proposal that shows the causes are understood. Where the task was silent (which fields are required, the 1900–2017 year range, which characters a name may have), it follows the rules written at the top of its file. These are questions for the product owner, listed in the report.

## Limits

- Mobile results come from an Android emulator and an iOS simulator, not physical phones.
- Screen-reader support was checked with axe-core and the accessibility tree, not by listening with VoiceOver or NVDA.

---

Mahmoud Ebaa · [mahmoudebaa.com](https://mahmoudebaa.com) · [LinkedIn](https://linkedin.com/in/mahmoud-ebaa)
