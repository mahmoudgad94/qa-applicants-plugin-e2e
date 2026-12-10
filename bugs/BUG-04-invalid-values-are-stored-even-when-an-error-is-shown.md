# BUG-04: Invalid values are stored even when an error is shown

🟧 **Major** · **P1** · Data integrity (also Validation) · Validation

| | |
|---|---|
| Severity | **Major**: The error appears, but the invalid value replaces the user's last valid value anyway. |
| Priority | **P1**: Any typo destroys good data; the error message gives a false sense of safety. |
| Type | Data integrity (also Validation) |
| Reproducibility | Always: failed 35 of 35 recorded attempts (5 cases × 7 runs) |
| Who is affected | Any admin who makes a typo. |
| How often | Every invalid save. |
| Workaround | Retype the old value from memory. |
| Component | `plugin_options_validate(): add_settings_error() is called but the raw input is still returned` |
| Found by | Manual, Automated browser suite, Unit tests |
| Fix risk | Medium: needs the old value per field. |
| Related | [BUG-07](BUG-07-year-range-and-its-message-disagree-non-numeric-years-pass.md), [BUG-09](BUG-09-full-name-rules-are-wrong-in-both-directions.md) |
| Status in 1.0.1 | Fixed: 15 of 15 attempts pass on 1.0.1 |

## Steps to reproduce

1. Save a valid email
2. Change it to not-an-email, save, reload

## Expected

Error shown and the previous valid email kept.

## Actual

Error shown, and not-an-email replaces the valid email. Same for John2, abc year, john@, a@b@example.com.

## Cause in the code

add_settings_error() only adds a notice; the callback still returns the raw input for every field.

## Suggested fix

For each field, keep the old value when validation fails.

## Test cases and recorded results

**TC-011** (P2): Email without domain is rejected

_Why:_ Invalid email must not be stored.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@` | `(not checked)` | `john@` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- email: invalid value "john@" was stored

**TC-013** (P3): Email with two @ is rejected

_Why:_ Invalid email must not be stored.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `a@b@example.com` | `(not checked)` | `a@b@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- email: invalid value "a@b@example.com" was stored

**TC-024** (P2): Name with digits is rejected and not stored

_Why:_ Invalid value must not replace the saved one.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John2` | `(not checked)` | `John2` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- fullname: invalid value "John2" was stored

**TC-041** (P2): Year 'abc' is rejected and not stored

_Why:_ Non-numeric year.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `abc` | `(not checked)` | `abc` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- dob_y: invalid value "abc" was stored

**TC-053** (P1): Invalid email does not overwrite the saved valid email

_Why:_ Data protection: keep the last good value.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `not-an-email` | `john@example.com` | `not-an-email` ⚠️ |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- email: expected stored "john@example.com", got "not-an-email"

## Evidence

<img src="../docs/img/debug-off-TC-011-after-save.jpg" width="640" alt="TC-011 on 1.0.0, right after Save Changes.">

_TC-011 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-011-reloaded.jpg" width="640" alt="TC-011 on 1.0.0, after reloading the page: what was really stored.">

_TC-011 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-011-reloaded.jpg" width="640" alt="TC-011 on the fixed 1.0.1, after reload.">

_TC-011 on the fixed 1.0.1, after reload._

<img src="../docs/img/debug-off-TC-013-after-save.jpg" width="640" alt="TC-013 on 1.0.0, right after Save Changes.">

_TC-013 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-013-reloaded.jpg" width="640" alt="TC-013 on 1.0.0, after reloading the page: what was really stored.">

_TC-013 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-013-reloaded.jpg" width="640" alt="TC-013 on the fixed 1.0.1, after reload.">

_TC-013 on the fixed 1.0.1, after reload._

Automated checks for this bug: [Playwright cases](../e2e/playwright/cases.json), [Cypress test](../e2e/cypress/cypress/e2e/settings-bugs.cy.js) ([video, 1.0.0](../docs/video/cypress-original.mp4), [video, 1.0.1](../docs/video/cypress-fixed.mp4)).

[All bugs](README.md) · [Project overview](../README.md)
