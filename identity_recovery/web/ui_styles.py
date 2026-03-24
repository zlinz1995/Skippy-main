STYLE = """
    :root {
      --bg-0: #030814;
      --bg-1: #071321;
      --bg-2: #0b1f38;
      --text: #edf8ff;
      --muted: #93b4d7;
      --line: rgba(111, 213, 255, 0.22);
      --line-soft: rgba(111, 213, 255, 0.10);
      --cyan: #74d5ff;
      --cyan-strong: #4ebdf7;
      --green: #7fffd4;
      --amber: #ffe08a;
      --red: #ff8cab;
      --panel: rgba(6, 18, 39, 0.34);
    }

    * { box-sizing: border-box; }

    html,
    body {
      margin: 0;
      min-height: 100%;
      background-color: var(--bg-1);
    }

    body {
      min-height: 100vh;
      font-family: "Segoe UI", Bahnschrift, sans-serif;
      color: var(--text);
      background:
        radial-gradient(circle at 18% 14%, rgba(35, 130, 255, 0.26), transparent 26rem),
        radial-gradient(circle at 82% 12%, rgba(0, 194, 255, 0.16), transparent 28rem),
        radial-gradient(circle at 50% 60%, rgba(28, 87, 182, 0.22), transparent 38rem),
        radial-gradient(circle at 50% 96%, rgba(22, 132, 255, 0.18), transparent 24rem),
        linear-gradient(180deg, #030814 0%, #06111f 36%, #081629 100%);
      background-repeat: no-repeat;
      background-size: cover;
      background-attachment: fixed;
    }

    body::before {
      content: "";
      position: fixed;
      inset: 0;
      pointer-events: none;
      background:
        linear-gradient(180deg, rgba(1, 6, 16, 0.24), rgba(2, 11, 24, 0.18)),
        radial-gradient(circle at center, rgba(255, 255, 255, 0.02), transparent 50%),
        repeating-linear-gradient(
          90deg,
          transparent 0,
          transparent 140px,
          rgba(111, 213, 255, 0.018) 140px,
          rgba(111, 213, 255, 0.018) 141px
        );
      opacity: 0.9;
    }

    .app-shell {
      width: min(700px, calc(100% - 1.5rem));
      margin: 0 auto;
      padding: 1.1rem 0 2.6rem;
    }

    .section {
      padding: 1.05rem 0;
      position: relative;
    }

    .section + .section {
      border-top: 1px solid var(--line-soft);
    }

    .eyebrow {
      margin: 0 0 0.45rem;
      color: var(--cyan);
      font-size: 0.74rem;
      font-weight: 700;
      letter-spacing: 0.18em;
      text-transform: uppercase;
    }

    .app-kicker {
      text-align: center;
      margin-bottom: 0.8rem;
    }

    h2 {
      margin: 0;
      font-family: Cambria, Georgia, serif;
      font-weight: 600;
      letter-spacing: 0.02em;
    }

    .section-copy,
    .status-note,
    .details-copy,
    .field-help,
    .explanation-item p,
    .decision-path-line {
      color: var(--muted);
      line-height: 1.7;
    }

    .section-copy {
      margin: 0.28rem 0 0;
      max-width: 34rem;
      line-height: 1.5;
    }

    .primary-button {
      font: inherit;
      border: 0;
      cursor: pointer;
    }

    form {
      display: grid;
      gap: 0.95rem;
    }

    .field-grid {
      display: grid;
      gap: 0.8rem;
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }

    .field-grid.compact {
      grid-template-columns: repeat(3, minmax(0, 1fr));
      margin-top: 0.75rem;
    }

    .custom-select {
      position: relative;
    }

    label {
      color: var(--text);
      font-size: 0.9rem;
      font-weight: 600;
    }

    label {
      display: grid;
      gap: 0.34rem;
    }

    input,
    select,
    textarea {
      width: 100%;
      border: 0;
      outline: 1px solid var(--line-soft);
      border-radius: 12px;
      padding: 0.72rem 0.82rem;
      background: rgba(3, 14, 33, 0.5);
      color: var(--text);
      font: inherit;
    }

    select,
    option {
      background: #0a2240;
      color: var(--text);
    }

    input::placeholder,
    textarea::placeholder {
      color: rgba(153, 187, 221, 0.78);
    }

    input:-webkit-autofill,
    input:-webkit-autofill:hover,
    input:-webkit-autofill:focus,
    textarea:-webkit-autofill,
    textarea:-webkit-autofill:hover,
    textarea:-webkit-autofill:focus,
    select:-webkit-autofill,
    select:-webkit-autofill:hover,
    select:-webkit-autofill:focus {
      -webkit-text-fill-color: var(--text);
      -webkit-box-shadow: 0 0 0 1000px rgba(3, 14, 33, 0.5) inset;
      box-shadow: 0 0 0 1000px rgba(3, 14, 33, 0.5) inset;
      transition: background-color 9999s ease-in-out 0s;
      caret-color: var(--text);
    }

    input:focus,
    select:focus,
    textarea:focus {
      outline: 1px solid var(--line);
      box-shadow: 0 0 0 3px rgba(111, 213, 255, 0.08);
    }

    textarea {
      min-height: 6.5rem;
      resize: vertical;
    }

    .proofs-block {
      display: grid;
      gap: 0.35rem;
    }

    .select-label {
      display: block;
      margin-bottom: 0.34rem;
    }

    .select-trigger {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 1rem;
      width: 100%;
      padding: 0.72rem 0.82rem;
      border: 0;
      border-radius: 12px;
      background: rgba(8, 30, 68, 0.62);
      color: var(--text);
      font: inherit;
      text-align: left;
      outline: 1px solid var(--line-soft);
      cursor: pointer;
    }

    .custom-select.is-open .select-trigger {
      outline-color: var(--line);
      box-shadow: 0 0 0 3px rgba(111, 213, 255, 0.08);
    }

    .select-trigger::after {
      content: "v";
      color: var(--cyan);
      font-size: 0.84rem;
      flex-shrink: 0;
    }

    .select-menu {
      position: absolute;
      top: calc(100% + 0.45rem);
      left: 0;
      right: 0;
      z-index: 20;
      padding: 0.4rem;
      border-radius: 12px;
      background: linear-gradient(180deg, rgba(8, 27, 57, 0.98) 0%, rgba(5, 18, 38, 0.98) 100%);
      outline: 1px solid rgba(111, 213, 255, 0.18);
      box-shadow: 0 12px 30px rgba(0, 0, 0, 0.24);
    }

    .proofs-menu {
      max-height: 14rem;
      overflow: auto;
    }

    .select-option {
      color: var(--text);
      background: rgba(7, 23, 51, 0.42);
      border: 0;
      outline: 1px solid rgba(111, 213, 255, 0.08);
      border-radius: 10px;
      padding: 0.62rem 0.72rem;
      cursor: pointer;
      text-align: left;
      width: 100%;
      display: block;
    }

    .select-menu .select-option + .select-option {
      margin-top: 0.35rem;
    }

    .select-option:hover {
      background: rgba(12, 40, 88, 0.75);
      outline-color: rgba(111, 213, 255, 0.18);
    }

    .select-option.active {
      background: rgba(15, 59, 124, 0.82);
      outline-color: rgba(111, 213, 255, 0.28);
    }

    details {
      padding-top: 0.05rem;
    }

    summary {
      cursor: pointer;
      color: var(--cyan);
      font-weight: 700;
      list-style: none;
    }

    summary::-webkit-details-marker {
      display: none;
    }

    .details-copy {
      margin: 0.55rem 0 0;
      font-size: 0.88rem;
      line-height: 1.5;
    }

    .actions {
      display: flex;
      align-items: center;
      gap: 0.8rem;
      flex-wrap: wrap;
      padding-top: 0.1rem;
    }

    .primary-button {
      padding: 0.75rem 1.05rem;
      border-radius: 999px;
      background: linear-gradient(135deg, #49c6ff 0%, #7fffd4 100%);
      color: #031220;
      font-weight: 700;
      letter-spacing: 0.02em;
      box-shadow: 0 0 12px rgba(73, 198, 255, 0.12);
    }

    .primary-button:hover {
      filter: brightness(1.04);
    }

    .primary-button:disabled {
      cursor: progress;
      opacity: 0.75;
    }

    .status-note {
      max-width: 26rem;
      margin: 0;
      font-size: 0.86rem;
      line-height: 1.45;
    }

    .error {
      display: none;
      margin-top: 1rem;
      padding: 0.75rem 0.85rem;
      color: #ffe0e7;
      background: rgba(255, 140, 171, 0.12);
      outline: 1px solid rgba(255, 140, 171, 0.24);
      border-radius: 12px;
    }

    .result-flow {
      display: grid;
      justify-items: center;
      gap: 0.5rem;
      padding-bottom: 1rem;
      margin-bottom: 1rem;
      border-bottom: 1px solid var(--line-soft);
    }

    .decision-badge-large {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-width: min(100%, 22rem);
      padding: 0.9rem 1.4rem;
      border-radius: 999px;
      font-size: clamp(1.05rem, 2.6vw, 1.55rem);
      font-weight: 800;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: var(--text);
      background: rgba(8, 30, 68, 0.46);
      outline: 1px solid var(--line-soft);
    }

    .decision-badge-large.safe {
      color: #dffff5;
      background: rgba(127, 255, 212, 0.14);
      outline-color: rgba(127, 255, 212, 0.34);
      box-shadow: 0 0 26px rgba(127, 255, 212, 0.12);
    }

    .decision-badge-large.warn {
      color: #fff0c7;
      background: rgba(255, 224, 138, 0.15);
      outline-color: rgba(255, 224, 138, 0.34);
      box-shadow: 0 0 26px rgba(255, 224, 138, 0.12);
    }

    .decision-badge-large.danger {
      color: #ffe2ea;
      background: rgba(255, 140, 171, 0.15);
      outline-color: rgba(255, 140, 171, 0.34);
      box-shadow: 0 0 26px rgba(255, 140, 171, 0.12);
    }

    .decision-badge-large.idle {
      color: var(--muted);
    }

    .decision-path-line {
      margin: 0;
      font-size: 0.94rem;
      text-align: center;
    }

    .decision-path-line span {
      color: var(--text);
      font-weight: 600;
    }

    .explanation-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 0.9rem 1.2rem;
    }

    .explanation-item {
      padding: 0 0 0.75rem;
      border-bottom: 1px solid var(--line-soft);
    }

    .explanation-item span {
      display: block;
      margin-bottom: 0.2rem;
      color: var(--cyan);
      font-size: 0.74rem;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
    }

    .explanation-item p {
      margin: 0;
      font-size: 0.94rem;
      line-height: 1.5;
    }

    @media (max-width: 760px) {
      .app-shell {
        width: min(100%, calc(100% - 1rem));
        padding-top: 0.8rem;
      }

      .field-grid,
      .field-grid.compact,
      .explanation-grid {
        grid-template-columns: 1fr;
      }

      .actions {
        align-items: start;
      }
    }
"""
