# BUG-10: javascript: and ftp: URLs are accepted as a website

🟨 **Minor** · **P2** · Security (also Validation) · Security

| | |
|---|---|
| Severity | **Minor**: javascript: and ftp: URLs pass validation. Not exploitable today only because the website is never stored (BUG-02) and output is escaped. |
| Priority | **P2**: Becomes a stored-link risk (CWE-20, CWE-79 class) the moment BUG-02 is fixed, so fix both together. |
| Type | Security (also Validation) |
| Reproducibility | Always: failed 14 of 14 recorded attempts (2 cases × 7 runs) |
| Who is affected | Admins only (needs manage_options). |
| How often | Needs a malicious or careless admin. |
| Workaround | Only by not typing javascript: or ftp: URLs; the plugin itself offers no protection. |
| Component | `FILTER_VALIDATE_URL accepts any scheme` |
| Found by | Code review, Automated browser suite |
| Fix risk | Low. |
| Standard | CWE-20 Improper Input Validation |
| Related | [BUG-02](BUG-02-website-can-never-be-saved-or-changed.md) |
| Status in 1.0.1 | Fixed: 6 of 6 attempts pass on 1.0.1 |

## Steps to reproduce

1. Enter javascript://%0Aalert(1) in Website, save

## Expected

Only http/https accepted.

## Actual

No error. (It is not stored only because of BUG-02, and output is escaped.)

## Cause in the code

FILTER_VALIDATE_URL accepts any scheme.

## Suggested fix

Check the scheme and store with esc_url_raw($url, ['http','https']).

## Test cases and recorded results

**TC-007** (P2): javascript: URL is rejected

_Why:_ Only http/https make sense for a website.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `javascript://%0Aalert(1)` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- expected a validation error, none shown

**TC-008** (P3): ftp:// URL is rejected

_Why:_ Only http/https make sense for a website.

| Field | Typed | Expected stored | Stored after reload (1.0.0) |
|---|---|---|---|
| fullname | `John Smith` | `(not checked)` | `John Smith` |
| nickname | `johnny` | `(not checked)` | _(empty)_ |
| address | `Rua A 1, Braga` | `(not checked)` | `Rua A 1, Braga` |
| dob_d | `15` | `(not checked)` | `15` |
| dob_m | `6` | `(not checked)` | `6` |
| dob_y | `1990` | `(not checked)` | `1990` |
| email | `john@example.com` | `(not checked)` | `john@example.com` |
| web | `ftp://example.com` | `(not checked)` | _(empty)_ |

Runs on 1.0.0: PHP 8.3, debug off: **FAIL** · PHP 8.3, WP_DEBUG on: **FAIL** · PHP 7.4, WP_DEBUG on: **FAIL** · Firefox, debug off: **FAIL** · WordPress 6.5, PHP 7.4: **FAIL** · PHP 8.3, debug off (repeat): **FAIL** · PHP 8.3, WP_DEBUG on (repeat): **FAIL**

Failure reasons recorded by the suite:

- expected a validation error, none shown

## Evidence

<img src="../docs/img/debug-off-TC-007-after-save.jpg" width="640" alt="TC-007 on 1.0.0, right after Save Changes.">

_TC-007 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-007-reloaded.jpg" width="640" alt="TC-007 on 1.0.0, after reloading the page: what was really stored.">

_TC-007 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-007-reloaded.jpg" width="640" alt="TC-007 on the fixed 1.0.1, after reload.">

_TC-007 on the fixed 1.0.1, after reload._

<img src="../docs/img/debug-off-TC-008-after-save.jpg" width="640" alt="TC-008 on 1.0.0, right after Save Changes.">

_TC-008 on 1.0.0, right after Save Changes._

<img src="../docs/img/debug-off-TC-008-reloaded.jpg" width="640" alt="TC-008 on 1.0.0, after reloading the page: what was really stored.">

_TC-008 on 1.0.0, after reloading the page: what was really stored._

<img src="../docs/img/fixed-debug-on-TC-008-reloaded.jpg" width="640" alt="TC-008 on the fixed 1.0.1, after reload.">

_TC-008 on the fixed 1.0.1, after reload._

Automated checks for this bug: [Playwright cases](../e2e/playwright/cases.json), [Cypress test](../e2e/cypress/cypress/e2e/settings-bugs.cy.js) ([video, 1.0.0](../docs/video/cypress-original.mp4), [video, 1.0.1](../docs/video/cypress-fixed.mp4)).

[All bugs](README.md) · [Project overview](../README.md)
