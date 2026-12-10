# BUG-07: Year range and its message disagree; non-numeric years pass

🟧 **Major** · **P2** · Validation (also Error handling) · Date of birth

| | |
|---|---|
| Severity | **Major**: Valid years 1900-1969 are rejected although the message says 1900-2017; text like 1990abc is stored. |
| Priority | **P2**: Blocks every user born before 1970 and stores bad data for others. |
| Type | Validation (also Error handling) |
| Reproducibility | Always: failed 49 of 49 recorded attempts (7 cases × 7 runs) |
| Who is affected | Users born 1900-1969; anyone with a typo. |
| How often | Always for those inputs. |
| Workaround | None for 1900-1969. |
| Component | `Line 196: < 1970, intval(), trim() around the whole condition, && and || without brackets` |
| Found by | Manual, Automated browser suite, Unit tests, Code review |
| Fix risk | Low; upper limit 2017 needs product decision. |
| Related | [BUG-04](BUG-04-invalid-values-are-stored-even-when-an-error-is-shown.md), [BUG-08](BUG-08-day-and-full-date-are-not-validated.md) |
| Status in 1.0.1 | Fixed: 21 of 21 attempts pass on 1.0.1 |

## Steps to reproduce

1. Enter 1950, save
2. Enter 1990abc, save
3. Enter three spaces, save

## Expected

1950 accepted (message says 1900-2017); 1990abc rejected; spaces treated as empty.

## Actual

1950 and 1900 rejected; 1990abc, 2000.5 and 2e3 accepted and stored as typed; spaces rejected.

## Cause in the code

Line 196 checks < 1970, uses intval() (reads leading digits only) and wraps the whole condition in trim(), mixing && and || without brackets.

## Suggested fix

Trim, require exactly four digits, compare with 1900-2017.

## Test cases and recorded results

**TC-037** (P2): Year 1950 is accepted (message says 1900-2017)

_Why:_ Inside the stated range.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1950` | `(not checked)` | `1950` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- unexpected error: Date of Birth Year must be between 1900 and 2017

**TC-038** (P2): Year 1900 is accepted (lower bound in the message)

_Why:_ Boundary value.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1900` | `(not checked)` | `1900` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- unexpected error: Date of Birth Year must be between 1900 and 2017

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

**TC-042** (P2): Year '1990abc' is rejected

_Why:_ Non-numeric year.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990abc` | `(not checked)` | `1990abc` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- expected a validation error, none shown

**TC-043** (P3): Year '2000.5' is rejected

_Why:_ Years are integers.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `2000.5` | `(not checked)` | `2000.5` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- expected a validation error, none shown

**TC-044** (P3): Year '2e3' is rejected

_Why:_ Four-digit year only.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `2e3` | `(not checked)` | `2e3` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- expected a validation error, none shown

**TC-045** (P3): Year of spaces is treated as empty (optional field)

_Why:_ Optional field.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `   ` | `(not checked)` | `   ` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- unexpected error: Date of Birth Year must be between 1900 and 2017

## Evidence

<img src="../docs/img/debug-off-TC-037-after-save.jpg" width="640" alt="TC-037 on 1.0.0, right after Save Changes.">

_TC-037 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-037-reloaded.jpg" width="640" alt="TC-037 on 1.0.0, after reloading the page: what was really stored.">

_TC-037 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-037-reloaded.jpg" width="640" alt="TC-037 on the fixed 1.0.1, after reload.">

_TC-037 on the fixed 1.0.1, after reload._

<img src="../docs/img/debug-off-TC-038-after-save.jpg" width="640" alt="TC-038 on 1.0.0, right after Save Changes.">

_TC-038 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-038-reloaded.jpg" width="640" alt="TC-038 on 1.0.0, after reloading the page: what was really stored.">

_TC-038 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-038-reloaded.jpg" width="640" alt="TC-038 on the fixed 1.0.1, after reload.">

_TC-038 on the fixed 1.0.1, after reload._

Automated checks for this bug: [Playwright cases](../e2e/playwright/cases.json), [Cypress test](../e2e/cypress/cypress/e2e/settings-bugs.cy.js) ([video, 1.0.0](../docs/video/cypress-original.mp4), [video, 1.0.1](../docs/video/cypress-fixed.mp4)).

[All bugs](README.md) · [Project overview](../README.md)
