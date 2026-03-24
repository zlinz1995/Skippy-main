BODY_HTML = """
  <main class="app-shell">
    <p class="eyebrow app-kicker">Player Recovery Assistant</p>

    <section class="section intake" aria-label="Recovery request">
      <form id="recovery-form">
        <div class="field-grid">
          <label>
            Account ID or Username
            <input id="account_id" name="account_id" placeholder="Example: zulu312" required>
          </label>
          <div class="custom-select" id="issue-select">
            <label class="select-label" for="issue_type">What do you need help with?</label>
            <input type="hidden" id="issue_type" name="issue_type" value="account_unlock">
            <button type="button" class="select-trigger" id="issue-trigger" aria-haspopup="listbox" aria-expanded="false">
              Unlock my account
            </button>
            <div class="select-menu" id="issue-menu" hidden>
              <button type="button" class="select-option issue-option active" data-value="account_unlock">Unlock my account</button>
              <button type="button" class="select-option issue-option" data-value="password_reset">Reset my password</button>
              <button type="button" class="select-option issue-option" data-value="mfa_reset">Reset authenticator or MFA</button>
              <button type="button" class="select-option issue-option" data-value="ownership_dispute">Resolve an ownership dispute</button>
              <button type="button" class="select-option issue-option" data-value="general_support">General account support</button>
            </div>
          </div>
        </div>

        <div class="proofs-block custom-select" id="proofs-select">
          <label class="block-label" for="proofs-trigger">Which recovery proofs do you still have?</label>
          <p class="field-help">Choose every option you can still use.</p>
          <button type="button" class="select-trigger" id="proofs-trigger" aria-haspopup="listbox" aria-expanded="false">
            <span id="proofs-summary-text">Select recovery proofs</span>
          </button>
          <div class="select-menu proofs-menu" id="proofs-menu" hidden>
            <button type="button" class="select-option proof-option" data-value="email_access" data-label="Email access">Email access</button>
            <button type="button" class="select-option proof-option" data-value="trusted_device" data-label="Usual device">Usual device</button>
            <button type="button" class="select-option proof-option" data-value="backup_code" data-label="Backup code">Backup code</button>
            <button type="button" class="select-option proof-option" data-value="phone_access" data-label="Recovery phone">Recovery phone</button>
            <button type="button" class="select-option proof-option" data-value="identity_document" data-label="Identity documents">Identity documents</button>
            <button type="button" class="select-option proof-option" data-value="recent_activity" data-label="Recent activity">Recent activity</button>
          </div>
        </div>

        <label>
          Describe what happened
          <textarea id="issue_description" name="issue_description" placeholder="Example: I forgot my password, still have access to the account email, and can confirm from my usual laptop."></textarea>
        </label>

        <div class="actions">
          <button id="submit-button" type="submit" class="primary-button">Check Recovery Options</button>
        </div>
      </form>

      <div id="error-message" class="error"></div>
    </section>

    <section class="section result" aria-label="Recovery result">
      <div class="result-flow">
        <div id="decision-badge" class="decision-badge-large idle">Awaiting Input</div>
        <p class="decision-path-line">Decision path: <span id="decision-path">Waiting for request</span></p>
      </div>
      <div class="explanation-grid">
        <div class="explanation-item">
          <span>Risk Summary</span>
          <p id="risk-summary">Submit a request to see how the engine evaluates risk.</p>
        </div>
        <div class="explanation-item">
          <span>Ownership Summary</span>
          <p id="ownership-summary">Ownership guidance will appear here after the engine reviews the request.</p>
        </div>
        <div class="explanation-item">
          <span>Decision Summary</span>
          <p id="decision-summary">The final explanation will appear here once the request is processed.</p>
        </div>
        <div class="explanation-item">
          <span>Next Required Action</span>
          <p id="next-action">The next step will appear here after the request is processed.</p>
        </div>
      </div>
    </section>
  </main>
"""
