"""Shipped baseline checks (Task 1.6), parameterized by round."""
import json
import os
import pathlib
import re
import subprocess
import sys

import pytest

from engine import baseline, leakcheck, stats
from engine.paths import assert_portable
from engine.registry import entries, load_registry, validate

ROOT = pathlib.Path(__file__).resolve().parents[1]
ROUNDS = baseline.rounds(ROOT)
NINE = ["ai-dlc", "agile-v", "bmad", "addyosmani", "superpowers", "kiro", "mattpocock", "spec-kit", "openspec"]
ADDITIONAL = ["hve-core"]          # scored additional references (benchmark: false), outside verdicts
ALL = NINE + ADDITIONAL

A1 = {  # Appendix A.1: reconciled vectors, recorded U, scorers
    "ai-dlc": ([2, 4, 3, 5, 4, 4, 3, 4, 3, 3, 2, 3, 5, 3, 2, 3], 3.1, ["S-B", "S-C"]),
    "agile-v": ([3, 2, 3, 5, 4, 4, 3, 2, 3, 4, 3, 2, 4, 4, 5, 2], 3.6, ["S-B", "S-D"]),
    "bmad": ([5, 4, 3, 4, 4, 4, 3, 3, 3, 3, 2, 2, 4, 3, 2, 3], 2.7, ["S-A", "S-D"]),
    "addyosmani": ([2, 3, 5, 3, 3, 2, 2, 2, 2, 2, 3, 3, 5, 3, 4, 0], 2.9, ["S-A", "S-C"]),
    "superpowers": ([2, 2, 4, 4, 4, 4, 2, 3, 2, 2, 1, 0, 5, 2, 4, 2], 2.3, ["S-A", "S-C"]),
    "kiro": ([4, 2, 2, 2, 2, 2, 3, 2, 2, 2, 2, 1, 3, 3, 2, 2], 2.7, ["S-B", "S-D"]),
    "mattpocock": ([2, 2, 3, 2, 2, 2, 2, 2, 2, 2, 1, 1, 4, 3, 3, 2], 2.8, ["S-A", "S-D"]),
    "spec-kit": ([4, 3, 2, 2, 1, 2, 2, 2, 2, 2, 2, 1, 3, 2, 5, 0], 2.6, ["S-B", "S-C"]),
    "openspec": ([3, 4, 3, 2, 2, 2, 2, 0, 1, 2, 1, 1, 2, 2, 2, 0], 2.6, ["S-B", "S-D"]),
}
A3_L4 = {"ai-dlc": 57, "agile-v": 48, "bmad": 53, "addyosmani": 51, "superpowers": 40, "kiro": 33,
         "mattpocock": 35, "spec-kit": 33, "openspec": 27}
A3_L3 = {"ai-dlc": "A3", "agile-v": "A3", "bmad": "A2", "addyosmani": "A2", "superpowers": "A3", "kiro": "A3",
         "mattpocock": "A3", "spec-kit": "A2", "openspec": "A1"}
A3_L2 = {"ai-dlc": 69.8, "agile-v": 73.2, "bmad": 68.4, "addyosmani": 59.0, "superpowers": 56.0, "kiro": 45.4,
         "mattpocock": 45.4, "spec-kit": 45.0, "openspec": 38.8}

pytestmark = pytest.mark.skipif(not ROUNDS, reason="no baseline round present")


def rd(r):
    return baseline.round_dir(ROOT, r)


def load(r, rel):
    return json.loads((rd(r) / rel).read_text(encoding="utf-8"))


def json_files(r):
    return sorted(rd(r).rglob("*.json"))


def test_current_round_exists():
    assert baseline.current_round(ROOT) in ROUNDS


@pytest.mark.parametrize("r", ROUNDS)
def test_nine_slugs(r):
    assert sorted(load(r, "l1.json")) == sorted(ALL)
    assert sorted(p.stem for p in (rd(r) / "lenses").glob("*.json")) == sorted(ALL)
    assert sorted(p.stem for p in (rd(r) / "audits").glob("*.json")) == sorted(ALL)
    assert sorted(p.name for p in (rd(r) / "scorecards").iterdir()) == sorted(ALL)
    reg = {e["slug"]: e for e in entries(load_registry(ROOT))}
    assert sorted(s for s in load(r, "l1.json") if reg[s]["benchmark"]) == sorted(NINE)
    assert all(reg[s]["benchmark"] is False and reg[s]["status"] == "scored" for s in ADDITIONAL)


@pytest.mark.parametrize("r", ROUNDS)
def test_l1_vectors_and_u(r):
    l1 = load(r, "l1.json")
    for slug, (vec, u, scorers) in A1.items():
        assert l1[slug]["scores"] == vec, slug
        assert l1[slug]["U_recorded"] == u, slug
        assert l1[slug]["scorers"] == scorers, slug
        assert len(l1[slug]["u"]) == 16 and len(l1[slug]["pairs"]) == 16


@pytest.mark.parametrize("r", ROUNDS)
def test_pairs_match_scorecards(r):
    l1 = load(r, "l1.json")
    for slug in ALL:
        a, b = (load(r, f"scorecards/{slug}/{s}.json") for s in l1[slug]["scorers"])
        assert l1[slug]["pairs"] == [[a["scores"][f"C{i}"]["s"], b["scores"][f"C{i}"]["s"]] for i in range(1, 17)]
        for card in (a, b):
            for cell in card["scores"].values():
                assert set(cell) == {"s", "conf", "ev"}   # cites and first_unmet are dropped


@pytest.mark.parametrize("r", ROUNDS)
def test_alpha_over_pairs(r):
    l1 = load(r, "l1.json")
    pairs = [tuple(p) for slug in NINE for p in l1[slug]["pairs"]]
    assert len(pairs) == 144
    assert abs(stats.alpha_ordinal(pairs) - 0.857) < 5e-4


@pytest.mark.parametrize("r", ROUNDS)
def test_lenses_match_appendix(r):
    from engine.common import CRITERIA, PROFILES
    l1 = load(r, "l1.json")
    for slug in NINE:
        lens = load(r, f"lenses/{slug}.json")
        assert sum(f["v"] for f in lens["L4"].values()) == lens["L4_total"] == A3_L4[slug], slug
        assert len(lens["L4"]) == 34
        assert lens["L3"]["level"] == A3_L3[slug], slug
        l2 = list(l1[slug]["scores"])
        for c, cell in lens["L2"].get("ceiling", {}).items():
            l2[CRITERIA.index(c)] = max(l2[CRITERIA.index(c)], cell["s"])
        assert stats.total(l2, PROFILES["baseline"]) == A3_L2[slug], slug


@pytest.mark.parametrize("r", ROUNDS)
def test_portable_everywhere(r):
    for p in json_files(r):
        assert_portable(json.loads(p.read_text(encoding="utf-8")), p.name)


@pytest.mark.parametrize("r", ROUNDS)
def test_cache_slugs_in_registry(r):
    slugs = {e["slug"] for e in entries(load_registry(ROOT))}
    for p in json_files(r):
        for slug in re.findall(r"cache:([a-z0-9-]+)/", p.read_text(encoding="utf-8")):
            assert slug in slugs, (p.name, slug)


@pytest.mark.parametrize("r", ROUNDS)
def test_analysis_names_are_slugs(r):
    d = rd(r) / "analyses"
    if d.exists():
        for p in d.iterdir():
            assert re.fullmatch(r"[a-z0-9-]+\.md", p.name), p.name


def test_registry_with_files():
    assert validate(load_registry(ROOT), ROOT, check_files=True) == []


def test_baseline_verify_cli():
    r = subprocess.run([sys.executable, "-m", "engine", "baseline", "verify"], cwd=ROOT)
    assert r.returncode == 0


def test_baseline_verify_detects_change(tmp_path):
    import shutil
    shutil.copytree(ROOT / "baseline", tmp_path / "baseline")
    rid = baseline.current_round(tmp_path)
    p = baseline.round_dir(tmp_path, rid) / "l1.json"
    p.write_bytes(p.read_bytes() + b" ")
    r = subprocess.run([sys.executable, "-m", "engine", "baseline", "verify", "--root", str(tmp_path)], cwd=ROOT,
                       capture_output=True)
    assert r.returncode == 4


def _leak(*extra):
    return subprocess.run([sys.executable, "-m", "engine", "leakcheck", "--path", "baseline", "--ci", *extra],
                          cwd=ROOT, capture_output=True, text=True)


def test_leakcheck_baseline_builtins():
    assert _leak().returncode == 0


def test_leakcheck_baseline_owner_denylist(tmp_path):
    deny = ROOT / ".leakcheck" / "denylist.txt"
    if not deny.exists():
        secret = os.environ.get("LEAK_DENYLIST", "")
        if not secret.strip():
            pytest.skip("owner denylist not available (local file or LEAK_DENYLIST)")
        deny = tmp_path / "denylist.txt"
        deny.write_text(secret + "\n", encoding="utf-8")
    assert _leak("--denylist", str(deny)).returncode == 0


@pytest.mark.needs_cache
def test_leakcheck_baseline_ccbysa():
    corpus = leakcheck.default_corpus()
    if corpus is None or not corpus.is_dir():
        pytest.skip("CC BY-SA corpus absent here; the CI leakcheck job enforces it")
    assert _leak("--ccbysa").returncode == 0


# ---------------------------------------------------------------- promote: full write (after Task 2.10)

def _promotable(tmp_path, monkeypatch):
    import shutil
    from engine import state
    from engine.jsonio import read_json, write_json
    monkeypatch.chdir(ROOT)
    monkeypatch.setattr(state, "is_interactive", lambda: True)
    root = tmp_path / "proj"
    shutil.copytree(ROOT / "baseline", root / "baseline")
    shutil.copytree(ROOT / "references", root / "references")
    rid = "20261127-120000-superpowers"
    (root / "CHANGELOG.md").write_text(f"# Changelog\n\n- Refresh superpowers ({rid}).\n")
    state.init(rid, "reference", "superpowers")
    rd = state.run_path(rid)
    rnd = root / "baseline" / "rounds" / "2026-11"
    vec = [3, 2, 4, 4, 4, 4, 2, 3, 2, 2, 1, 0, 5, 2, 4, 2]          # C1 raised from 2 to 3 (synthetic)
    pin = {e["slug"]: e for e in entries(load_registry(ROOT))}["superpowers"]["pin"]
    write_json(rd / "target.json", {"pin": pin})
    write_json(rd / "l1.final.json", {"vector": vec, "r": None, "ra": None, "source": "redteam.final",
                                      "adjudicated": [], "boundary": []})
    shutil.copy(rnd / "lenses" / "superpowers.json", rd / "lenses.final.json")
    shutil.copy(rnd / "audits" / "superpowers.json", rd / "lens-audit.json")
    cells = {f"C{i + 1}": {"scores": {"S1": v, "S2": v + (1 if i == 0 else 0)}, "conf_worst": "M"} for i, v in enumerate(vec)}
    write_json(rd / "reconcile-pre.json", {"instances": ["S1", "S2"], "cells": cells})
    tok = read_json(rnd / "tokens.json")["methods"]["superpowers"]
    write_json(rd / "tokens.json", {"methods": {"superpowers": dict(tok, T1=tok["T1"] + 1)}})
    st = state.load(rid)
    st["status"] = "closed"
    state.save(st)
    return root, rid, vec


def test_promote_writes_pairs_u_audits_tokens_and_derived(tmp_path, monkeypatch):
    from engine.jsonio import read_json
    root, rid, vec = _promotable(tmp_path, monkeypatch)
    old_seed = read_json(root / "baseline/rounds/2026-11/derived/sensitivity.json")["seed"]
    assert baseline.promote(rid, root) == "2026-11"
    d = root / "baseline" / "rounds" / "2026-11"
    row = read_json(d / "l1.json")["superpowers"]
    assert row["scores"] == vec and row["pairs"][0] == [3, 4] and row["pairs"][1] == [2, 2]
    assert row["u"][0] == 0.5 and row["run"] == rid
    assert read_json(d / "tokens.json")["methods"]["superpowers"]["T1"] == 1246
    assert read_json(d / "audits" / "superpowers.json") == read_json(ROOT / "baseline/rounds/2026-11/audits/superpowers.json")
    res = read_json(d / "derived" / "results.json")
    assert res["superpowers"]["L1_scores"] == vec and res["superpowers"]["U"]["baseline"] == row["U_recorded"]
    assert read_json(d / "derived" / "sensitivity.json")["seed"] == old_seed
    assert baseline.verify(root, "2026-11") == ([], baseline.verify(root, "2026-11")[1])
    # the shipped repository round is untouched
    assert baseline.verify(ROOT, "2026-11")[0] == []


def test_promote_refuses_without_lens_audit(tmp_path, monkeypatch):
    root, rid, _ = _promotable(tmp_path, monkeypatch)
    from engine import state
    (state.run_path(rid) / "lens-audit.json").unlink()
    with pytest.raises(baseline.PromoteError) as e:
        baseline.promote(rid, root)
    assert e.value.code == 3


# ---------------------------------------------------------------- additional references (benchmark: false)

HVE = {"scores": [2, 3, 2, 2, 2, 4, 3, 2, 3, 2, 2, 1, 3, 2, 2, 1], "U": 3.2, "scorers": ["R-H1", "R-H2"],
       "L1": {"baseline": 45.4, "equal": 45.0, "startup": 45.4, "regulated": 44.8, "autonomous": 48.8},
       "L2": 51.4, "L3": "A3", "L4_points": 40, "L4_coverage": 59,
       "L5": {"T1": 19809, "T2": 9941, "T3": 57794, "T0": 4363212}, "rank": 6}


def _derived(r, name):
    return load(r, f"derived/{name}.json")


@pytest.mark.parametrize("r", ROUNDS)
def test_hve_core_scored_values(r):
    from engine import consolidate
    row = load(r, "l1.json")["hve-core"]
    assert row["scores"] == HVE["scores"] and row["U_recorded"] == HVE["U"] and row["scorers"] == HVE["scorers"]
    assert row["pairs"] == [[s, s] for s in HVE["scores"]]           # the two scorers gave identical vectors
    assert consolidate.totals(row["scores"]) == HVE["L1"]
    assert load(r, "lenses/hve-core.json")["pin"] == load(r, "MANIFEST.json")["pins"]["hve-core"]
    e = _derived(r, "results")["hve-core"]
    assert e["role"] == "reference" and e["benchmark"] is False
    assert e["L1"] == HVE["L1"] and e["U"]["baseline"] == HVE["U"]
    assert e["L2"]["baseline"] == HVE["L2"] and e["L3"] == HVE["L3"]
    assert e["L4_points"] == HVE["L4_points"] and e["L4_coverage"] == HVE["L4_coverage"]
    assert {k: e["L5"][k] for k in HVE["L5"]} == HVE["L5"] and e["L5"]["comparable"]
    rank = {x["slug"]: x["rank"] for x in _derived(r, "ranking")["profiles"]["baseline"]}
    assert rank["hve-core"] == HVE["rank"] and len(rank) == len(ALL)


@pytest.mark.parametrize("r", ROUNDS)
def test_additional_reference_stays_outside_verdicts(r):
    """Medians, best values, S4 and the verdict set (#47) are the same with and without hve-core."""
    import copy
    from engine import consolidate, rank, sensitivity, superiority
    from engine.jsonio import dumps
    full = _derived(r, "results")
    nine = {k: v for k, v in full.items() if k not in ADDITIONAL}
    assert sorted(nine) == sorted(NINE)
    x = copy.deepcopy(full["bmad"])
    x.update(role="target", benchmark=False, name="x", comparison="same-round", reliability={"alpha": 0.9},
             redteam={"completed": True, "open_contests": 0})
    with_x, nine_x = dict(full, x=x), dict(nine, x=x)
    ra, rb = rank.rank(with_x), rank.rank(nine_x)
    for k in ("benchmark_set", "median_refs", "best_refs", "leaders_criterion", "leaders_group"):
        assert ra[k] == rb[k], k
    assert "hve-core" not in ra["benchmark_set"] and ra["weakest_vs_median"]["x"] == rb["weakest_vs_median"]["x"]
    shipped = _derived(r, "ranking")
    assert shipped["median_refs"] == rb["median_refs"] and shipped["best_refs"] == rb["best_refs"]
    va = sensitivity.verdict_set(with_x, "x", 20261127, 500)
    vb = sensitivity.verdict_set(nine_x, "x", 20261127, 500)
    assert dumps(va) == dumps(vb) and "hve-core" not in va["members"]
    sa = {"verdict_set": {"x": va}}
    sb = {"verdict_set": {"x": vb}}
    assert superiority.evaluate(with_x, ra, sa, "x") == superiority.evaluate(nine_x, rb, sb, "x")
    refs = dict(superiority.verdict_refs(full), **{"hve-core": {"s": full["hve-core"]["L1_scores"], "U": full["hve-core"]["U"]}})
    assert superiority.evaluate(with_x, ra, sa, "x", refs=refs)["verdict"] == "none"
    # the nine benchmark entries of results.json are what consolidate gives without the additional reference
    assert {k: full[k] for k in NINE} == consolidate.reference_entries(ROOT, r, include=NINE)
