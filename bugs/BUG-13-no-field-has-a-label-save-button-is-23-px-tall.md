# BUG-13: No field has a label; Save button is 23 px tall

🟨 **Minor** · **P3** · Accessibility (also Usability, Visual / UI) · Accessibility

| | |
|---|---|
| Severity | **Minor**: Screen readers announce unnamed edit fields; required state is not exposed; the Save button is 23 px tall; help text is 10 px. |
| Priority | **P3**: WCAG 2.2 AA failures (1.3.1, 3.3.2, 4.1.2, 2.5.8); WordPress core targets AA. |
| Type | Accessibility (also Usability, Visual / UI) |
| Reproducibility | Always: seen on every page load, in every browser and screen size listed |
| Who is affected | Screen-reader, keyboard and touch users. |
| How often | Always. |
| Workaround | None for screen-reader users. |
| Component | `add_settings_field() without label_for; custom submit without button-primary` |
| Found by | Device measurements, Code review, axe scan |
| Fix risk | Low. |
| Standard | WCAG 2.2 SC 1.3.1, 3.3.2, 4.1.2, 2.5.8 |
| Related | [BUG-12](BUG-12-on-phones-and-portrait-tablets-the-fields-run-into-the-scree.md) |
| Status in 1.0.1 | Fixed: axe-core reports 0 violations on 1.0.1 |

## Steps to reproduce

1. Inspect the fields with a screen reader or devtools

## Expected

Each input has a <label for>; required state is exposed; tap targets are at least 24 px (WCAG 2.2 AA 2.5.8).

## Actual

0 of 8 fields have an accessible name; no required/aria-required; Save button is 23 px high; email and URL fields use type=text; helper text is 10 px.

## Cause in the code

add_settings_field() is called without label_for; the button has no button-primary class.

## Suggested fix

label_for, required, type=email/url, submit_button(), p.description.

## Evidence

<img src="../docs/img/extra-axe-axe-original.jpg" width="640" alt="axe-core scan of the original page.">

_axe-core scan of the original page._

Automated checks for this bug: [Playwright cases](../e2e/playwright/cases.json), [Cypress test](../e2e/cypress/cypress/e2e/settings-bugs.cy.js) ([video, 1.0.0](../docs/video/cypress-original.mp4), [video, 1.0.1](../docs/video/cypress-fixed.mp4)).

[All bugs](README.md) · [Project overview](../README.md)
