const PAGE = '/wp-admin/options-general.php?page=qa-test-settings';
const f = name => `[name="qa_test_options[qa_test_${name}]"]`;
const VALID = { fullname: 'John Smith', nickname: 'johnny', address: 'Rua A 1, Braga', dob_d: '15', dob_y: '1990', email: 'john@example.com', web: 'https://example.com' };

Cypress.Commands.add('login', () => {
  cy.session('admin', () => {
    cy.visit('/wp-login.php');
    cy.get('#user_login').clear().type('admin');
    cy.get('#user_pass').clear().type('password', { log: false });
    cy.get('#wp-submit').click();
    cy.url().should('include', '/wp-admin');
  });
});
Cypress.Commands.add('openSettings', () => { cy.login(); cy.visit(PAGE); cy.get('form[action="options.php"]').should('exist'); });
// Types values (valid defaults overridden by `values`), removes browser-side limits so the server rules are tested, and saves.
Cypress.Commands.add('saveForm', (values = {}, month = '6') => {
  const all = { ...VALID, ...values };
  cy.get('form[action="options.php"]').then($f => { $f[0].noValidate = true; $f.find('[maxlength]').removeAttr('maxlength'); });
  Object.entries(all).forEach(([k, v]) => { cy.get(f(k)).clear(); if (v !== '') cy.get(f(k)).type(v, { delay: 0 }); });
  cy.get(f('dob_m')).select(month);
  cy.get('form[action="options.php"] [type=submit]').click();
});
Cypress.Commands.add('stored', name => { cy.visit(PAGE); return cy.get(f(name)).invoke('val'); });
Cypress.Commands.add('errorShown', () => cy.get('#wpbody-content').find('.notice-error, .error'));
