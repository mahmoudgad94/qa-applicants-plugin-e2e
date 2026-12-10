# BUG-09: Full Name rules are wrong in both directions

🟧 **Major** · **P2** · Validation (also Localization, Error handling) · Full Name

| | |
|---|---|
| Severity | **Major**: Real names with hyphens are rejected; symbols, HTML and Arabic-Indic digits are accepted; one input can show the same error twice. |
| Priority | **P2**: Rejects real users (Mary-Jane) and accepts junk. |
| Type | Validation (also Localization, Error handling) |
| Reproducibility | Always: failed 56 of 56 recorded attempts (8 cases × 7 runs) |
| Who is affected | Users with hyphenated names; non-English input. |
| How often | Always for those inputs. |
| Workaround | Remove the hyphen from the name. |
| Component | `Two partial blacklists, lines 178 and 187` |
| Found by | Manual, Automated browser suite, Unit tests |
| Fix risk | Low; name rules need product decision. |
| Related | [BUG-04](BUG-04-invalid-values-are-stored-even-when-an-error-is-shown.md) |
| Status in 1.0.1 | Fixed: 24 of 24 attempts pass on 1.0.1 |

## Steps to reproduce

1. Enter Mary-Jane Watson
2. Enter J@hn! #Smith, <b>Bold</b>, ..., John١٢٣ or an emoji
3. Enter John_2

## Expected

Real names (hyphen) accepted; symbols, digits in any script and punctuation-only rejected; one error per problem.

## Actual

The hyphenated name is rejected; all the others are accepted; John_2 shows the same error twice.

## Cause in the code

Two partial blacklists (lines 178 and 187): [0-9] covers only ASCII digits, and the second list includes '-' but not @ ! # < >.

## Suggested fix

One allow-list: Unicode letters, spaces, dots, hyphens, apostrophes, at least one letter.

## Test cases and recorded results

**TC-025** (P3): Name with digit and underscore gives one error

_Why:_ One message per problem.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John_2` | `(not checked)` | `John_2` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- expected 1 error message(s), got 2

**TC-026** (P2): Hyphenated name is accepted

_Why:_ Real names contain hyphens.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `Mary-Jane Watson` | `(not checked)` | `Mary-Jane Watson` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- unexpected error: Full Name consist of only letters and dots.

**TC-027** (P2): Name with @ ! # is rejected

_Why:_ Message says letters and dots only.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `J@hn! #Smith` | `(not checked)` | `J@hn! #Smith` |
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

**TC-029** (P3): Punctuation-only name is rejected

_Why:_ A name needs letters.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `...` | `(not checked)` | `...` |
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

**TC-030** (P3): Name with HTML tags is rejected

_Why:_ Letters and dots only.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `<b>Bold</b>` | `(not checked)` | `<b>Bold</b>` |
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

**TC-031** (P3): Name with Arabic-Indic digits is rejected

_Why:_ Digits in any script.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John١٢٣` | `(not checked)` | `John١٢٣` |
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

**TC-032** (P4): Name with emoji is rejected

_Why:_ Letters and dots only.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John 😀` | `(not checked)` | `John 😀` |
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

<img src="../docs/img/debug-off-TC-025-after-save.jpg" width="640" alt="TC-025 on 1.0.0, right after Save Changes.">

_TC-025 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-025-reloaded.jpg" width="640" alt="TC-025 on 1.0.0, after reloading the page: what was really stored.">

_TC-025 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-025-reloaded.jpg" width="640" alt="TC-025 on the fixed 1.0.1, after reload.">

_TC-025 on the fixed 1.0.1, after reload._

<img src="../docs/img/debug-off-TC-026-after-save.jpg" width="640" alt="TC-026 on 1.0.0, right after Save Changes.">

_TC-026 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-026-reloaded.jpg" width="640" alt="TC-026 on 1.0.0, after reloading the page: what was really stored.">

_TC-026 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-026-reloaded.jpg" width="640" alt="TC-026 on the fixed 1.0.1, after reload.">

_TC-026 on the fixed 1.0.1, after reload._

Automated checks for this bug: [Playwright cases](../e2e/playwright/cases.json), [Cypress test](../e2e/cypress/cypress/e2e/settings-bugs.cy.js) ([video, 1.0.0](../docs/video/cypress-original.mp4), [video, 1.0.1](../docs/video/cypress-fixed.mp4)).

[All bugs](README.md) · [Project overview](../README.md)
