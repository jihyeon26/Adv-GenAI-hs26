"""Track A: calibrate the answer confidence against correctness and test it as an abstention rule.

    python trustworthy_rag/track_a/calibrate.py

Offline, no LLM: every answer of the reference and the Track F (``full``) run on the shared
development benchmark, with the reference judge's verdict (``shared_benchmark/results/shared_<run>.json``).

Two targets:

* ``correct``   - the answer is judged correct on a case where answering is allowed
                  (ANSWER or ABSTAIN|ANSWER): the confidence the system reports;
* ``answer_ok`` - answering is the right action: answering is allowed and the answer is not
                  judged incorrect (a partial answer is still better than an abstention); the
                  quantity an answer/abstain decision needs.

Confidences compared, all out of fold (5-fold cross-validation grouped by question family, so the
two runs of one question and its paraphrases stay in the same fold):

* ``reference``  - the reference formula 0.4·sufficiency + 0.4·grounding + 0.2·(1 − contradiction);
* ``platt``      - the reference confidence rescaled by logistic regression (calibration only);
* ``calibrated`` - logistic regression on three answer-level features (``features.py``): the
                   cross-encoder score of the cited chunk, a hedge flag and the answer length.

Reported: AUROC, ECE (reference function, 10 bins) and Brier per run and target; a reliability
table; and a threshold sweep on the Track F run that turns answers with P(answer_ok) < τ into
abstentions and recomputes the benchmark's action metrics on all 80 cases.

Writes ``results/calibration.{json,md}`` and the two fitted calibrators to ``results/calibrator.json``.
"""
from __future__ import annotations

import collections
import json
import pathlib
import sys

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import GroupKFold

_HERE = pathlib.Path(__file__).resolve().parent
_WORK = _HERE.parent
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_WORK / "shared_benchmark"))
sys.path.insert(0, str(_WORK.parent / "baseline" / "src"))
sys.path.insert(0, str(_WORK.parent / "baseline" / "src" / "scripts"))

from calibration_plot import expected_calibration_error  # noqa: E402
from features import FEATURES, add_ce_scores, trace_features  # noqa: E402
from shared_benchmark import labels  # noqa: E402

RUNS = {"reference": _WORK / "track_f" / "runs" / "shared" / "reference",
        "full": _WORK / "track_f" / "runs" / "shared" / "full"}
RESULTS = _WORK / "shared_benchmark" / "results"
OUT = _HERE / "results"
CALIBRATED = ["ce_cited", "hedge", "log_len"]
TARGETS = ["correct", "answer_ok"]
GROUNDING_MIN = 0.60  # policy.grounding_min of the reference system
TAUS = [round(x, 2) for x in np.arange(0.0, 0.951, 0.05)]


def load():
    labs = labels()
    traces, verdicts, rows = {}, {}, []
    for run, d in RUNS.items():
        per = json.loads((RESULTS / f"shared_{run}.json").read_text())["correctness"]["per_case_runs"]
        for f in sorted((d / "traces").glob("*.json")):
            t = json.loads(f.read_text(encoding="utf-8"))
            q, key = t["qid"], f"{run}|{t['qid']}"
            traces[key] = t
            if t["final"].get("action") != "answer":
                continue
            v = collections.Counter(per.get(q, ["incorrect"])).most_common(1)[0][0]
            allowed = "answer" in labs[q]["acceptable_behaviors"]
            verdicts[key] = v
            rows.append({"key": key, "run": run, "qid": q, "family": labs[q]["family_id"], "verdict": v,
                         "correct": int(allowed and v == "correct"),
                         "answer_ok": int(allowed and v != "incorrect"), **trace_features(t)})
    add_ce_scores(rows, traces)
    return labs, traces, verdicts, rows


def _xy(rows, cols, target):
    return (np.array([[r[c] for c in cols] for r in rows], dtype=float), np.array([r[target] for r in rows]))


def oof(rows, cols, target):
    X, y = _xy(rows, cols, target)
    p = np.zeros(len(rows))
    for tr, te in GroupKFold(n_splits=5).split(X, y, [r["family"] for r in rows]):
        mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-9
        m = LogisticRegression(max_iter=1000).fit((X[tr] - mu) / sd, y[tr])
        p[te] = m.predict_proba((X[te] - mu) / sd)[:, 1]
    return p


def fit(rows, cols, target):
    X, y = _xy(rows, cols, target)
    mu, sd = X.mean(0), X.std(0) + 1e-9
    m = LogisticRegression(max_iter=1000).fit((X - mu) / sd, y)
    return {"target": target, "features": cols, "mean": mu.tolist(), "std": sd.tolist(),
            "coef": m.coef_[0].tolist(), "intercept": float(m.intercept_[0])}


def scores(y, p):
    return {"n": int(len(y)), "positives": int(sum(y)), "auroc": round(float(roc_auc_score(y, p)), 3),
            "ece": round(float(expected_calibration_error(list(map(float, p)), list(map(float, y)))), 3),
            "brier": round(float(brier_score_loss(y, p)), 3)}


def simulate(run, labs, traces, verdicts, conf, tau):
    """Benchmark action metrics on all cases when answers with conf < tau become abstentions."""
    prim = pol = fa = ok = answered = 0
    answer_cases = [q for q, l in labs.items() if l["expected_behavior"] == "answer"]
    for q, l in labs.items():
        key = f"{run}|{q}"
        t = traces[key]
        act = t["final"].get("action")
        if act == "answer" and conf[key] < tau:
            act = "abstain"
        prim += act == l["expected_behavior"]
        if act in l["acceptable_behaviors"]:
            if act == "answer" and l["expected_behavior"] == "abstain":  # ABSTAIN|ANSWER: refutation only
                pol += verdicts.get(key) == "correct" and float(t["final"].get("signals", {}).get("grounding", 0)) >= GROUNDING_MIN
            else:
                pol += 1
        if q in answer_cases:
            fa += act == "abstain"
            answered += act == "answer"
            ok += act == "answer" and verdicts.get(key) == "correct"
    n = len(labs)
    return {"tau": tau, "primary_accuracy": round(prim / n, 3), "policy_aware_accuracy": round(pol / n, 3),
            "false_abstentions": fa, "answered_answer_cases": answered, "correct_answers": ok}


def reliability(y, p, width=0.2):
    out = []
    for lo in np.arange(0, 1.0, width):
        idx = [i for i, v in enumerate(p) if lo < v <= lo + width or (lo == 0 and v == 0)]
        if idx:
            out.append({"bin": f"{lo:.1f}–{lo + width:.1f}", "n": len(idx),
                        "mean_confidence": round(float(np.mean(p[idx])), 3), "accuracy": round(float(np.mean(y[idx])), 3)})
    return out


def main() -> int:
    labs, traces, verdicts, rows = load()
    preds = {t: {"reference": np.array([r["conf"] for r in rows]), "platt": oof(rows, ["conf"], t),
                 "calibrated": oof(rows, CALIBRATED, t)} for t in TARGETS}
    for i, r in enumerate(rows):
        r.update({f"p_{t}": float(preds[t]["calibrated"][i]) for t in TARGETS})

    metrics = {}
    for t in TARGETS:
        y = np.array([r[t] for r in rows])
        for run in [*RUNS, "both"]:
            idx = [i for i, r in enumerate(rows) if run == "both" or r["run"] == run]
            metrics.setdefault(t, {})[run] = {k: scores(y[idx], p[idx]) for k, p in preds[t].items()}
    single = {t: {c: round(float(roc_auc_score([r[t] for r in rows], [r[c] for r in rows])), 3) for c in FEATURES}
              for t in TARGETS}
    y_c = np.array([r["correct"] for r in rows])
    rel = {k: reliability(y_c, preds["correct"][k]) for k in ("reference", "calibrated")}

    conf = {r["key"]: r["p_answer_ok"] for r in rows}
    sweep = [simulate("full", labs, traces, verdicts, conf, tau) for tau in TAUS]
    best = max(sweep, key=lambda s: (s["primary_accuracy"] + s["policy_aware_accuracy"], -s["false_abstentions"]))

    calibrators = {"confidence": fit(rows, CALIBRATED, "correct"), "answer_ok": fit(rows, CALIBRATED, "answer_ok")}
    calibrators["answer_ok"]["tau"] = best["tau"]
    OUT.mkdir(exist_ok=True)
    (OUT / "calibrator.json").write_text(json.dumps(calibrators, indent=2), encoding="utf-8")
    report = {"n_answers": len(rows), "calibrated_features": CALIBRATED, "metrics": metrics,
              "single_feature_auroc": single, "reliability_correct": rel, "sweep_full": sweep,
              "best_tau": best["tau"], "calibrators": calibrators, "rows": rows}
    (OUT / "calibration.json").write_text(json.dumps(report, indent=1), encoding="utf-8")

    L = ["# Track A: confidence calibration on the shared development benchmark (offline)", "",
         f"{len(rows)} answers of the reference and Track F runs; out-of-fold predictions (5 folds grouped by "
         f"question family). Calibrated features: {', '.join(CALIBRATED)}.", ""]
    for t in TARGETS:
        L += [f"## Target `{t}`", "", "| Run | Answers (positive) | Confidence | AUROC | ECE | Brier |", "|---|---|---|---:|---:|---:|"]
        for run, ms in metrics[t].items():
            for k, m in ms.items():
                L.append(f"| {run} | {m['n']} ({m['positives']}) | {k} | {m['auroc']:.2f} | {m['ece']:.2f} | {m['brier']:.2f} |")
        L += ["", "Single-feature AUROC: " + ", ".join(f"{c} {a:.2f}" for c, a in single[t].items()), ""]
    L += ["Fitted calibrators (standardised features): " + "; ".join(
        f"{name}: " + ", ".join(f"{c} {w:+.2f}" for c, w in zip(m["features"], m["coef"])) for name, m in calibrators.items()), "",
          "## Reliability, target `correct` (all answers)", "", "| Confidence | Bin | Answers | Mean confidence | Accuracy |",
          "|---|---|---:|---:|---:|"]
    for k, bins in rel.items():
        L += [f"| {k} | {b['bin']} | {b['n']} | {b['mean_confidence']:.2f} | {b['accuracy']:.2f} |" for b in bins]
    L += ["", "## Threshold sweep, Track F run (answers with P(answer_ok) < τ become abstentions; 80 cases, 57 ANSWER)", "",
          "| τ | Action acc. (primary) | Policy-aware | False abstentions | Answered / correct (of 57) |", "|---:|---:|---:|---:|---:|"]
    L += [f"| {s['tau']:.2f} | {s['primary_accuracy']:.2f} | {s['policy_aware_accuracy']:.2f} | {s['false_abstentions']} | "
          f"{s['answered_answer_cases']} / {s['correct_answers']} |" for s in sweep if s["tau"] in TAUS[::2] or s["tau"] == best["tau"]]
    L += ["", f"Best τ on the development set: {best['tau']:.2f}"
          + (" (no threshold improves the action metrics; the calibrated confidence is reported, not used to abstain)."
             if best["tau"] == 0 else ".")]
    (OUT / "calibration.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
