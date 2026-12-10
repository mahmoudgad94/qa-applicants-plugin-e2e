const { defineConfig } = require('cypress');
module.exports = defineConfig({
  video: true,
  videoCompression: 32,
  screenshotOnRunFailure: true,
  viewportWidth: 1280,
  viewportHeight: 900,
  e2e: { supportFile: 'cypress/support.js', specPattern: 'cypress/e2e/**/*.cy.js', baseUrl: process.env.QA_BASE_URL || 'http://127.0.0.1:9400' },
});
