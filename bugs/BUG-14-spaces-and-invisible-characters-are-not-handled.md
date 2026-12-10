# BUG-14: Spaces and invisible characters are not handled

🟨 **Minor** · **P3** · Validation (also Data integrity, Usability) · Data

| | |
|---|---|
| Severity | **Minor**: A valid email or URL copied with a space is rejected; a name made of a non-breaking space is accepted; a typed &amp; turns into & on the next save. |
| Priority | **P3**: Copy-paste is common; data changes without the user editing it. |
| Type | Validation (also Data integrity, Usability) |
| Reproducibility | Always: failed 35 of 35 recorded attempts (5 cases × 7 runs) |
| Who is affected | Users who paste values. |
| How often | When pasting. |
| Workaround | Delete the space by hand. |
| Component | `No Unicode-aware trim before checks; esc_attr() does not double-encode` |
| Found by | Automated browser suite, Code review |
| Fix risk | Low. |
| Related | [BUG-04](BUG-04-invalid-values-are-stored-even-when-an-error-is-shown.md) |
| Status in 1.0.1 | Fixed: 15 of 15 attempts pass on 1.0.1 |

## Steps to reproduce

1. Enter " john@example.com " or " https://example.com "
2. Enter a single non-breaking space as name or address

## Expected

Surrounding spaces trimmed; visually empty values treated as empty.

## Actual

Valid email/URL with spaces rejected; non-breaking-space name accepted; a literal &amp; typed in Address turns into & on the next save.

## Cause in the code

trim() is not applied before checks and does not remove U+00A0; esc_attr() does not double-encode entities.

## Suggested fix

Unicode-aware trim before validation; double-encode values in the input.

## Test cases and recorded results

**TC-009** (P3): URL with surrounding spaces is trimmed and accepted

_Why:_ Pasted values often carry spaces.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | ` https://example.com ` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- unexpected error: Website is not valid.

**TC-014** (P3): Email with surrounding spaces is trimmed and accepted

_Why:_ Pasted values often carry spaces.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | ` john@example.com ` | `(not checked)` | ` john@example.com ` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- unexpected error: Email is not valid.

**TC-018** (P3): Address of a single non-breaking space is treated as empty

_Why:_ Visually empty value.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | ` ` | `(not checked)` | ` ` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- address: invalid value " " was stored

**TC-021** (P3): Literal '&amp;' typed survives save and reload

_Why:_ What you type is what you see.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `A &amp; B` | `A &amp; B` | `A & B` ⚠️ |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- address: expected stored "A &amp; B", got "A & B"

**TC-034** (P3): Non-breaking-space-only name is rejected

_Why:_ Visually empty value.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | ` ` | `(not checked)` | ` ` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- expected a validation error, none shown

## Evidence

<img src="../docs/img/debug-off-TC-009-after-save.jpg" width="640" alt="TC-009 on 1.0.0, right after Save Changes.">

_TC-009 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-009-reloaded.jpg" width="640" alt="TC-009 on 1.0.0, after reloading the page: what was really stored.">

_TC-009 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-009-reloaded.jpg" width="640" alt="TC-009 on the fixed 1.0.1, after reload.">

_TC-009 on the fixed 1.0.1, after reload._

<img src="../docs/img/debug-off-TC-014-after-save.jpg" width="640" alt="TC-014 on 1.0.0, right after Save Changes.">

_TC-014 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-014-reloaded.jpg" width="640" alt="TC-014 on 1.0.0, after reloading the page: what was really stored.">

_TC-014 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-014-reloaded.jpg" width="640" alt="TC-014 on the fixed 1.0.1, after reload.">

_TC-014 on the fixed 1.0.1, after reload._

Automated checks for this bug: [Playwright cases](../e2e/playwright/cases.json), [Cypress test](../e2e/cypress/cypress/e2e/settings-bugs.cy.js) ([video, 1.0.0](../docs/video/cypress-original.mp4), [video, 1.0.1](../docs/video/cypress-fixed.mp4)).

[All bugs](README.md) · [Project overview](../README.md)
