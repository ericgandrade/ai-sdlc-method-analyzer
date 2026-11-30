# Changelog

All notable changes to this project are recorded here. The version authority is `.claude-plugin/plugin.json`.

## [Unreleased]

### Added
- Microsoft HVE Core (`hve-core`, MIT) as a scored **additional reference** (`benchmark: false`) at `5e9d0dbb195cdbf4390c1d2d879756145f547d64` (plugin 3.2.2, reference host GitHub Copilot, default route the RPI Agent). L1 45.4 ± 3.2 (equal 45.0, startup 45.4, regulated 44.8, autonomous 48.8), rank 6 of the 10 scored public methods; L2 51.4, L3 A3, L4 40/68; T1 19,809, T2 9,941, T3 57,794, T0 4,363,212. Two scorers gave identical vectors (calibration on addyosmani 55.4 and 53.8 against 57.6; α 0.967 over the 32 target and calibration cells, 1.0 on the target alone). It is ranked and profiled but excluded from verdicts, medians, best values and S4.
- Baseline round `2026-11`: `lenses/hve-core.json`, `audits/hve-core.json`, `scorecards/hve-core/`, the `l1.json` and `tokens.json` rows, recomputed `derived/` and `MANIFEST.json`. No reference run of this pipeline exists for HVE Core, so the files were written in the shape `engine baseline promote` writes and validated with the schemas; the token row was recomputed by `engine tokens --baseline` at the pin and every cited path exists there.
- Tests: the scored values of hve-core, and a check that adding it leaves the benchmark medians, best values, leaders, the verdict set (#47) and superiority unchanged.

### Changed
- `README.md`, `THIRD_PARTY_NOTICES.md` and the sample report `docs/report/` list HVE Core in its additional-reference role. The display sensitivity now covers the ten scored references; verdicts still use the nine benchmarks plus the target.

## [0.1.0] - 2026-11-27

Reproduction (A2) for 0.1: pending. Verdicts are unavailable for version 0.1 until the reproduction check is run; all comparisons are cross-round.

### Added
- Repository skeleton: plugin manifest, marketplace file, project settings, pinned development and tokenizer requirements.
- Engine CLI skeleton, methodology constants and the CI matrix.
- Leak gate: `engine leakcheck` (denylist, built-in patterns, CC BY-SA detectors, git-history and pre-push modes), `engine hooks install`, `.githooks/pre-push`, and a CI leak job.
- Frozen methodology v1.0, evaluator v1.0 and rubric v2.0 (Portuguese original) with `methodology/FREEZE.md` and `engine verify-freeze`.
- English translation of rubric v2.0 (non-normative), reviewed section by section by a second reviewer.
- Rulings v1 (common yardstick) and protocol v1 (process addenda, interpretations I-1 and I-2), frozen at creation.
- Reference registry (`references/registry.yaml`: 9 benchmarks, 2 additional references, 3 variants), strict mini-YAML parser and `engine validate registry`.
- Reference baseline round `2026-11` for the 9 benchmark methods: reconciled L1 vectors with scorer pairs, scorecard machine blocks, post-audit lenses, lens audits and uniform-ruler divergences, with `MANIFEST.json` and `engine baseline verify`. Analyses, tokens and derived results follow (see `TODO.md`).
- `engine/stats.py` (plan §7.3) and `engine/paths.assert_portable`.
- Phase 2 engine, part 1: `paths` (portable `cache:`/`target:`/`run:`/`docs:` resolution, `$AMA_HOME` outside the project, the shared resolver in `hooks/amahome.py`), `validate` with 13 JSON schemas, the full `stats` golden suite, `state` (stages per mode, gates and bounded retry, guard marker, engine-owned logs, TTY-only privileged commands, `baseline promote`, adjudication request/import), `fetch`, `intake`/`isolate`/`inventory`/`shuffle`/`estimate`, `scorecard`, `reconcile`, `calibration`, `alpha`, `audit-scope`, `apply-audit` and `tokens`.
- Baseline round `2026-11`: `tokens.json` recomputed at the pins (31 of 32 values equal Appendix A.4; the difference is explained in `MANIFEST.json`), and the citation check of Pre-step A.
- Phase 2 engine, part 2: `consolidate` (results per round, U rule, design-only and documentation-only entries), `rank`, `sensitivity` (methodology samplers, per-target verdict set), `superiority` (strict and literal interpretations), `ranges`, `lineage`, `fitgap`, `leakcheck --run` and `--public`, the no-network test, and the full `baseline promote`.
- Baseline round `2026-11`: `derived/results.json`, `ranking.json` and `sensitivity.json` (seed 20261127), listed in `MANIFEST.json`.
- Phase 3 report engine: `svg` (Harvey balls, ±U band), `themes/neutral.css` with the theme validator and WCAG contrast test, the Markdown converter, the shared report model, `engine report` (HTML and Markdown, `--run`, `--baseline-only`, `--from`), `selfcheck`, and the report-run fixture.
- Golden report files `tests/golden/report.html` and `report.md` generated from `tests/fixtures/report-run/` (`--date 2026-01-01`, neutral theme) and eye-checked at desktop width in light mode by the implementing agent; owner review pending (see `TODO.md`).
- Sample baseline-only report in `docs/report/index.html` and `report.md` (round 2026-11, date-base 2026-11-27), kept in sync by `tests/test_report_sample.py`. Print CSS expands `<details>` and fits wide tables; the golden files were regenerated for it.
- Phase 4 (v0.1): the eight `rules/`, the default-deny PreToolUse guard (`hooks/guard.py`, registered in `.claude/settings.json` and `hooks/hooks.json`, failing closed with exit 2), `engine setup [--check] [--remove]`, 14 agent briefs, the `/analyze` orchestrator skill with the start menu, the `count-tokens` skill, `templates/`, `engine state role`, plugin component paths reusing `.claude/`, and a guarded dry run on the tiny fixture method (`docs/reviews/dry-run.md`).
- Phase 5 (v0.1): `AGENTS.md`, the fallback for non-Claude hosts (menu, stage table, a new session per role, prompt-only guard), with `tests/test_agents_md.py`; contributor rules completed in `CLAUDE.md`.
- Phase 7 (v0.1): `README.md` rewritten for what v0.1 ships (`tests/test_readme.py`), `CITATION.cff`, `THIRD_PARTY_NOTICES.md` and `SECURITY.md` (`tests/test_release_files.py`).
- Version 0.1.0 in `plugin.json`, `pyproject.toml` and this file; `tests/test_skeleton.py` checks the three agree.

### Not in 0.1.0
- The slide deck (`engine slides`), the first real end-to-end scoring runs (Phase 6), the promotion of GSD and Ralph, the release scan, and the live-session checks. They are listed under "v0.2" in `TODO.md`.
