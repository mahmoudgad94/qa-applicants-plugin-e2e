# BUG-05: Required markers do not match the validation

🟧 **Major** · **P2** · Validation (also Usability, Functional) · Required fields

| | |
|---|---|
| Severity | **Major**: Fields marked * can be left empty; the field without * is forced. The form's own promise is wrong. |
| Priority | **P2**: Empty required data reaches the database; users are blocked on an optional field. |
| Type | Validation (also Usability, Functional) |
| Reproducibility | Always: failed 21 of 21 recorded attempts (3 cases × 7 runs) |
| Who is affected | Every admin. |
| How often | Whenever a field is left empty. |
| Workaround | Type something in Address. |
| Component | `No nickname check; email checked only when not empty (line 181); address required (line 193)` |
| Found by | Manual, Automated browser suite, Unit tests U07-U09 |
| Fix risk | Low; needs product decision on which fields are required. |
| Related | [BUG-01](BUG-01-nickname-is-never-saved.md) |
| Status in 1.0.1 | Fixed: 9 of 9 attempts pass on 1.0.1 |

## Steps to reproduce

1. Leave Nickname (*) empty, save
2. Leave Email (*) empty, save
3. Leave Address (no *) empty, save

## Expected

Nickname and Email rejected; Address accepted.

## Actual

Nickname and Email empty are accepted; Address empty is rejected as required.

## Cause in the code

No check exists for nickname; email is checked only when not empty (line 181); address is checked as required (line 193).

## Suggested fix

Validate exactly the fields marked with *, and add required/aria-required to them.

## Test cases and recorded results

**TC-004** (P2): Empty nickname is rejected (field marked required)

_Why:_ Asterisk says required.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | _(empty)_ | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- expected a validation error, none shown

**TC-010** (P1): Empty email is rejected (field marked required)

_Why:_ Asterisk says required.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | _(empty)_ | `(not checked)` | _(empty)_ |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- expected a validation error, none shown

**TC-017** (P2): Empty address is accepted (field not marked required)

_Why:_ No asterisk on Address.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | _(empty)_ | `(not checked)` | _(empty)_ |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- unexpected error: Address is a required field

## Evidence

<img src="../docs/img/debug-off-TC-004-after-save.jpg" width="640" alt="TC-004 on 1.0.0, right after Save Changes.">

_TC-004 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-004-reloaded.jpg" width="640" alt="TC-004 on 1.0.0, after reloading the page: what was really stored.">

_TC-004 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-004-reloaded.jpg" width="640" alt="TC-004 on the fixed 1.0.1, after reload.">

_TC-004 on the fixed 1.0.1, after reload._

<img src="../docs/img/debug-off-TC-010-after-save.jpg" width="640" alt="TC-010 on 1.0.0, right after Save Changes.">

_TC-010 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-010-reloaded.jpg" width="640" alt="TC-010 on 1.0.0, after reloading the page: what was really stored.">

_TC-010 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-010-reloaded.jpg" width="640" alt="TC-010 on the fixed 1.0.1, after reload.">

_TC-010 on the fixed 1.0.1, after reload._

Automated checks for this bug: [Playwright cases](../e2e/playwright/cases.json), [Cypress test](../e2e/cypress/cypress/e2e/settings-bugs.cy.js) ([video, 1.0.0](../docs/video/cypress-original.mp4), [video, 1.0.1](../docs/video/cypress-fixed.mp4)).

[All bugs](README.md) · [Project overview](../README.md)
