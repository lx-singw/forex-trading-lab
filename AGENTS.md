# Project instructions

- Work in this repository for the forex experiment. Do not edit Skilved.
- Read docs/CONTEXT.md and docs/PLAN.md before implementing.
- Current scope is research, historical simulation and demo accounts only.
- Any execution component must reject real and contest accounts by checking
  the actual account type, not a server name. Recheck before order submission.
- Read-only market-data capture may read from the logged-in account of any
  type, including a live account. It must never call order functions, change
  terminal settings or record account identifiers.
- Keep real-money trading unavailable until a strategy shows an edge after
  costs on untouched validation data and the user then approves it
  separately. No live-mode toggle before then.
- No automated trading on any account, including demo. Keep order submission,
  modification and cancellation disabled. Do not deploy or enable trading bots.
  Reconsider demo automation only after the exact strategy version demonstrates
  an edge after costs on untouched chronological validation data and the user
  then explicitly approves that deployment. Evidence alone never enables orders.
  Demo approval cannot authorize real trading. Offline simulated orders and
  separately permitted read-only research remain distinct from broker orders.
- Keep credentials and account identifiers out of code, logs and version control.
- Do not promise a win rate or income; report observed evidence and limitations.
- No martingale or increasing stakes to recover losses.
- Position limits, stop-loss handling, duplicate-order prevention and loss limits
  require meaningful tests. Account for gaps, slippage and restart behavior;
  never describe a stop-loss as a guaranteed maximum loss.
- Use chronological evaluation without future-data leakage; include costs.
- Keep canonical source here. Windows MT5 compilation/runtime artifacts may
  be deployed separately. Never overwrite unrelated EAs or terminal settings.
- Do not install paid services or create broker accounts as part of scaffolding.
- Summarize implementation, verification and remaining limitations clearly.
- After every sprint, review all intended changes, make a descriptive commit and
  push to main. Respect the existing generated-data, report and runtime ignore
  rules when committing; keep credentials and account identifiers out of Git.
