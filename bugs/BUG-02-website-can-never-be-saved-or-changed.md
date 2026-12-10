# BUG-02: Website can never be saved or changed

🟥 **Critical** · **P1** · Data integrity (also Functional) · Data loss

| | |
|---|---|
| Severity | **Critical**: On a fresh install the website is never stored; on a site with an old value it can never be changed or cleared. No error is shown. |
| Priority | **P1**: Every save; also stops users correcting a wrong URL. |
| Type | Data integrity (also Functional) |
| Reproducibility | Always: failed 21 of 21 recorded attempts (3 cases × 7 runs) |
| Who is affected | Every admin. |
| How often | Every save. |
| Workaround | None in the UI; only by editing the database. |
| Component | `plugin_options_validate(), line 203 (copy only when stored value is '')` |
| Found by | Manual, Automated browser suite, Unit tests U02-U03, Android 16 emulator and iPhone 16 Pro simulator (iOS 18) |
| Fix risk | Low. |
| Related | [BUG-03](BUG-03-first-save-on-a-fresh-install-says-website-is-not-valid-for-.md), [BUG-10](BUG-10-javascript-and-ftp-urls-are-accepted-as-a-website.md), [BUG-11](BUG-11-with-wp-debug-on-every-save-breaks.md) |
| Status in 1.0.1 | Fixed: 9 of 9 attempts pass on 1.0.1 |

## Steps to reproduce

1. Type https://wpmudev.com in Website
2. Save, reload

## Expected

The URL is stored and can later be changed or cleared.

## Actual

The field is empty after reload. On sites where a value already exists it can never be changed.

## Cause in the code

Line 203 copies the website only when the stored value is exactly ''. On a fresh install the key does not exist (null), so the condition is never true; once a value exists, it is never replaced.

## Suggested fix

Always validate the submitted website and store it (or '' when cleared).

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

**TC-005** (P1): Website is saved

_Why:_ Valid URL must persist.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://wpmudev.com` | `https://wpmudev.com` | _(empty)_ ⚠️ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- web: expected stored "https://wpmudev.com", got ""

**TC-054** (P1): Valid save after all tests restores every value

_Why:_ Recovery after bad input.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `John Smith` | `John Smith` |
| nickname | `johnny` | `johnny` | _(empty)_ ⚠️ |
| address | `Rua A 1, Braga` | `Rua A 1, Braga` | `Rua A 1, Braga` |
| dob_d | `15` | `15` | `15` |
| dob_m | `6` | `6` | `6` |
| dob_y | `1990` | `1990` | `1990` |
| email | `john@example.com` | `john@example.com` | `john@example.com` |
| web | `https://example.com` | `https://example.com` | _(empty)_ ⚠️ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- nickname: expected stored "johnny", got ""
- web: expected stored "https://example.com", got ""

## Evidence

<img src="../docs/img/real-ios18-iphone16pro-after-android-save.jpg" width="320" alt="iPhone 16 Pro: the nickname and website saved on Android are gone.">

_iPhone 16 Pro: the nickname and website saved on Android are gone._

<img src="../docs/img/debug-off-TC-001-after-save.jpg" width="640" alt="TC-001 on 1.0.0, right after Save Changes.">

_TC-001 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-001-reloaded.jpg" width="640" alt="TC-001 on 1.0.0, after reloading the page: what was really stored.">

_TC-001 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-001-reloaded.jpg" width="640" alt="TC-001 on the fixed 1.0.1, after reload.">

_TC-001 on the fixed 1.0.1, after reload._

<img src="../docs/img/debug-off-TC-005-after-save.jpg" width="640" alt="TC-005 on 1.0.0, right after Save Changes.">

_TC-005 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-005-reloaded.jpg" width="640" alt="TC-005 on 1.0.0, after reloading the page: what was really stored.">

_TC-005 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-005-reloaded.jpg" width="640" alt="TC-005 on the fixed 1.0.1, after reload.">

_TC-005 on the fixed 1.0.1, after reload._

Automated checks for this bug: [Playwright cases](../e2e/playwright/cases.json), [Cypress test](../e2e/cypress/cypress/e2e/settings-bugs.cy.js) ([video, 1.0.0](../docs/video/cypress-original.mp4), [video, 1.0.1](../docs/video/cypress-fixed.mp4)).

[All bugs](README.md) · [Project overview](../README.md)
