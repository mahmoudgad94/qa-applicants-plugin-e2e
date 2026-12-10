# BUG-06: October is missing from the month list

🟧 **Major** · **P1** · Functional (also Data integrity) · Date of birth

| | |
|---|---|
| Severity | **Major**: Users born in October cannot enter their date of birth; a stored October is shown as "Choose..." and erased by the next save. |
| Priority | **P1**: About 1 in 12 users cannot complete the form correctly. |
| Type | Functional (also Data integrity) |
| Reproducibility | Always: failed 7 of 7 recorded attempts (1 case × 7 runs) |
| Who is affected | Users born in October (~8%). |
| How often | Always for them. |
| Workaround | None. |
| Component | `Months array, lines 153-165 (no '10')` |
| Found by | Manual, Automated browser suite, iPhone native picker |
| Fix risk | Low. |
| Status in 1.0.1 | Fixed: 3 of 3 attempts pass on 1.0.1 |

## Steps to reproduce

1. Open the Date of Birth Month dropdown

## Expected

All 12 months.

## Actual

September is followed by November, on desktop, Android and the iPhone native picker. A stored month 10 shows as "Choose..." and is wiped by the next save.

## Cause in the code

The months array (lines 153-165) has no '10' entry.

## Suggested fix

Build the list from $wp_locale for 1-12.

## Test cases and recorded results

**TC-035** (P1): October can be selected

_Why:_ All 12 months must exist.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `10` | `10` | _(empty)_ ⚠️ |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `https://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- dob_m: expected stored "10", got ""

## Evidence

<img src="../docs/img/real-ios18-month-picker.jpg" width="320" alt="iPhone month picker: September is followed by November.">

_iPhone month picker: September is followed by November._

<img src="../docs/img/debug-off-TC-035-after-save.jpg" width="640" alt="TC-035 on 1.0.0, right after Save Changes.">

_TC-035 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-035-reloaded.jpg" width="640" alt="TC-035 on 1.0.0, after reloading the page: what was really stored.">

_TC-035 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-035-reloaded.jpg" width="640" alt="TC-035 on the fixed 1.0.1, after reload.">

_TC-035 on the fixed 1.0.1, after reload._

Automated checks for this bug: [Playwright cases](../e2e/playwright/cases.json), [Cypress test](../e2e/cypress/cypress/e2e/settings-bugs.cy.js) ([video, 1.0.0](../docs/video/cypress-original.mp4), [video, 1.0.1](../docs/video/cypress-fixed.mp4)).

[All bugs](README.md) · [Project overview](../README.md)
