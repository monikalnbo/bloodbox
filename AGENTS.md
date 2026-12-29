# bloodbox — agent guide

Planning/interface phase. No runtime implementation yet; implemented() is false everywhere.
- Seven DDD layers, 10+ modules each, dependencies inward only (scripts/check_layers.py).
- Self-developed runtime; only kernel mechanisms borrowed. bwrap is a temporary validation backend, labelled as such, to be removed.
- Logging/error format: docs/logging-and-errors.md is normative.
- No || true / continue-on-error in workflows. Errors are classified, never downgraded.
- License APACHENC-1.0 source-available.
