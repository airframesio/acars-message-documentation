#!/usr/bin/env python3
"""Validate catalog structure, references and optionally pinned decoder dispatch."""
import argparse
import json
import subprocess
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


def validate(data, schema, root=ROOT):
    Draft202012Validator.check_schema(schema)
    errors = [f'{"/".join(map(str, e.absolute_path))}: {e.message}'
              for e in Draft202012Validator(schema).iter_errors(data)]
    if errors:
        return errors
    for key in ('formats', 'evidence', 'dispatch_checks'):
        ids = [item['id'] for item in data[key]]
        if len(ids) != len(set(ids)):
            errors.append(f'{key}: duplicate IDs')
    evidence = {e['id']: e for e in data['evidence']}
    checks = {c['id']: c for c in data['dispatch_checks']}
    for item in data['formats']:
        prefix = item['id']
        if item['source_revision'] != data['decoder']['revision']:
            errors.append(f'{prefix}: source revision differs from catalog snapshot')
        for ref in item['evidence_refs']:
            if ref not in evidence:
                errors.append(f'{prefix}: missing evidence {ref}')
        for path in item['research_paths']:
            resolved = (root / path).resolve()
            if not resolved.is_relative_to((root / 'research').resolve()) or not resolved.is_file():
                errors.append(f'{prefix}: missing or unsafe research path {path}')
            if not any(evidence.get(ref, {}).get('path') == path for ref in item['evidence_refs']):
                errors.append(f'{prefix}: research path has no evidence reference {path}')
        for source in item['implementation_paths']:
            if not any(evidence.get(ref, {}).get('path') == source['path'] for ref in item['evidence_refs']):
                errors.append(f'{prefix}: implementation has no evidence reference {source["path"]}')
        for fixture in item['fixture_ids']:
            if fixture not in checks:
                errors.append(f'{prefix}: missing dispatch sample {fixture}')
            elif checks[fixture]['message']['label'] not in item['labels']:
                errors.append(f'{prefix}: sample label not in format labels')
        if not any(evidence.get(ref, {}).get('kind') == 'research' for ref in item['evidence_refs']):
            errors.append(f'{prefix}: research evidence required')
    for entry in data['evidence']:
        path = entry['path']
        if entry['kind'] == 'research':
            resolved = (root / path).resolve()
            if not resolved.is_relative_to((root / 'research').resolve()) or not resolved.is_file():
                errors.append(f'{entry["id"]}: missing or unsafe research evidence path')
        elif not path.startswith('lib/') or '..' in Path(path).parts:
            errors.append(f'{entry["id"]}: unsafe decoder evidence path')
    referenced = {fid for f in data['formats'] for fid in f['fixture_ids']}
    if checks.keys() - referenced:
        errors.append('dispatch_checks: unreferenced samples')
    return errors


def verify_dispatch(data, decoder, catalog_path):
    revision = subprocess.check_output(['git', '-C', str(decoder), 'rev-parse', 'HEAD'], text=True).strip()
    dirty = subprocess.check_output(['git', '-C', str(decoder), 'status', '--porcelain'], text=True).strip()
    if revision != data['decoder']['revision'] or dirty:
        return ['Decoder verification requires a clean checkout at the catalog revision']
    for entry in data['evidence']:
        if entry['kind'] != 'research' and not (decoder / entry['path']).is_file():
            return [f'Missing decoder evidence: {entry["path"]}']
    actual = json.loads(subprocess.check_output([
        'node', str(ROOT / 'scripts/check_dispatch.cjs'), str(decoder), str(catalog_path)
    ], text=True))
    expected = [{'id':c['id'], 'observed':c['observed']} for c in data['dispatch_checks']]
    return [] if actual == expected else ['Dispatcher output differs from recorded observations; review the samples and source revision']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=Path, default=ROOT / 'catalog/formats.json')
    parser.add_argument('--decoder', type=Path, help='Optionally verify source-based dispatch with the decoder checkout dependencies')
    args = parser.parse_args()
    try:
        data = json.loads(args.catalog.read_text())
        schema = json.loads((ROOT / 'catalog/schema.json').read_text())
        errors = validate(data, schema)
        if not errors and args.decoder:
            errors.extend(verify_dispatch(data, args.decoder.resolve(), args.catalog.resolve()))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'Catalog validation failed: {error}\n')
    if errors:
        parser.exit(1, '\n'.join(errors) + '\n')
    print(f'Catalog valid: {len(data["formats"])} formats, {len(data["dispatch_checks"])} dispatch observations')
    if args.decoder:
        print('Pinned decoder source dispatch matches all recorded observations')


if __name__ == '__main__':
    main()
