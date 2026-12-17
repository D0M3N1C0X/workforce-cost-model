"""The Eurostat side of the model: the JSON-stat reader, the pinned snapshots, and checks that use no future data."""
import json

import pytest

import config as C
import public_data as P


def test_reader_unpacks_a_hand_made_cube(tmp_path, monkeypatch):
    cube = {"id": ["geo", "time"], "size": [2, 3],
            "dimension": {"geo": {"category": {"index": {"IT": 0, "PL": 1}}},
                          "time": {"category": {"index": {"2023": 0, "2024": 1, "2025": 2}}}},
            "value": {"0": 1.0, "2": 3.0, "4": 5.0}, "status": {"5": "p"}}
    (tmp_path / "toy.json").write_text(json.dumps(cube), encoding="utf-8")
    monkeypatch.setattr(C, "EUROSTAT", tmp_path)
    assert P.read("toy") == {("IT", "2023"): 1.0, ("IT", "2025"): 3.0, ("PL", "2024"): 5.0}
    assert P.flags("toy") == {("PL", "2025"): "p"}


def test_snapshots_match_their_pinned_checksums():
    P.verify()


def test_a_changed_snapshot_is_refused(tmp_path, monkeypatch):
    for name in C.PUBLIC_SHA256:
        (tmp_path / f"{name}.json").write_bytes((C.EUROSTAT / f"{name}.json").read_bytes())
    (tmp_path / "lc_lci_lev.json").write_bytes(b"{}")
    monkeypatch.setattr(C, "EUROSTAT", tmp_path)
    with pytest.raises(SystemExit):
        P.verify()


def test_misses_use_only_the_quarters_around_each_origin():
    s = {f"{y}-Q{q}": 0.0 for y in range(2000, 2004) for q in range(1, 5)}
    s["2003-Q1"] = 8.0                             # a jump: only origins whose next four quarters hold it miss
    m = P.misses(s)
    assert min(m) == P.BACKTEST_FROM
    hit = {q for q, v in m.items() if v}
    assert hit == {"2002-Q1", "2002-Q2", "2002-Q3", "2002-Q4"}
    assert all(v == pytest.approx(2.0) for q, v in m.items() if q in hit)


def test_the_model_never_charges_more_on_costs_than_eurostat_measures():
    oc = P.oncosts(P.company_snapshot())
    assert (oc["model"] <= oc["model_uncapped"]).all()
    assert (oc["model_uncapped"] < oc["eurostat"]).all()


def test_the_joint_range_holds_the_cost_of_matching_the_market():
    out = P.run()
    j = out["joint"]
    assert j["low"] < j["to_market"] < j["high"]
    assert j["best_cost"] <= j["low"] and j["high"] <= j["worst_cost"]
    assert j["to_market"] == pytest.approx(out["pay"]["to_market"].sum())
    assert j["n"] == len(P.misses(P.wage_growth("IT")))
