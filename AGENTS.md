# Agent rules

- Run `python3 scripts/gate.py` before you commit. It needs no network.
- Do not edit PDFs under `docs/` by hand. If a document changes, update its sha256, page count and licence fields in `manifest.json`, and keep the same chunk ids in `chunks.jsonl` and `questions.jsonl`.
- Keep every question linked to a gold chunk id that exists in `chunks.jsonl`, with its ground-truth sentence.
- Do not remove a question or a use case to raise a score. Report weak spots as they are.
- Only add a document whose licence or public-domain basis allows redistribution. If not, leave the entry marked `not_redistributed` with the link instead.
- `scripts/fetch_full.py` respects polite user agents and rate limits. Do not remove them.
- Update `CHANGELOG.md` under Unreleased for visible changes.

## Going-forward rules (public repos)

- Small commits over time; one concern per commit.
- Avoid same-day multi-repo bursts when possible.
- Every public number needs a reproducible command in the repo.
- No personal data in public repos; run the gate check before commit.
- README first screen has what it is, a quickstart, and the honest limits link.
