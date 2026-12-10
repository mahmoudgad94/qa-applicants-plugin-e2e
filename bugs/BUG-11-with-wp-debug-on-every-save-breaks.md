# BUG-11: With WP_DEBUG on, every save breaks

🟥 **Critical** · **P1** · Error handling (also Compatibility, Functional) · PHP / debug

| | |
|---|---|
| Severity | **Critical**: With WP_DEBUG and WP_DEBUG_DISPLAY on, every save ends on a blank options.php page with PHP warnings and "headers already sent"; the user never returns to the form. 54 of 54 saves broke, on PHP 7.4 and 8.x. |
| Priority | **P1**: Developer and staging sites run with debug on; PHP 9 will turn these warnings into errors. |
| Type | Error handling (also Compatibility, Functional) |
| Reproducibility | Always: 162 of 162 saves with debug display on (PHP 8.3 twice, PHP 7.4) |
| Who is affected | Developers, staging sites, any site with debug display on. |
| How often | Every save with debug display on. |
| Workaround | Turn WP_DEBUG_DISPLAY off (hides, does not fix). |
| Component | `Option keys read without defaults (lines 94, 110, 181, 203)` |
| Found by | Debug-mode site, Automated browser suite, Unit test U23 |
| Fix risk | Low. |
| Related | [BUG-02](BUG-02-website-can-never-be-saved-or-changed.md), [BUG-03](BUG-03-first-save-on-a-fresh-install-says-website-is-not-valid-for-.md) |
| Status in 1.0.1 | Fixed: 54 of 54 saves with WP_DEBUG on return to the settings page with no PHP message |

## Steps to reproduce

1. Enable WP_DEBUG and WP_DEBUG_DISPLAY
2. Open the page, click Save Changes

## Expected

Redirect back to the settings page with a notice.

## Actual

On load: 3 warnings (lines 94, 110). On save: the browser stays on a blank options.php page with "Undefined array key qa_test_web" (line 203) and "headers already sent". 54 of 54 saves broke.

## Cause in the code

Missing option keys are read without defaults; the warning is printed before WordPress sends the redirect header.

## Suggested fix

get_option() with defaults (wp_parse_args) and isset() for every read.

Other checks: `all (debug-on run)`

## Evidence

<img src="../docs/img/debug-on-TC-002-after-save.jpg" width="640" alt="WP_DEBUG on: the save stops on options.php with warnings and "headers already sent".">

_WP_DEBUG on: the save stops on options.php with warnings and "headers already sent"._

Automated checks for this bug: [Playwright cases](../e2e/playwright/cases.json), [Cypress test](../e2e/cypress/cypress/e2e/settings-bugs.cy.js) ([video, 1.0.0](../docs/video/cypress-original.mp4), [video, 1.0.1](../docs/video/cypress-fixed.mp4)).

[All bugs](README.md) · [Project overview](../README.md)
