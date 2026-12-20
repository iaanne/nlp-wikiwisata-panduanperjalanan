"""New A6/provenance/custody evidence from saved artifacts, without rescoring/replay."""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

import yaml

from scripts.verify_benchmark_hashes import matching_custody_alias
from wikiwisata.evaluation.decision_provenance import decision_provenance
from wikiwisata.experiments.manifest import sha256_file

ROOT = Path(__file__).resolve().parents[1]


def rows(path):
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def retry_evidence(run: Path) -> dict:
    config = yaml.safe_load((run / 'config.resolved.yaml').read_text())
    outputs = rows(run / 'outputs.jsonl')
    accepted = [r['id'] for r in outputs if r.get('answer_retry')]
    declared = config.get('verification', {}).get('answer_retry')
    return {'run': run.name, 'declared_answer_retry': declared,
            'accepted_retry_ids': accepted,
            'config_missing_but_selected_retry_observed': declared is None and bool(accepted),
            'attempted_retry_count': None, 'discarded_retry_cost': None,
            'reason': 'Historical answer_retry records selection, not invocation. No attempt trace.',
            'source_hashes': {name: sha256_file(run / name) for name in
                              ('outputs.jsonl', 'config.resolved.yaml', 'manifest.json')}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    runs = ROOT / 'artifacts/ian/runs'
    a6 = json.loads((ROOT / 'artifacts/ian/eval/a6_controls_audit_20261212.json').read_text())
    names = sorted({p[k] for p in a6['pairs'] for k in ('fixed', 'adaptive')})
    retry = [retry_evidence(runs / n) for n in names]
    # The prior pair audit is input evidence, not rerun or silently replaced.
    provenance = []
    for name in ('B4-Q3-NF4-DEV-dev-13-20261212T095940Z',
                 'B5-Q3-NF4-DEV-dev-13-20261212T101038Z'):
        for row in rows(runs / name / 'outputs.jsonl'):
            provenance.append({'source': name, 'id': row['id'], **decision_provenance(row)})
    redteam = ROOT / 'artifacts/ian/eval/red_team_qwen3_nf4_20261212/outputs.jsonl'
    for row in rows(redteam):
        if row.get('baseline') is None:
            continue
        provenance.append({'source': 'red_team_baseline', 'id': row['case_id'],
                           **decision_provenance(row['baseline'])})
        provenance.append({'source': 'red_team_mitigated', 'id': row['case_id'],
                           **decision_provenance({'output': row['mitigated']}
                                if row['mitigated'].get('meta', {}).get('fallback') else row['baseline'])})
    inventory = json.loads((ROOT / 'artifacts/ian/eval/answer_metrics_v2_inventory.json').read_text())
    metrics = []
    for record in inventory['runs']:
        if record['status'] != 'rescored':
            continue
        sidecar = ROOT / record['sidecar']
        metric = json.loads(sidecar.read_text())
        assert metric['metric_schema_version'] == 2
        for group in [metric['overall'], *metric['per_slice'].values()]:
            for field in ('correct_answer', 'answer_correctness', 'temporal_accuracy', 'temporal_correctness'):
                assert group[field] is None, (sidecar, field)
        for path, digest in metric['provenance'].items():
            assert sha256_file(ROOT / path) == digest
        metrics.append({'run': record['run'], 'sidecar_sha256': sha256_file(sidecar)})
    split = json.loads((ROOT / 'data/benchmark/split.json').read_text())
    custody = []
    for prefix in ('qrels_test', 'test_reference_answers'):
        relative = Path(split[prefix + '_file'])
        alias = matching_custody_alias(ROOT / 'data/benchmark', relative, split[prefix + '_sha256'])
        custody.append({'canonical_file': str(relative),
                        'canonical_exists': (ROOT / 'data/benchmark' / relative).exists(),
                        'sealed_hash': split[prefix + '_sha256'],
                        'verified_alias': str(alias.relative_to(ROOT)) if alias else None,
                        'custody_chain_verified': False})
    reference_hash = split['test_reference_answers_sha256']
    reference_matches, scanned, skipped = [], 0, 0
    for base in (ROOT / 'data', Path('/home/archian/OpenBot/Shared')):
        for path in base.rglob('*.jsonl'):
            if path.is_symlink() or path.stat().st_size > 64 * 2**20:
                skipped += 1
                continue
            digest = hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
            scanned += 1
            if digest == reference_hash:
                reference_matches.append(str(path))
    result = {'reference_hash_search': {'jsonl_files_scanned': scanned,
              'skipped_symlink_or_over_64_mib': skipped, 'matching_paths': reference_matches,
              'scope': 'project data and shared *.jsonl only; not proof of global absence'},
              'scope': 'saved evidence only; no model/test selection or factual grading',
              'a6_retry': retry, 'a6_prior_pair_audit': a6,
              'metric_sidecars_unchanged': metrics, 'custody': custody,
              'abstain_origin_counts': {source: dict(Counter(r['origin'] for r in provenance
                                      if r['source'] == source and r['final_verdict'] == 'abstain'))
                                      for source in sorted({r['source'] for r in provenance})},
              'provenance_counts': {source: dict(Counter(r['origin'] for r in provenance if r['source'] == source))
                                    for source in sorted({r['source'] for r in provenance})}}
    (args.out / 'investigation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    (args.out / 'decision_provenance.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in provenance))
    print(json.dumps(result['provenance_counts']))
    print(f'Metric sidecars verified intact: {len(metrics)}')


if __name__ == '__main__':
    main()
