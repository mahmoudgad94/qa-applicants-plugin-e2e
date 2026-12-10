# Bugs found in QA Applicants Test 1.0.0

15 bugs: 3 critical, 7 major, 4 minor, 1 trivial.

Each page has the classification and the reasons for it, steps to reproduce, expected and actual results, the cause in the code, the suggested fix, the recorded test results and screenshots.

## Severity × priority

| | P1 | P2 | P3 | P4 |
|---|---|---|---|---|
| **Critical** | [01](BUG-01-nickname-is-never-saved.md) [02](BUG-02-website-can-never-be-saved-or-changed.md) [11](BUG-11-with-wp-debug-on-every-save-breaks.md) |  |  |  |
| **Major** | [03](BUG-03-first-save-on-a-fresh-install-says-website-is-not-valid-for-.md) [04](BUG-04-invalid-values-are-stored-even-when-an-error-is-shown.md) [06](BUG-06-october-is-missing-from-the-month-list.md) | [05](BUG-05-required-markers-do-not-match-the-validation.md) [07](BUG-07-year-range-and-its-message-disagree-non-numeric-years-pass.md) [08](BUG-08-day-and-full-date-are-not-validated.md) [09](BUG-09-full-name-rules-are-wrong-in-both-directions.md) |  |  |
| **Minor** |  | [10](BUG-10-javascript-and-ftp-urls-are-accepted-as-a-website.md) | [12](BUG-12-on-phones-and-portrait-tablets-the-fields-run-into-the-scree.md) [13](BUG-13-no-field-has-a-label-save-button-is-23-px-tall.md) [14](BUG-14-spaces-and-invisible-characters-are-not-handled.md) |  |
| **Trivial** |  |  |  | [15](BUG-15-markup-i18n-and-housekeeping.md) |

## List

| ID | Bug | Type | Severity | Priority | Reproducibility | 1.0.1 |
|---|---|---|---|---|---|---|
| [BUG-01](BUG-01-nickname-is-never-saved.md) | Nickname is never saved | Data integrity | 🟥 Critical | P1 | Always | Fixed |
| [BUG-02](BUG-02-website-can-never-be-saved-or-changed.md) | Website can never be saved or changed | Data integrity | 🟥 Critical | P1 | Always | Fixed |
| [BUG-03](BUG-03-first-save-on-a-fresh-install-says-website-is-not-valid-for-.md) | First save on a fresh install says "Website is not valid." for a valid URL | Validation | 🟧 Major | P1 | Always | Fixed |
| [BUG-04](BUG-04-invalid-values-are-stored-even-when-an-error-is-shown.md) | Invalid values are stored even when an error is shown | Data integrity | 🟧 Major | P1 | Always | Fixed |
| [BUG-05](BUG-05-required-markers-do-not-match-the-validation.md) | Required markers do not match the validation | Validation | 🟧 Major | P2 | Always | Fixed |
| [BUG-06](BUG-06-october-is-missing-from-the-month-list.md) | October is missing from the month list | Functional | 🟧 Major | P1 | Always | Fixed |
| [BUG-07](BUG-07-year-range-and-its-message-disagree-non-numeric-years-pass.md) | Year range and its message disagree; non-numeric years pass | Validation | 🟧 Major | P2 | Always | Fixed |
| [BUG-08](BUG-08-day-and-full-date-are-not-validated.md) | Day and full date are not validated | Validation | 🟧 Major | P2 | Always | Fixed |
| [BUG-09](BUG-09-full-name-rules-are-wrong-in-both-directions.md) | Full Name rules are wrong in both directions | Validation | 🟧 Major | P2 | Always | Fixed |
| [BUG-10](BUG-10-javascript-and-ftp-urls-are-accepted-as-a-website.md) | javascript: and ftp: URLs are accepted as a website | Security | 🟨 Minor | P2 | Always | Fixed |
| [BUG-11](BUG-11-with-wp-debug-on-every-save-breaks.md) | With WP_DEBUG on, every save breaks | Error handling | 🟥 Critical | P1 | Always | Fixed |
| [BUG-12](BUG-12-on-phones-and-portrait-tablets-the-fields-run-into-the-scree.md) | On phones and portrait tablets the fields run into the screen edge | Visual / UI | 🟨 Minor | P3 | Always | Fixed |
| [BUG-13](BUG-13-no-field-has-a-label-save-button-is-23-px-tall.md) | No field has a label; Save button is 23 px tall | Accessibility | 🟨 Minor | P3 | Always | Fixed |
| [BUG-14](BUG-14-spaces-and-invisible-characters-are-not-handled.md) | Spaces and invisible characters are not handled | Validation | 🟨 Minor | P3 | Always | Fixed |
| [BUG-15](BUG-15-markup-i18n-and-housekeeping.md) | Markup, i18n and housekeeping | Code quality | ⬜ Trivial | P4 | Always | Fixed in 1.0.1 (see the diff) |

## Scales

| Severity | Meaning |
|---|---|
| Blocker | The feature cannot be used at all and there is no workaround. |
| Critical | User data is lost or the main action fails, silently or with no workaround. |
| Major | A main rule is wrong; wrong data is accepted or right data is rejected; a workaround exists. |
| Minor | Works, but looks wrong, is hard to use, or breaks a standard; low impact. |
| Trivial | Cosmetic or code-style only; no effect on users. |

| Priority | Meaning |
|---|---|
| P1 | Fix before release. |
| P2 | Fix in this release. |
| P3 | Fix in the next release. |
| P4 | Fix when convenient. |

| Type | Meaning |
|---|---|
| Functional | A feature does not do what it should. |
| Data integrity | Stored data is lost, wrong or overwritten. |
| Validation | Input rules accept bad input or reject good input. |
| Visual / UI | Layout, spacing or rendering is wrong. |
| Usability | Works, but confuses or slows the user. |
| Accessibility | Fails WCAG 2.2 or assistive-technology use. |
| Security | Can be abused or weakens protection. |
| Compatibility | Differs across PHP versions, browsers, devices or WordPress settings. |
| Error handling | Errors, warnings or messages are wrong, missing or break the flow. |
| Localization | Text cannot be translated or breaks for non-English input. |
| Code quality | Standards, markup or maintainability; no direct user effect. |
