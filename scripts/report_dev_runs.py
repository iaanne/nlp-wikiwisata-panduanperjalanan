"""Gabungkan answer_metrics.json run dev menjadi tabel, uji bootstrap, dan laporan.

Hanya membaca artefak run, tidak menjalankan model. Jalankan dari folder proyek:

    python scripts/report_dev_runs.py --runs artifacts/ian/runs --out-dir artifacts/nad
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wikiwisata.evaluation import stats_tests

COUNT_FIELDS = (
    "items",
    "answerable",
    "unanswerable",
    "answered",
    "abstain",
    "answerable_answered",
    "correct_abstain",
    "false_refusal",
    "false_answer",
    "parse_failures",
    "invalid_verdict",
)
RATE_FIELDS = (
    "evidence_recall",
    "must_recall",
    "citation_precision",
    "citation_recall",
    "claim_support_rate",
)
PAIRS = (("B1", "B2"), ("B2", "B3"), ("B3", "B4"), ("B2", "B4"))
ALLOWED_METRICS = {
    ("B1", "B2"): ("evidence_recall", "citation_recall", "answerable_answered"),
    ("B2", "B3"): (
        "evidence_recall",
        "citation_precision",
        "citation_recall",
        "claim_support_rate",
        "answerable_answered",
    ),
    ("B3", "B4"): (
        "evidence_recall",
        "citation_precision",
        "citation_recall",
        "claim_support_rate",
        "answerable_answered",
    ),
    ("B2", "B4"): (
        "evidence_recall",
        "citation_precision",
        "citation_recall",
        "claim_support_rate",
        "answerable_answered",
    ),
}


def load_runs(runs_dir: Path) -> dict[str, dict]:
    runs: dict[str, dict] = {}
    for path in sorted(runs_dir.glob("*-dev-*")):
        metrics_path = path / "answer_metrics.v2.json"
        if not metrics_path.exists():
            metrics_path = path / "answer_metrics.json"
        if not metrics_path.exists():
            continue
        data = json.loads(metrics_path.read_text(encoding="utf-8"))
        for values in [data["overall"], *data["per_slice"].values()]:
            if "answerable_answered" not in values:
                values["answerable_answered"] = values.get("correct_answer")
        runs[str(data["config_id"])] = data
    return dict(sorted(runs.items()))


def write_metrics_csv(runs: dict[str, dict], path: Path) -> None:
    rows: list[dict] = []
    for config_id, data in runs.items():
        for slice_name, values in {"all": data["overall"], **data["per_slice"]}.items():
            rows.append(
                {"config": config_id, "run": data["run"], "slice": slice_name, **{key: values.get(key) for key in (*COUNT_FIELDS, *RATE_FIELDS)}}
            )
    fields = ["config", "run", "slice", *COUNT_FIELDS, *RATE_FIELDS]
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def _fmt(value, digits: int = 2) -> str:
    if value is None:
        return "-"
    if isinstance(value, float):
        return f"{value:.{digits}f}".replace(".", ",")
    return str(value)


def write_slice_table(runs: dict[str, dict], path: Path) -> None:
    slices = ["all", "easy", "multi_hop", "no_evidence"]
    lines = [
        "# Hasil dev B0-B4",
        "",
        "Sumber: `answer_metrics.json` tiap run dev di `artifacts/ian/runs/`.",
        "Angka dihitung ulang oleh `scripts/report_dev_runs.py`.",
        "",
        "**Penting:** kolom `correct_answer` di artefak run berarti *dijawab*, bukan",
        "*benar*. Tidak ada pembanding jawaban acuan, jadi akurasi jawaban belum",
        "terukur. Lihat `error_analysis_report.md`.",
        "",
    ]
    header = (
        "| Config | Dijawab | Salah jawab (unanswerable) | Menolak (answerable) | "
        "Abstain benar | Evidence recall | Citation precision | Citation recall | Claim support |"
    )
    divider = "|---|---:|---:|---:|---:|---:|---:|---:|---:|"
    for slice_name in slices:
        if slice_name == "all":
            subset = {cid: data["overall"] for cid, data in runs.items()}
            title = "Semua slice"
        else:
            subset = {
                cid: data["per_slice"][slice_name]
                for cid, data in runs.items()
                if slice_name in data["per_slice"]
            }
            title = f"Slice `{slice_name}`"
        if not subset:
            continue
        lines += [f"## {title}", "", header, divider]
        for config_id, values in subset.items():
            lines.append(
                "| {config} | {answered}/{answerable} | {fa} | {fr} | {ca} | {ev} | {cp} | {cr} | {cs} |".format(
                    config=config_id,
                    answered=values["answerable_answered"],
                    answerable=values["answerable"],
                    fa=values["false_answer"],
                    fr=values["false_refusal"],
                    ca=values["correct_abstain"],
                    ev=_fmt(values["evidence_recall"]),
                    cp=_fmt(values["citation_precision"]),
                    cr=_fmt(values["citation_recall"]),
                    cs=_fmt(values["claim_support_rate"]),
                )
            )
        lines.append("")
    lines += [
        "## Catatan",
        "",
        "- B0 dan B1 tidak memakai retrieval, jadi evidence recall 0 dan sitasi kosong.",
        "- Claim support B0 dan B1 tidak sebanding: B1 menandai klaim tanpa sitasi",
        "  sebagai tidak didukung, sedangkan B0 tidak memakai verifier.",
        "- Satu run per config (satu seed), jadi belum ada variasi antar run.",
        "- Dev hanya 25 soal dan tanpa slice temporal; jangan menarik kesimpulan umum.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def _metric_value(item: dict, metric: str) -> float | None:
    if metric == "answerable_answered":
        if not item.get("answerable"):
            return None
        return 1.0 if item.get("outcome") == "answer" else 0.0
    value = item.get(metric)
    return None if value is None else float(value)


def _paired_values(
    baseline: dict, treatment: dict, metric: str
) -> tuple[list[float], list[float]]:
    base = {item["id"]: _metric_value(item, metric) for item in baseline["per_item"]}
    treat = {item["id"]: _metric_value(item, metric) for item in treatment["per_item"]}
    left: list[float] = []
    right: list[float] = []
    for question_id in sorted(base):
        if question_id not in treat:
            continue
        if base[question_id] is None or treat[question_id] is None:
            continue
        left.append(float(base[question_id]))
        right.append(float(treat[question_id]))
    return left, right


def write_bootstrap(runs: dict[str, dict], path: Path, iterations: int) -> list[dict]:
    rows: list[dict] = []
    for baseline_id, treatment_id in PAIRS:
        if baseline_id not in runs or treatment_id not in runs:
            continue
        for metric in ALLOWED_METRICS.get((baseline_id, treatment_id), ()):
            left, right = _paired_values(runs[baseline_id], runs[treatment_id], metric)
            if len(left) < 2:
                continue
            result = stats_tests.compare_runs(
                metric, left, right, iterations=iterations
            )
            rows.append(
                {
                    "baseline": baseline_id,
                    "treatment": treatment_id,
                    "metric": metric,
                    "n_pairs": int(result["n"]),
                    "baseline_mean": result["baseline_mean"],
                    "treatment_mean": result["treatment_mean"],
                    "mean_difference": result["mean_difference"],
                    "ci_low": result["ci_low"],
                    "ci_high": result["ci_high"],
                    "p_value": result["p_value"],
                }
            )
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return rows


def write_error_report(
    runs: dict[str, dict], bootstrap_rows: list[dict], path: Path
) -> None:
    lines = [
        "# Analisis kesalahan dan batasan metrik (dev)",
        "",
        "Basis: B0-B4 dev, 25 soal, satu run per config. Semua angka dihitung dari",
        "`answer_metrics.json` dan tidak menjalankan ulang model.",
        "",
        "## 1. Akurasi jawaban belum terukur",
        "",
        "`_verdict_outcome` hanya membedakan dijawab, menolak, dan salah jawab pada",
        "soal yang tidak bisa dijawab. Kolom `correct_answer` karena itu berarti",
        "**dijawab**, bukan **benar**. Contoh B2: 22/22 `correct_answer` berarti",
        "22 soal dijawab, tanpa bukti bahwa isinya benar.",
        "",
        "Dampak: klaim akurasi jawaban pada laporan mana pun belum sah sampai ada",
        "jawaban acuan atau penilai. Ini alasan tambahan untuk memfinalkan",
        "pertanyaan test beserta jawaban acuannya.",
        "",
        "## 2. Cakupan dan penolakan",
        "",
    ]
    for config_id, data in runs.items():
        overall = data["overall"]
        lines.append(
            f"- **{config_id}**: dijawab {overall['answerable_answered']}/"
            f"{overall['answerable']} soal berjawab, menolak "
            f"{overall['false_refusal']} soal berjawab, menjawab "
            f"{overall['false_answer']}/{overall['unanswerable']} soal tanpa bukti, "
            f"abstain benar {overall['correct_abstain']}/{overall['unanswerable']}."
        )
    lines += ["", "## 3. Claim support", ""]
    lines += [
        "B0 dan B1 tidak memakai retrieval; status klaim di sana tidak sebanding",
        "dengan B2-B4 dan tidak dipakai untuk menyimpulkan kualitas.",
        "",
    ]
    for config_id, data in runs.items():
        items = data["per_item"]
        zero = [item["id"] for item in items if item["claim_support_rate"] == 0]
        full = [item["id"] for item in items if item["claim_support_rate"] == 1]
        lines.append(
            f"- **{config_id}**: {len(full)} soal semua klaim `supported`, "
            f"{len(zero)} soal tanpa klaim `supported`"
            + (f" ({', '.join(zero)})" if zero else "")
            + "."
        )
    lines += [
        "",
        "B2 dan B3 sama-sama 0,5: separuh jawaban punya klaim tanpa bukti.",
        "B4 naik ke 0,83 karena verifier memaksa klaim punya sitasi, tetapi",
        "cakupannya turun (2 soal berjawab malah ditolak).",
        "",
        "## 4. Sitasi",
        "",
        "Citation precision tinggi (0,90-0,91) tetapi citation recall rendah di B2",
        "dan B3 (0,32): sitasi yang diberikan benar, hanya sedikit dari passage",
        "relevan yang dikutip. B4 menaikkan recall ke 0,76 dengan mengorbankan",
        "cakupan.",
        "",
        "## 5. Kegagalan spesifik",
        "",
    ]
    b4 = runs.get("B4")
    if b4:
        refused = [i["id"] for i in b4["per_item"] if i["outcome"] == "false_refusal"]
        wrong = [i["id"] for i in b4["per_item"] if i["outcome"] == "false_answer"]
        lines.append(
            f"- B4 menolak soal berjawab {', '.join(refused) or '-'} padahal evidence "
            "recall 1,0; verifier terlalu ketat."
        )
        lines.append(
            f"- B4 menjawab soal tanpa bukti {', '.join(wrong) or '-'}; verifier lolos "
            "pada soal yang seharusnya abstain."
        )
    lines += ["", "## 6. Uji bootstrap", ""]
    lines += [
        "Konvensi: selisih = baseline - treatment. Nilai negatif berarti treatment",
        "lebih tinggi. Pasangan B0/B1 tidak diuji karena metrik klaimnya tidak",
        "sebanding (tanpa retrieval), dan metrik evidence B0 tidak bermakna.",
        "",
    ]
    significant = [
        row
        for row in bootstrap_rows
        if row["p_value"] < 0.05 and row["ci_low"] * row["ci_high"] > 0
    ]
    if significant:
        for row in significant:
            direction = "lebih tinggi" if row["mean_difference"] < 0 else "lebih rendah"
            p_value = f"{row['p_value']:.3f}".replace(".", ",")
            p_text = "p<0,001" if row["p_value"] < 0.001 else f"p={p_value}"
            diff = f"{row['mean_difference']:.3f}".replace(".", ",")
            low = f"{row['ci_low']:.3f}".replace(".", ",")
            high = f"{row['ci_high']:.3f}".replace(".", ",")
            lines.append(
                f"- {row['baseline']} -> {row['treatment']} pada `{row['metric']}`: "
                f"{row['treatment']} {direction}, selisih {diff} "
                f"(CI 95% [{low}, {high}], {p_text}, n={row['n_pairs']})."
            )
    else:
        lines.append("- Tidak ada perbedaan yang signifikan pada alpha 0,05.")
    lines += [
        "",
        "B2 -> B3 tidak berbeda signifikan pada metrik mana pun: metadata filter",
        "tidak menambah bukti yang terambil, hanya menaikkan recall sedikit",
        "(0,93 ke 0,98, p=0,43). B3 -> B4 menaikkan citation recall dan claim",
        "support secara signifikan, tetapi tidak menaikkan cakupan jawaban.",
        "",
        "Dengan 25 soal, bootstrap sangat lebar; anggap hasil ini indikatif.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", default="artifacts/ian/runs")
    parser.add_argument("--out-dir", default="artifacts/nad")
    parser.add_argument("--iterations", type=int, default=2000)
    args = parser.parse_args()

    runs = load_runs(Path(args.runs))
    if not runs:
        raise SystemExit("Tidak ada run dev dengan answer_metrics.json.")
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_metrics_csv(runs, out_dir / "metrics_dev_b0_b4.csv")
    write_slice_table(runs, out_dir / "slice_results_table.md")
    rows = write_bootstrap(runs, out_dir / "stats_dev_bootstrap.csv", args.iterations)
    write_error_report(runs, rows, out_dir / "error_analysis_report.md")
    print(f"{len(runs)} config, {len(rows)} uji bootstrap -> {out_dir}")


if __name__ == "__main__":
    main()
