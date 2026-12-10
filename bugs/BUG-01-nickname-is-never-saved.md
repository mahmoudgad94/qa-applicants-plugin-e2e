# BUG-01: Nickname is never saved

🟥 **Critical** · **P1** · Data integrity (also Functional) · Data loss

| | |
|---|---|
| Severity | **Critical**: Every nickname the user types is thrown away while the page says "Settings saved." Silent data loss on a required field. |
| Priority | **P1**: Affects every save on every site; the field is marked required, so users will notice and lose trust. |
| Type | Data integrity (also Functional) |
| Reproducibility | Always: failed 21 of 21 recorded attempts (3 cases × 7 runs) |
| Who is affected | Every admin who saves the form. |
| How often | Every save. |
| Workaround | None in the UI. |
| Component | `plugin_options_validate(), lines 199-209 (returned array)` |
| Found by | Manual, Automated browser suite, Unit test U01, Android 16 emulator and iPhone 16 Pro simulator (iOS 18) |
| Fix risk | Low: one key added to the returned array. |
| Related | [BUG-05](BUG-05-required-markers-do-not-match-the-validation.md) |
| Status in 1.0.1 | Fixed: 9 of 9 attempts pass on 1.0.1 |

## Steps to reproduce

1. Open Settings > QA Test
2. Type a nickname, fill the other fields validly
3. Click Save Changes, reload

## Expected

The nickname is shown after reload.

## Actual

"Settings saved." appears, but the Nickname field is empty after reload.

## Cause in the code

plugin_options_validate() builds the returned array without the qa_test_nickname key (lines 199-209), so WordPress stores the option without it.

## Suggested fix

Copy the sanitised nickname into the returned options.

## Test cases and recorded results

**TC-002** (P1): Second valid save keeps every value

_Why:_ Every value typed must come back after reload.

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

**TC-003** (P1): Nickname is saved

_Why:_ Required field must persist.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `mo_dev` | `mo_dev` | _(empty)_ ⚠️ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- nickname: expected stored "mo_dev", got ""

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

<img src="../docs/img/real-android16-pixel-first-save.jpg" width="320" alt="Android 16, Chrome: after the first save the Nickname field is empty again.">

_Android 16, Chrome: after the first save the Nickname field is empty again._

<img src="../docs/img/real-ios18-iphone16pro-after-android-save.jpg" width="320" alt="Device run (emulator or simulator): ios18 iphone16pro after android save">

_Device run (emulator or simulator): ios18 iphone16pro after android save_

<img src="../docs/img/debug-off-TC-002-after-save.jpg" width="640" alt="TC-002 on 1.0.0, right after Save Changes.">

_TC-002 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-002-reloaded.jpg" width="640" alt="TC-002 on 1.0.0, after reloading the page: what was really stored.">

_TC-002 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-002-reloaded.jpg" width="640" alt="TC-002 on the fixed 1.0.1, after reload.">

_TC-002 on the fixed 1.0.1, after reload._

<img src="../docs/img/debug-off-TC-003-after-save.jpg" width="640" alt="TC-003 on 1.0.0, right after Save Changes.">

_TC-003 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-003-reloaded.jpg" width="640" alt="TC-003 on 1.0.0, after reloading the page: what was really stored.">

_TC-003 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-003-reloaded.jpg" width="640" alt="TC-003 on the fixed 1.0.1, after reload.">

_TC-003 on the fixed 1.0.1, after reload._

Automated checks for this bug: [Playwright cases](../e2e/playwright/cases.json), [Cypress test](../e2e/cypress/cypress/e2e/settings-bugs.cy.js) ([video, 1.0.0](../docs/video/cypress-original.mp4), [video, 1.0.1](../docs/video/cypress-fixed.mp4)).

[All bugs](README.md) · [Project overview](../README.md)
