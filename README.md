# identity_recovery

Identity-aware recovery engine for account verification, scoring, policy gating, strategy ranking, and recovery-plan generation.

## Layout

```text
identity_recovery/
|-- identity/
|   |-- jagex_profile.py
|   |-- policy.py
|   `-- risk_scoring.py
|-- contract.py
|-- decision.py
|-- explanation.py
|-- recovery/
|   |-- recovery_engine.py
|   |-- recovery_plan_builder.py
|   |-- recovery_strategies.py
|   `-- strategy_ranker.py
|-- audit/
|   `-- audit_log.py
`-- cli/
    |-- run_recovery.py
    `-- run_recovery_engine.py
```

## Execution Order

1. Build structured identity state from CLI or API input.
2. Compute `RiskContext` in the scoring layer.
3. Compute `RecoveryDecisionPolicy` in the policy layer.
4. If policy blocks automation, return manual-review or cooldown guidance immediately.
5. If policy allows automation, rank strategies deterministically.
6. Select the top-ranked strategy deterministically.
7. Return a canonical `final_decision`, `explanation`, and `ranking_status` contract.

## Stable Contract

The API surface is frozen in code through `identity_recovery.contract`.

- `final_decision` always uses `status`, `path`, `ranking_attempted`, and `requires_manual_action`.
- `explanation` always uses `risk_summary`, `ownership_summary`, `decision_summary`, and `next_required_action`.
- `ranking_status` always uses `status`, `attempted`, `candidate_limit`, `ranked_candidates_total`, `selected_strategy`, and `candidates`.
- `risk_context` is normalized to a stable field order whenever it is present.

## Regression Suite

Run the frozen regression suite with:

```powershell
python -m unittest discover -s tests -v
```

The suite locks representative outputs in code and covers edge cases including missing `creation_year`, negative values, empty factors, unknown issue types, `top_n` greater than the candidate pool, and `top_n=0`.

## CLI

```powershell
python -m identity_recovery.cli.run_recovery demo-account --issue account_unlock --factor email_access --top-n 3
```

## Web Interface

The repository now includes a thin FastAPI boundary that preserves the engine path:

```text
Browser
  -> FastAPI app
  -> Pydantic validation
  -> process_recovery_request()
  -> frozen engine contract
  -> UI renders final_decision + explanation
```

Run it with:

```powershell
python -m pip install -e .
run-recovery-web --host 127.0.0.1 --port 8000
```

The web layer does not introduce alternate policy logic or persistence. It validates request input, forwards the request into the existing engine, and renders the returned contract from `/api/recovery`.
