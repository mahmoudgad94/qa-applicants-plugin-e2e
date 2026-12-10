# BUG-08: Day and full date are not validated

🟧 **Major** · **P2** · Validation (also Data integrity) · Date of birth

| | |
|---|---|
| Severity | **Major**: Impossible dates (day 0, 32, 31 February, 29 February 2001) are stored as valid. |
| Priority | **P2**: Any code that later reads the date will break or show nonsense. |
| Type | Validation (also Data integrity) |
| Reproducibility | Always: failed 42 of 42 recorded attempts (6 cases × 7 runs) |
| Who is affected | Any admin. |
| How often | Whenever a wrong day is typed. |
| Workaround | Type carefully. |
| Component | `No check for day or full date` |
| Found by | Automated browser suite, Unit tests |
| Fix risk | Low. |
| Related | [BUG-07](BUG-07-year-range-and-its-message-disagree-non-numeric-years-pass.md) |
| Status in 1.0.1 | Fixed: 18 of 18 attempts pass on 1.0.1 |

## Steps to reproduce

1. Enter day 0, 32 or -5, save
2. Enter 31 February, 31 April, 29 February 2001, save

## Expected

Rejected.

## Actual

All accepted and stored.

## Cause in the code

There is no validation for day or for the combined date.

## Suggested fix

Day 1-31 digits only, and checkdate() when day and month are given.

## Test cases and recorded results

**TC-046** (P2): Day 0 is rejected

_Why:_ Days start at 1.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `0` | `(not checked)` | `0` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- expected a validation error, none shown

**TC-047** (P2): Day 32 is rejected

_Why:_ Days end at 31.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `32` | `(not checked)` | `32` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- expected a validation error, none shown

**TC-048** (P2): Day -5 is rejected

_Why:_ Negative day.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `-5` | `(not checked)` | `-5` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- expected a validation error, none shown

**TC-049** (P2): 31 February is rejected

_Why:_ Date does not exist.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `31` | `(not checked)` | `31` |
| dob_m | `2` | `(not checked)` | `2` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- expected a validation error, none shown

**TC-050** (P3): 31 April is rejected

_Why:_ Date does not exist.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `31` | `(not checked)` | `31` |
| dob_m | `4` | `(not checked)` | `4` |
| dob_y | `2000` | `(not checked)` | `2000` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- expected a validation error, none shown

**TC-051** (P3): 29 February 2001 is rejected (not a leap year)

_Why:_ Leap-year rule.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `29` | `(not checked)` | `29` |
| dob_m | `2` | `(not checked)` | `2` |
| dob_y | `2001` | `(not checked)` | `2001` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- expected a validation error, none shown

## Evidence

<img src="../docs/img/debug-off-TC-046-after-save.jpg" width="640" alt="TC-046 on 1.0.0, right after Save Changes.">

_TC-046 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-046-reloaded.jpg" width="640" alt="TC-046 on 1.0.0, after reloading the page: what was really stored.">

_TC-046 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-046-reloaded.jpg" width="640" alt="TC-046 on the fixed 1.0.1, after reload.">

_TC-046 on the fixed 1.0.1, after reload._

<img src="../docs/img/debug-off-TC-047-after-save.jpg" width="640" alt="TC-047 on 1.0.0, right after Save Changes.">

_TC-047 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-047-reloaded.jpg" width="640" alt="TC-047 on 1.0.0, after reloading the page: what was really stored.">

_TC-047 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-047-reloaded.jpg" width="640" alt="TC-047 on the fixed 1.0.1, after reload.">

_TC-047 on the fixed 1.0.1, after reload._

Automated checks for this bug: [Playwright cases](../e2e/playwright/cases.json), [Cypress test](../e2e/cypress/cypress/e2e/settings-bugs.cy.js) ([video, 1.0.0](../docs/video/cypress-original.mp4), [video, 1.0.1](../docs/video/cypress-fixed.mp4)).

[All bugs](README.md) · [Project overview](../README.md)
