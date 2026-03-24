SCRIPT = """
    const form = document.getElementById("recovery-form");
    const submitButton = document.getElementById("submit-button");
    const errorMessage = document.getElementById("error-message");
    const decisionBadge = document.getElementById("decision-badge");
    const proofsSummaryText = document.getElementById("proofs-summary-text");

    const issueSelect = document.getElementById("issue-select");
    const issueInput = document.getElementById("issue_type");
    const issueDescription = document.getElementById("issue_description");
    const issueTrigger = document.getElementById("issue-trigger");
    const issueMenu = document.getElementById("issue-menu");
    const issueOptions = Array.from(document.querySelectorAll(".issue-option"));

    const proofsSelect = document.getElementById("proofs-select");
    const proofsTrigger = document.getElementById("proofs-trigger");
    const proofsMenu = document.getElementById("proofs-menu");
    const proofOptions = Array.from(document.querySelectorAll(".proof-option"));
    const selectedProofs = new Set();

    const statusLabels = {
      AUTO_RECOVERY_ALLOWED: "Auto Recovery Allowed",
      STEP_UP_REQUIRED: "Step-up Verification Required",
      COOLDOWN_REQUIRED: "Cooldown Required",
      MANUAL_REVIEW_RECOMMENDED: "Manual Review Recommended",
      MANUAL_REVIEW_REQUIRED: "Manual Review Required",
      DENY: "Recovery Denied"
    };

    const pathLabels = {
      automated_recovery: "Automated recovery",
      step_up_verification: "Step-up verification",
      cooldown: "Cooldown",
      manual_review: "Manual review",
      deny: "Deny"
    };

    function prettyCode(value, mapping) {
      return mapping[value] || String(value || "").replace(/_/g, " ");
    }

    function openMenu(selectElement, triggerElement, menuElement) {
      selectElement.classList.add("is-open");
      triggerElement.setAttribute("aria-expanded", "true");
      menuElement.hidden = false;
    }

    function closeMenu(selectElement, triggerElement, menuElement) {
      selectElement.classList.remove("is-open");
      triggerElement.setAttribute("aria-expanded", "false");
      menuElement.hidden = true;
    }

    function closeAllMenus() {
      closeMenu(issueSelect, issueTrigger, issueMenu);
      closeMenu(proofsSelect, proofsTrigger, proofsMenu);
    }

    function toggleMenu(selectElement, triggerElement, menuElement) {
      const isOpen = !menuElement.hidden;
      closeAllMenus();
      if (!isOpen) {
        openMenu(selectElement, triggerElement, menuElement);
      }
    }

    function collectFactors() {
      return Array.from(selectedProofs);
    }

    function setIssue(value, label) {
      issueInput.value = value;
      issueTrigger.childNodes[0].nodeValue = label;
      issueOptions.forEach((option) => {
        option.classList.toggle("active", option.dataset.value === value);
      });
    }

    function updateProofSummary() {
      const selected = proofOptions
        .filter((option) => selectedProofs.has(option.dataset.value))
        .map((option) => option.dataset.label || option.dataset.value);

      if (!selected.length) {
        proofsSummaryText.textContent = "Select recovery proofs";
        return;
      }

      if (selected.length <= 2) {
        proofsSummaryText.textContent = selected.join(", ");
      } else {
        proofsSummaryText.textContent = selected[0] + ", " + selected[1] + " +" + (selected.length - 2) + " more";
      }
    }

    function setProofSelection(values) {
      selectedProofs.clear();
      values.forEach((value) => selectedProofs.add(value));
      proofOptions.forEach((option) => {
        option.classList.toggle("active", selectedProofs.has(option.dataset.value));
      });
      updateProofSummary();
    }

    function toggleProof(value) {
      if (selectedProofs.has(value)) {
        selectedProofs.delete(value);
      } else {
        selectedProofs.add(value);
      }
      proofOptions.forEach((option) => {
        option.classList.toggle("active", selectedProofs.has(option.dataset.value));
      });
      updateProofSummary();
    }

    function setBadge(status) {
      decisionBadge.textContent = status ? prettyCode(status, statusLabels) : "Awaiting Input";
      decisionBadge.className = "decision-badge-large";
      if (!status) {
        decisionBadge.classList.add("idle");
        return;
      }
      if (status === "AUTO_RECOVERY_ALLOWED") {
        decisionBadge.classList.add("safe");
        return;
      }
      if (status === "STEP_UP_REQUIRED" || status === "COOLDOWN_REQUIRED" || status === "MANUAL_REVIEW_RECOMMENDED") {
        decisionBadge.classList.add("warn");
        return;
      }
      decisionBadge.classList.add("danger");
    }

    function renderResult(result) {
      const decision = result.final_decision;
      const explanation = result.explanation;

      setBadge(decision.status);
      document.getElementById("decision-path").textContent = prettyCode(decision.path, pathLabels);
      document.getElementById("risk-summary").textContent = explanation.risk_summary;
      document.getElementById("ownership-summary").textContent = explanation.ownership_summary;
      document.getElementById("decision-summary").textContent = explanation.decision_summary;
      document.getElementById("next-action").textContent = explanation.next_required_action;
      errorMessage.style.display = "none";
    }

    function showError(message) {
      errorMessage.textContent = message;
      errorMessage.style.display = "block";
    }

    issueTrigger.addEventListener("click", () => toggleMenu(issueSelect, issueTrigger, issueMenu));
    proofsTrigger.addEventListener("click", () => toggleMenu(proofsSelect, proofsTrigger, proofsMenu));

    issueOptions.forEach((option) => {
      option.addEventListener("click", () => {
        setIssue(option.dataset.value, option.textContent.trim());
        closeMenu(issueSelect, issueTrigger, issueMenu);
      });
    });

    proofOptions.forEach((option) => {
      option.addEventListener("click", () => {
        toggleProof(option.dataset.value);
      });
    });

    document.addEventListener("click", (event) => {
      if (!issueSelect.contains(event.target)) {
        closeMenu(issueSelect, issueTrigger, issueMenu);
      }
      if (!proofsSelect.contains(event.target)) {
        closeMenu(proofsSelect, proofsTrigger, proofsMenu);
      }
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") {
        closeAllMenus();
      }
    });

    setBadge(null);
    setIssue("account_unlock", "Unlock my account");
    setProofSelection([]);

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      submitButton.disabled = true;
      errorMessage.style.display = "none";

      try {
        const payload = {
          account_id: document.getElementById("account_id").value.trim(),
          issue_type: issueInput.value,
          available_factors: collectFactors(),
          issue_description: issueDescription.value.trim()
        };

        const response = await fetch("/api/recovery", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload)
        });

        const body = await response.json();
        if (!response.ok) {
          const detail = body.detail ? JSON.stringify(body.detail) : "Request failed.";
          showError(detail);
          return;
        }

        renderResult(body);
      } catch (error) {
        showError(error instanceof Error ? error.message : "Unexpected client error.");
      } finally {
        submitButton.disabled = false;
      }
    });
"""
