#!/usr/bin/env python3
"""Check local Markdown links, or inventory research against decoder source.

Uses only Python's standard library; never executes the sibling decoder.
"""
import argparse
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def link_destination(text):
    """Read a destination before its optional title; support angle brackets.

    Bare destinations may contain balanced or escaped parentheses. Markdown
    syntax validation and heading-anchor checks remain outside this audit.
    """
    text = text.lstrip()
    if text.startswith('<'):
        return text[1:].split('>', 1)[0]
    destination = []
    depth = 0
    escaped = False
    for char in text:
        if escaped:
            destination.append(char)
            escaped = False
        elif char == '\\':
            escaped = True
        elif char.isspace() or (char == ')' and depth == 0):
            break
        else:
            if char == '(':
                depth += 1
            elif char == ')':
                depth -= 1
            destination.append(char)
    return ''.join(destination)


def markdown_destinations(text):
    """Extract inline and resolved full, collapsed and shortcut references."""
    # Examples in fenced blocks and inline code are not rendered links.
    text = re.sub(r'(?ms)^ {0,3}(`{3,}|~{3,})[^\n]*\n.*?^ {0,3}\1[ \t]*$', '', text)
    text = re.sub(r'(`+).*?\1', '', text, flags=re.DOTALL)
    definitions = {}

    def definition(match):
        key = ' '.join(match[1].split()).casefold()
        definitions.setdefault(key, link_destination(match[2]))
        return ''

    text = re.sub(r'(?m)^ {0,3}\[([^]\n]+)\]:[ \t]*(.*)$', definition, text)
    for match in re.finditer(r'\[([^]\n]*)\](?:\[([^]\n]*)\])?', text):
        rest = text[match.end():]
        if match[2] is None and rest.startswith('('):
            yield link_destination(rest[1:])
        else:
            key = ' '.join((match[2] or match[1]).split()).casefold()
            if key in definitions:
                yield definitions[key]


def check_links(root=ROOT):
    errors = []
    for path in sorted(root.rglob('*.md')):
        if '.git' in path.parts:
            continue
        for target in markdown_destinations(path.read_text()):
            target = target.split('#', 1)[0]
            if not target or re.match(r'[a-zA-Z][a-zA-Z0-9+.-]*:', target):
                continue
            if not (path.parent / target).exists():
                errors.append(f'{path.relative_to(root)}: missing {target}')
    for error in errors:
        print(error)
    print(f'Local Markdown file links: {len(errors)} broken')
    return bool(errors)


def strings(value):
    return re.findall(r"['\"]([^'\"]+)['\"]", value)


def inventory(decoder):
    def git(*args):
        return subprocess.check_output(['git', '-C', str(decoder), *args], text=True)

    # All decoder inputs come from this immutable revision, including test
    # existence. Local edits and untracked plugins cannot leak into HEAD links.
    revision = git('rev-parse', 'HEAD').strip()
    tracked = set(git('ls-tree', '-r', '--name-only', '-z', revision,
                      '--', 'lib/plugins').rstrip('\0').split('\0'))
    dispatcher = git('show', f'{revision}:lib/MessageDecoder.ts')
    registered = re.findall(r'Plugins\.(\w+)', dispatcher.split('const pluginClasses = [', 1)[1].split('];', 1)[0])
    plugins = {}
    for relative in sorted(tracked):
        path = decoder / relative
        if path.parent != decoder / 'lib/plugins' or path.suffix != '.ts':
            continue
        if path.name.endswith('.test.ts'):
            continue
        source = git('show', f'{revision}:{relative}')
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
    base = f'https://github.com/airframesio/acars-decoder-typescript/blob/{revision}/'
    out = ['# Research and decoder inventory', '', f'Decoder snapshot: `{revision}` (committed source snapshot).', '',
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
        testlink = f'[Tests]({base}{test.relative_to(decoder).as_posix()})' if test.relative_to(decoder).as_posix() in tracked else 'Check shared tests'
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
