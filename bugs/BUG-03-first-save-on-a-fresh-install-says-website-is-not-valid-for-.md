# BUG-03: First save on a fresh install says "Website is not valid." for a valid URL

🟧 **Major** · **P1** · Validation (also Error handling, Functional) · Validation

| | |
|---|---|
| Severity | **Major**: A correct URL gets the error "Website is not valid." on the first save, so the first thing a new user sees is a false error. |
| Priority | **P1**: Hits every new install on the first save; it is the first impression of the plugin. |
| Type | Validation (also Error handling, Functional) |
| Reproducibility | Always: failed 7 of 7 recorded attempts (1 case × 7 runs) |
| Who is affected | Every new site, first save only. |
| How often | Once per site, 100% of fresh installs. |
| Workaround | Save a second time (the error goes away, the URL is still not stored because of BUG-02). |
| Component | `Sanitize callback run twice by add_option() on the first save; second pass reads a missing key` |
| Found by | Automated browser suite, Unit test U04, Android 16 emulator |
| Fix risk | Low. |
| Related | [BUG-02](BUG-02-website-can-never-be-saved-or-changed.md), [BUG-11](BUG-11-with-wp-debug-on-every-save-breaks.md) |
| Status in 1.0.1 | Fixed: 3 of 3 attempts pass on 1.0.1 |

## Steps to reproduce

1. Fresh install, activate plugin
2. Fill every field validly, Website https://example.com
3. Save

## Expected

"Settings saved."

## Actual

Error "Website is not valid." for a correct URL.

## Cause in the code

On the first save WordPress runs the sanitize callback twice (update_option, then add_option). The second pass receives the first pass's output, which has no qa_test_web key, so filter_var(null) fails.

## Suggested fix

Return every key with a default and read input with isset() checks.

## Test cases and recorded results

**TC-001** (P1): First valid save on a fresh install

_Why:_ Happy path: every field valid, first save ever.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `John Smith` | `John Smith` |
| nickname | `johnny` | `johnny` | _(empty)_ ⚠️ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `https://example.com` | _(empty)_ ⚠️ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- unexpected error: Website is not valid.
- nickname: expected stored "johnny", got ""
- web: expected stored "https://example.com", got ""

## Evidence

<img src="../docs/img/real-android16-pixel-first-save.jpg" width="320" alt="Android 16: "Website is not valid." for https://ana.example.com on the first save.">

_Android 16: "Website is not valid." for https://ana.example.com on the first save._

<img src="../docs/img/debug-off-TC-001-after-save.jpg" width="640" alt="TC-001 on 1.0.0, right after Save Changes.">

_TC-001 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-001-reloaded.jpg" width="640" alt="TC-001 on 1.0.0, after reloading the page: what was really stored.">

_TC-001 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-001-reloaded.jpg" width="640" alt="TC-001 on the fixed 1.0.1, after reload.">

_TC-001 on the fixed 1.0.1, after reload._

Automated checks for this bug: [Playwright cases](../e2e/playwright/cases.json), [Cypress test](../e2e/cypress/cypress/e2e/settings-bugs.cy.js) ([video, 1.0.0](../docs/video/cypress-original.mp4), [video, 1.0.1](../docs/video/cypress-fixed.mp4)).

[All bugs](README.md) · [Project overview](../README.md)
