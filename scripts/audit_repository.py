#!/usr/bin/env python3
"""Check local Markdown links, or inventory research against decoder source.

Uses only Python's standard library; never executes the sibling decoder.
"""
import argparse
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check_links():
    errors = []
    for path in sorted(ROOT.rglob('*.md')):
        if '.git' in path.parts:
            continue
        for target in re.findall(r'\]\(([^)]+)\)', path.read_text()):
            target = target.split('#', 1)[0]
            if not target or re.match(r'[a-zA-Z][a-zA-Z0-9+.-]*:', target):
                continue
            if not (path.parent / target).exists():
                errors.append(f'{path.relative_to(ROOT)}: missing {target}')
    for error in errors:
        print(error)
    print(f'Local Markdown file links: {len(errors)} broken')
    return bool(errors)


def strings(value):
    return re.findall(r"['\"]([^'\"]+)['\"]", value)


def inventory(decoder):
    dispatcher = (decoder / 'lib/MessageDecoder.ts').read_text()
    registered = re.findall(r'Plugins\.(\w+)', dispatcher.split('const pluginClasses = [', 1)[1].split('];', 1)[0])
    plugins = {}
    for path in sorted((decoder / 'lib/plugins').glob('*.ts')):
        if path.name.endswith('.test.ts'):
            continue
        source = path.read_text()
        cls = re.search(r'export class (\w+)', source)
        if not cls or cls[1] not in registered:
            continue
        qualifiers = re.search(r'qualifiers\(\)\s*\{([\s\S]*?)\n  \}', source)
        if not qualifiers:
            raise ValueError(f'Cannot inspect qualifiers: {path.name}')
        labels = re.search(r'labels:\s*\[([\s\S]*?)\]', qualifiers[1])
        if not labels:
            raise ValueError(f'Nonliteral labels require manual inspection: {path.name}')
        # Strip comments so quoted prose cannot become a qualifier.
        clean = re.sub(r'//[^\n]*|/\*[\s\S]*?\*/', '', labels[1])
        plugins[cls[1]] = (path, strings(clean))
    missing = set(registered) - plugins.keys()
    if missing:
        raise ValueError(f'Registered classes not resolved: {sorted(missing)}')
    revision = subprocess.check_output(['git', '-C', str(decoder), 'rev-parse', 'HEAD'], text=True).strip()
    dirty = subprocess.check_output(['git', '-C', str(decoder), 'status', '--porcelain'], text=True).strip()
    base = f'https://github.com/airframesio/acars-decoder-typescript/blob/{revision}/'
    out = ['# Research and decoder inventory', '', f'Decoder snapshot: `{revision}`' + (' (working tree modified).' if dirty else ' (clean working tree).'), '',
           'Generated with `python3 scripts/audit_repository.py --decoder /path/to/acars-decoder-typescript`.', '',
           'This is a source inventory, not a decoding success rate. Literal label registration only establishes a candidate; preambles, validation, plugin order, wrappers, and wildcard parsers determine actual behavior. A missing direct candidate does not establish missing support. Test links indicate a same-file test exists; shared and integration tests may provide additional coverage.', '',
           f'{len(registered)} registered plugins. All research files, including placeholders and the extensionless H1/RTE file, are listed below.', '',
           '## Research files', '', '| Research | Content | Direct label candidates |', '| --- | --- | --- |']
    research = sorted(p for p in (ROOT / 'research').rglob('*') if p.is_file())
    for path in research:
        relative = path.relative_to(ROOT)
        label = relative.parts[1].split('.')[0]
        label = {'colon-semicolon': ':;', '3-right-bracket': '3]'}.get(label, label)
        body = re.sub(r'(?m)^#+[^\n]*|\.{3}|\s', '', path.read_text())
        candidates = [p.stem for p, labels in plugins.values() if label in labels]
        out.append(f'| [{relative.as_posix()}](../{relative.as_posix()}) | {"Placeholder" if not body else "Research notes"} | {", ".join(candidates) or "No direct registration"} |')
    out += ['', '## Registered plugins', '', 'The order below follows `pluginClasses`; wildcard candidates are grouped ahead of label-specific candidates by the dispatcher. Read `registerPlugin()` for precedence details.', '', '| Source | Labels | Same-file tests |', '| --- | --- | --- |']
    for cls in registered:
        path, labels = plugins[cls]
        rel = path.relative_to(decoder).as_posix()
        test = path.with_suffix('.test.ts')
        testlink = f'[Tests]({base}{test.relative_to(decoder).as_posix()})' if test.exists() else 'Check shared tests'
        out.append(f'| [{path.stem}]({base}{rel}) | {", ".join(f"`{v}`" for v in labels)} | {testlink} |')
    (ROOT / 'docs/decoder-inventory.md').write_text('\n'.join(out) + '\n')
    print(f'Inventoried {len(research)} research files and {len(registered)} registered plugins')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--decoder', type=Path, help='Generate docs/decoder-inventory.md from this checkout')
    args = parser.parse_args()
    if args.decoder:
        inventory(args.decoder.resolve())
    raise SystemExit(check_links())


if __name__ == '__main__':
    main()
