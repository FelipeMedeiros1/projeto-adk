# QA Agent repository instructions

Reduce command-output volume with the repository-local QA RTK wrapper when
running noninteractive commands with repetitive output (especially test runs).

- From repository root: `python roteiros/qa_rtk.py --stats -- <command> <args>`.
- Use the safe default or `--raw` when exact text is needed. The wrapper preserves
  stderr and the complete stdout on failed commands; never hide failures or skip tests.
- Use `--profile diff-summary` only for an initial inventory of a standard
  `git diff`. It omits patch bodies explicitly; inspect the full diff (`--raw`)
  before changing code, assessing test impact, reviewing or approving changes.
- Do not save raw logs containing credentials or client data. Raw persistence
  is opt-in and local; do not commit logs.
- Byte savings are not measured model-token savings. Do not invent token or cost metrics.
- This wrapper does not change CI test coverage, command exit status or approval requirements.
