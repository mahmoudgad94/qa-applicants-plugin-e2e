# BUG-15: Markup, i18n and housekeeping

⬜ **Trivial** · **P4** · Code quality (also Localization, Maintainability) · Code quality

| | |
|---|---|
| Severity | **Trivial**: No direct user effect today. |
| Priority | **P4**: Blocks translation and risks name clashes with other plugins (plugin_options_validate is a generic global name). |
| Type | Code quality (also Localization, Maintainability) |
| Reproducibility | Always: seen on every page load, in every browser and screen size listed |
| Who is affected | Developers and translators. |
| How often | Not applicable: affects code and translation, not a user action. |
| Workaround | Not applicable (code quality). |
| Component | `Whole file` |
| Found by | Code review, php -l on PHP 7.4 and 8.0-8.5 |
| Fix risk | Low. |
| Status in 1.0.1 | Fixed in 1.0.1 (see the diff) |

## Steps to reproduce

1. Read the source

## Expected

WordPress coding standards.

## Actual

Stray </span> (line 55); invalid value attribute on <select> (line 107); selected check hard-coded to dob_m (line 110); no strings translatable although a text domain is declared; generic function names (plugin_options_validate); no uninstall cleanup.

## Cause in the code

The file was not checked against the WordPress coding standards (PHPCS) or the i18n tools.

## Suggested fix

Prefix every function (qa_test_), wrap all strings in __() with the 'qa-test' text domain, remove the stray </span>, use selected() for the month, and delete the option in an uninstall hook.

## Evidence

<img src="../docs/img/extra-rtl-arabic-desktop.jpg" width="640" alt="Arabic admin: the plugin text stays in English.">

_Arabic admin: the plugin text stays in English._

Automated checks for this bug: [Playwright cases](../e2e/playwright/cases.json), [Cypress test](../e2e/cypress/cypress/e2e/settings-bugs.cy.js) ([video, 1.0.0](../docs/video/cypress-original.mp4), [video, 1.0.1](../docs/video/cypress-fixed.mp4)).

[All bugs](README.md) · [Project overview](../README.md)
