# Verovo 2.2.0

## Highlights

- **Unified 8-Group CLI Grammar (`verovo --help`)**: Consolidates `verovo` healthcheck and `verovo-ledger` commands into 8 clear domain groups (`check`, `ledger`, `cpao`, `proof`, `bench`, `optimize`, `serve`, `demo`/`dev`) while keeping bare `verovo` defaulting to the 30-second local checkup and maintaining 100% compatibility with all legacy flat commands and `verovo-ledger`.
- **Independent Buyer Period Eligibility Recalculation**: Adds deterministic buyer-side period eligibility replay in `buyer-ledger` (`period_recalculation.py` / `period_cli.py`) so revised invoices, credits, and refunds can be independently recalculated without trusting supplier summaries.
- **3+1 Portfolio & Skill Alignment**: Syncs `SKILL.md` and documentation with OVO Lab's unified `3+1` architecture and `ovo.proof/1` Proof Bundle verification surface.
