# BUG-12: On phones and portrait tablets the fields run into the screen edge

🟨 **Minor** · **P3** · Visual / UI (also Compatibility, Usability) · Visual

| | |
|---|---|
| Severity | **Minor**: Chrome and Safari: fields touch the right edge with no margin. Firefox: fields run about 100 px past a 375 px screen and part of each field is hidden until the user scrolls sideways. Still usable. |
| Priority | **P3**: Mobile admin use is common for quick edits; core settings pages do not do this. |
| Type | Visual / UI (also Compatibility, Usability) |
| Reproducibility | Always: seen on every page load, in every browser and screen size listed |
| Who is affected | Phone and portrait-tablet users. |
| How often | Always at 768 px wide or less. |
| Workaround | None needed to use it; rotate to landscape on large phones. |
| Component | `Form printed outside .wrap (lines 51-52); inputs size=40 without regular-text class` |
| Found by | 13 device profiles (Chrome, Safari engines), Firefox at 375, 768, 1366 px, Android 16 emulator, iPhone 16 Pro simulator (iOS 18), Cypress |
| Fix risk | Low. |
| Related | [BUG-13](BUG-13-no-field-has-a-label-save-button-is-23-px-tall.md) |
| Status in 1.0.1 | Fixed: no overflow on any of 13 screen sizes |

## Steps to reproduce

1. Open the page at 320-768 px wide in Chrome or Safari (iPhone, Pixel, iPad Mini) and look at the right edge of the fields
2. Open it at 375 px in Firefox

## Expected

Fields keep the same 10-12 px side margin as WordPress core settings screens.

## Actual

On every profile up to 768 px (9 of 13, plus the Android emulator and iPhone simulator) 7 fields end exactly at the screen edge with 0 px margin, and the page is 1 px wider than the screen, so it moves sideways when swiped. Desktop and large tablets are fine. Firefox is worse: at 375 px the fields are 465 px wide and run 101 px past the screen, so the page scrolls about 100 px sideways (at 768 px: 1 px past).

## Cause in the code

The form is printed outside <div class="wrap"> (lines 51-52) and inputs use size=40 without the regular-text class.

## Suggested fix

Move the form into .wrap and use class="regular-text".

## Evidence

<img src="../docs/img/extra-firefox-layout-original-375.jpg" width="640" alt="Firefox, 375 px: the fields run about 100 px past the screen.">

_Firefox, 375 px: the fields run about 100 px past the screen._

<img src="../docs/img/real-ios18-iphone16pro-after-android-save.jpg" width="320" alt="Device run (emulator or simulator): ios18 iphone16pro after android save">

_Device run (emulator or simulator): ios18 iphone16pro after android save_

Automated checks for this bug: [Playwright cases](../e2e/playwright/cases.json), [Cypress test](../e2e/cypress/cypress/e2e/settings-bugs.cy.js) ([video, 1.0.0](../docs/video/cypress-original.mp4), [video, 1.0.1](../docs/video/cypress-fixed.mp4)).

[All bugs](README.md) · [Project overview](../README.md)
