"""Nilai label klaim A3 dan bandingkan dengan status verifier.

Berkas label berisi `claim_uid`, `label` (0/1/2), dan `note`. Berkas meta berisi
`verifier_status`, `slice`, dan `sampling_weight` untuk tiap `claim_uid`.
Status verifier `supported` dianggap prediksi positif pada kedua mode;
`partially_supported` ikut positif pada mode longgar. Kegagalan eksekusi
verifier dikeluarkan dari confusion matrix dan dilaporkan terpisah.

Metrik dua mode:

- ketat: label manusia 2 dianggap klaim didukung, label 0 dan 1 dianggap tidak.
- longgar: label 2 dan 1 dianggap didukung, hanya 0 yang tidak.

Keduanya dihitung biasa dan tertimbang bobot sampling, supaya sampel yang
menimpa kelas minoritas tidak menggeser angka populasi.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any


def load_jsonl(path: str | Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in Path(path).read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]


def _ratio(numerator: float, denominator: float) -> float | None:
    if denominator == 0:
        return None
    return round(numerator / denominator, 4)


def _confusion(rows: list[dict[str, Any]], lenient: bool, weighted: bool) -> dict[str, float]:
    tp = fp = fn = tn = 0.0
    for row in rows:
        status = row["verifier_status"]
        if status == "verification_failed":
            continue
        weight = float(row.get("sampling_weight", 1.0)) if weighted else 1.0
        gold = int(row["label"]) >= 1 if lenient else int(row["label"]) == 2
        predicted = status == "supported" or (lenient and status == "partially_supported")
        if gold and predicted:
            tp += weight
        elif gold and not predicted:
            fn += weight
        elif not gold and predicted:
            fp += weight
        else:
            tn += weight
    precision = _ratio(tp, tp + fp)
    recall = _ratio(tp, tp + fn)
    if precision is None or recall is None:
        f1 = None
    else:
        f1 = _ratio(2 * tp, 2 * tp + fp + fn)
    return {
        "tp": round(tp, 4),
        "fp": round(fp, 4),
        "fn": round(fn, 4),
        "tn": round(tn, 4),
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "accuracy": _ratio(tp + tn, tp + fp + fn + tn),
        "support_rate": _ratio(tp + fp, tp + fp + fn + tn),
        "gold_positive_rate": _ratio(tp + fn, tp + fp + fn + tn),
    }


def evaluate(labels: list[dict[str, Any]], meta: list[dict[str, Any]]) -> dict[str, Any]:
    """Evaluate one independent or adjudicated label set, never pooled annotators."""
    meta_by_uid = {}
    for row in meta:
        uid = row.get("claim_uid")
        if not isinstance(uid, str) or not uid.strip():
            raise ValueError("claim_uid metadata harus string tidak kosong")
        if uid in meta_by_uid:
            raise ValueError(f"claim_uid metadata duplikat: {uid}")
        if row.get("verifier_status") not in (
            "supported", "partially_supported", "unsupported", "verification_failed",
            "unknown", "contradicted",
        ):
            raise ValueError(f"verifier_status metadata tidak valid: {uid}")
        weight = row.get("sampling_weight", 1.0)
        if (isinstance(weight, bool) or not isinstance(weight, (int, float))
                or not math.isfinite(weight) or weight <= 0):
            raise ValueError(f"sampling_weight harus positif dan finite: {uid}")
        meta_by_uid[uid] = row

    rows: list[dict[str, Any]] = []
    seen = set()
    unlabeled = 0
    for row in labels:
        uid = row.get("claim_uid")
        if not isinstance(uid, str) or not uid.strip():
            raise ValueError("claim_uid label harus string tidak kosong")
        if uid in seen:
            raise ValueError(f"claim_uid label duplikat; pisahkan penilai/adjudikasi: {uid}")
        seen.add(uid)
        if uid not in meta_by_uid:
            raise ValueError(f"claim_uid label tidak ada di metadata: {uid}")
        if "label" not in row:
            raise ValueError(f"field label wajib ada (null bila belum dinilai): {uid}")
        label = row["label"]
        if label is None:
            unlabeled += 1
            continue
        if type(label) is not int or label not in {0, 1, 2}:
            raise ValueError(f"label harus integer 0/1/2 atau null: {uid}")
        # Only the human label is input to scoring. Model status, slice and weight
        # always come from coordinator metadata, even if copied into a label file.
        merged = dict(meta_by_uid[uid], label=label)
        merged.setdefault("slice", "unknown")
        merged.setdefault("sampling_weight", 1.0)
        rows.append(merged)

    if not rows:
        raise SystemExit("tidak ada label yang cocok dengan berkas meta")

    slices: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        slices.setdefault(str(row["slice"]), []).append(row)

    failed = [row for row in rows if row["verifier_status"] == "verification_failed"]
    return {
        "items": len(rows),
        "verifier_coverage": {
            "failed": len(failed),
            "scored": len(rows) - len(failed),
            "failure_rate": _ratio(len(failed), len(rows)),
            "weighted_failure_rate": _ratio(
                sum(row["sampling_weight"] for row in failed),
                sum(row["sampling_weight"] for row in rows),
            ),
        },
        "coverage": {
            "expected": len(meta_by_uid),
            "submitted": len(seen),
            "labeled": len(rows),
            "unlabeled": unlabeled,
            "missing": len(meta_by_uid) - len(seen),
            "fraction": _ratio(len(rows), len(meta_by_uid)),
        },
        "strict": _confusion(rows, lenient=False, weighted=False),
        "strict_weighted": _confusion(rows, lenient=False, weighted=True),
        "lenient": _confusion(rows, lenient=True, weighted=False),
        "lenient_weighted": _confusion(rows, lenient=True, weighted=True),
        "per_slice": {
            name: {
                "items": len(group),
                "verification_failed": sum(row["verifier_status"] == "verification_failed" for row in group),
                "strict": _confusion(group, lenient=False, weighted=False),
                "lenient": _confusion(group, lenient=True, weighted=False),
            }
            for name, group in sorted(slices.items())
        },
    }


def _fmt(value: float | None) -> str:
    if value is None:
        return "-"
    return f"{value:.4f}"


def _count(value: float | None) -> str:
    if value is None:
        return "-"
    return str(int(value)) if float(value).is_integer() else f"{value:.2f}"


def render(result: dict[str, Any], label_files: list[str]) -> str:
    strict = result["strict"]
    strict_weighted = result["strict_weighted"]
    lenient = result["lenient"]
    lenient_weighted = result["lenient_weighted"]
    lines = [
        "# A3: label klaim manual versus status verifier",
        "",
        f"Jumlah klaim berlabel: {result['items']}.",
        ("Cakupan: {labeled}/{expected}; label null: {unlabeled}; "
         "klaim belum dikirim: {missing}.").format(**result["coverage"]),
        "",
        "Sumber label: " + ", ".join(f"`{name}`" for name in label_files) + ".",
        "",
        "Mode ketat memakai prediksi supported dan label 2 sebagai positif. Mode longgar juga menghitung prediksi partially_supported dan label 1 sebagai positif.",
        ("Klaim dengan prediksi yang dapat dinilai: {scored}. "
         "Kegagalan verifier: {failed}.").format(**result["verifier_coverage"]),
        "",
        "## Hasil keseluruhan",
        "",
        "| Mode | Precision | Recall | F1 | Accuracy |",
        "|---|---|---|---|---|",
        "| Ketat | {p} | {r} | {f} | {a} |".format(
            p=_fmt(strict["precision"]),
            r=_fmt(strict["recall"]),
            f=_fmt(strict["f1"]),
            a=_fmt(strict["accuracy"]),
        ),
        "| Longgar | {p} | {r} | {f} | {a} |".format(
            p=_fmt(lenient["precision"]),
            r=_fmt(lenient["recall"]),
            f=_fmt(lenient["f1"]),
            a=_fmt(lenient["accuracy"]),
        ),
        "| Ketat, tertimbang sampling | {p} | {r} | {f} | {a} |".format(
            p=_fmt(strict_weighted["precision"]),
            r=_fmt(strict_weighted["recall"]),
            f=_fmt(strict_weighted["f1"]),
            a=_fmt(strict_weighted["accuracy"]),
        ),
        "| Longgar, tertimbang sampling | {p} | {r} | {f} | {a} |".format(
            p=_fmt(lenient_weighted["precision"]),
            r=_fmt(lenient_weighted["recall"]),
            f=_fmt(lenient_weighted["f1"]),
            a=_fmt(lenient_weighted["accuracy"]),
        ),
        "",
        "Matriks ketat: TP {tp}, FP {fp}, FN {fn}, TN {tn}.".format(
            tp=_count(strict["tp"]),
            fp=_count(strict["fp"]),
            fn=_count(strict["fn"]),
            tn=_count(strict["tn"]),
        ),
        f"Verifier memberi label `supported` pada {_fmt(strict['support_rate'])} klaim percobaan; menurut label manusia, klaim yang benar-benar didukung penuh {_fmt(strict['gold_positive_rate'])}.",
        "",
        "## Per slice",
        "",
        "| Slice | n | Precision ketat | Recall ketat | F1 ketat | Precision longgar | Recall longgar |",
        "|---|---|---|---|---|---|---|",
    ]
    for name, group in result["per_slice"].items():
        lines.append(
            "| {name} | {n} | {p} | {r} | {f} | {pl} | {rl} |".format(
                name=name,
                n=group["items"],
                p=_fmt(group["strict"]["precision"]),
                r=_fmt(group["strict"]["recall"]),
                f=_fmt(group["strict"]["f1"]),
                pl=_fmt(group["lenient"]["precision"]),
                rl=_fmt(group["lenient"]["recall"]),
            )
        )
    lines.extend(
        [
            "",
            "## Cara membaca",
            "",
            "Recall tinggi berarti verifier jarang membuang klaim yang sebenarnya didukung. Precision rendah berarti verifier meloloskan klaim yang tidak didukung passage yang disitasi. Selisih precision ketat dan longgar menunjukkan berapa banyak klaim hanya didukung sebagian.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--labels", nargs="+", required=True)
    parser.add_argument("--meta", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--json", help="simpan hasil mentah ke berkas ini")
    args = parser.parse_args()

    labels: list[dict[str, Any]] = []
    for path in args.labels:
        labels.extend(load_jsonl(path))
    try:
        result = evaluate(labels, load_jsonl(args.meta))
    except ValueError as exc:
        parser.error(str(exc))
    report = render(result, args.labels)

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report, encoding="utf-8")
    if args.json:
        Path(args.json).write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    print(report)


if __name__ == "__main__":
    main()
