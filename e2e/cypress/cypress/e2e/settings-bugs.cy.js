// Each test states the correct behaviour. On 1.0.0 the failing tests are the bugs; on 1.0.1 all should pass.
describe('QA Test settings page', () => {
  beforeEach(() => cy.openSettings());

  it('BUG-01: saves the nickname', () => {
    cy.saveForm({ nickname: 'johnny' });
    cy.saveForm({ nickname: 'johnny' });
    cy.stored('nickname').should('eq', 'johnny');
  });

  it('BUG-02: saves and changes the website', () => {
    cy.saveForm({ web: 'https://first.example.com' });
    cy.saveForm({ web: 'https://second.example.com' });
    cy.stored('web').should('eq', 'https://second.example.com');
  });

  it('BUG-04: keeps the last valid email when an invalid one is rejected', () => {
    cy.saveForm({ email: 'good@example.com' });
    cy.visit('/wp-admin/options-general.php?page=qa-test-settings');
    cy.saveForm({ email: 'not-an-email' });
    cy.errorShown().should('contain.text', 'mail');
    cy.stored('email').should('eq', 'good@example.com');
  });

  it('BUG-05: rejects an empty required nickname and accepts an empty optional address', () => {
    cy.saveForm({ nickname: '' });
    cy.errorShown().should('exist');
    cy.visit('/wp-admin/options-general.php?page=qa-test-settings');
    cy.saveForm({ address: '' });
    cy.get('#wpbody-content .notice-error, #wpbody-content .error').should('not.exist');
  });

  it('BUG-06: lists all 12 months, including October', () => {
    cy.get('[name="qa_test_options[qa_test_dob_m]"] option').then($o => {
      const months = [...$o].map(o => o.value).filter(Boolean);
      expect(months).to.have.length(12);
      expect(months).to.include('10');
    });
  });

  it('BUG-07: accepts 1950 (inside 1900-2017) and rejects 1990abc', () => {
    cy.saveForm({ dob_y: '1950' });
    cy.get('#wpbody-content .notice-error, #wpbody-content .error').should('not.exist');
    cy.visit('/wp-admin/options-general.php?page=qa-test-settings');
    cy.saveForm({ dob_y: '1990abc' });
    cy.errorShown().should('exist');
    cy.stored('dob_y').should('not.eq', '1990abc');
  });

  it('BUG-08: rejects 31 February', () => {
    cy.saveForm({ dob_d: '31' }, '2');
    cy.errorShown().should('exist');
  });

  it('BUG-09: accepts a hyphenated name and rejects symbols', () => {
    cy.saveForm({ fullname: 'Mary-Jane Watson' });
    cy.get('#wpbody-content .notice-error, #wpbody-content .error').should('not.exist');
    cy.visit('/wp-admin/options-general.php?page=qa-test-settings');
    cy.saveForm({ fullname: 'J@hn! #Smith' });
    cy.errorShown().should('exist');
  });

  it('BUG-10: rejects a javascript: URL', () => {
    cy.saveForm({ web: 'javascript://%0Aalert(1)' });
    cy.errorShown().should('exist');
  });

  it('BUG-13: gives every field a label', () => {
    cy.get('form[action="options.php"] input:not([type=hidden]):not([type=submit]), form[action="options.php"] select').each($el => {
      const id = $el.attr('id');
      expect(id, 'field id').to.be.a('string');
      cy.get(`label[for="${id}"]`).should('exist');
    });
  });

  it('BUG-12: keeps a side margin on a 375 px phone screen', () => {
    cy.viewport(375, 812);
    cy.reload();
    cy.window().then(w => {
      const fields = [...w.document.querySelectorAll('form[action="options.php"] input:not([type=hidden]), form[action="options.php"] select')];
      // clientWidth excludes a desktop scrollbar, so the margin is measured to the visible content edge.
      const edge = w.document.documentElement.clientWidth;
      const tight = fields.filter(e => edge - e.getBoundingClientRect().right < 8);
      expect(tight.map(e => e.name), 'fields with less than 8 px right margin').to.have.length(0);
      expect(w.document.documentElement.scrollWidth, 'page width').to.be.at.most(edge);
    });
  });
});
