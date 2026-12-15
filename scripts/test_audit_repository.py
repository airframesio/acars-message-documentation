"""Regression coverage for link destinations and committed decoder snapshots."""
import contextlib
import io
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import audit_repository as audit


class MarkdownLinkTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'docs').mkdir()
        (self.root / 'docs/inventory.md').write_text('# Inventory\n')

    def check(self, markdown):
        (self.root / 'README.md').write_text(markdown)
        with contextlib.redirect_stdout(io.StringIO()) as output:
            broken = audit.check_links(self.root)
        return broken, output.getvalue()

    def test_titled_inline_links_check_destination_only(self):
        for title in ('"Inventory"', "'Inventory'", '(Inventory)'):
            with self.subTest(title=title):
                self.assertFalse(self.check(f'[inventory](docs/inventory.md {title})')[0])
                self.assertTrue(self.check(f'[inventory](docs/missing.md {title})')[0])

    def test_plain_links_and_fragment_and_external_links(self):
        self.assertFalse(self.check('[inventory](docs/inventory.md#heading) [web](https://example.com) [section](#heading)')[0])
        self.assertTrue(self.check('[inventory](docs/missing.md)')[0])

    def test_reference_links_resolve_and_validate_destinations(self):
        for use in ('[inventory][inv]', '[inv][]', '[inv]'):
            with self.subTest(use=use):
                self.assertFalse(self.check(f'{use}\n\n[inv]: docs/inventory.md "Inventory"\n')[0])
                broken, output = self.check(f'{use}\n\n[inv]: docs/missing.md "Inventory"\n')
                self.assertTrue(broken)
                self.assertIn('README.md: missing docs/missing.md', output)

    def test_reference_names_ignore_case_and_collapse_whitespace(self):
        self.assertFalse(self.check('[inventory][ INV   name ]\n\n[inv name]: docs/inventory.md\n')[0])
        self.assertFalse(self.check('[inv]\n\n[inv]: docs/inventory.md\n[inv]: docs/missing.md\n')[0])

    def test_unused_definitions_and_undefined_references_are_not_links(self):
        self.assertFalse(self.check('[undefined]\n\n[unused]: docs/missing.md\n')[0])

    def test_angle_and_parenthesized_destinations(self):
        for filename, destination in [('with spaces.md', '<docs/with spaces.md>'), ('with(parens).md', 'docs/with(parens).md'), ('escaped(parens).md', r'docs/escaped\(parens\).md')]:
            with self.subTest(filename=filename):
                (self.root / 'docs' / filename).touch()
                self.assertFalse(self.check(f'[inventory]({destination} "Title")')[0])
        self.assertTrue(self.check('[missing](<docs/missing file.md> "Title")')[0])

    def test_links_inside_code_are_not_checked(self):
        self.assertFalse(self.check('`[example](missing.md)`\n\n```md\n[example][inv]\n[inv]: missing.md\n```\n\n~~~\n[example](missing.md)\n~~~\n')[0])


class CommittedInventoryTests(unittest.TestCase):
    def test_dirty_decoder_inputs_do_not_change_committed_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            decoder = root / 'decoder'
            decoder.mkdir()
            output = root / 'documentation'
            (output / 'docs').mkdir(parents=True)
            (output / 'research').mkdir()
            (output / 'research/20.md').write_text('# Label: 20\nObserved.\n')

            def git(*args):
                return subprocess.check_output(['git', '-C', str(decoder), *args], text=True, stderr=subprocess.PIPE)

            def plugin(name, label):
                return f"export class {name} {{\n  qualifiers() {{\n    return {{ labels: ['{label}'] }};\n  }}\n}}\n"

            git('init')
            (decoder / 'lib/plugins').mkdir(parents=True)
            dispatcher = decoder / 'lib/MessageDecoder.ts'
            dispatcher.write_text('const pluginClasses = [Plugins.Foo, Plugins.Bar];\n')
            foo = decoder / 'lib/plugins/Foo.ts'
            foo.write_text(plugin('Foo', '20'))
            (decoder / 'lib/plugins/Bar.ts').write_text(plugin('Bar', '21'))
            committed_test = decoder / 'lib/plugins/Foo.test.ts'
            committed_test.write_text('// committed test\n')
            git('add', '.')
            git('-c', 'user.name=Audit Test', '-c', 'user.email=audit@example.invalid', 'commit', '-m', 'Snapshot fixture')
            revision = git('rev-parse', 'HEAD').strip()

            def generate():
                with patch.object(audit, 'ROOT', output), contextlib.redirect_stdout(io.StringIO()):
                    audit.inventory(decoder)
                return (output / 'docs/decoder-inventory.md').read_text()

            before = generate()
            self.assertIn(f'blob/{revision}/lib/plugins/Foo.test.ts', before)
            # Both staged and unstaged source edits must be irrelevant to HEAD.
            foo.write_text(plugin('Foo', '99'))
            committed_test.unlink()
            git('add', '-u')
            dispatcher.write_text('const pluginClasses = [Plugins.Foo, Plugins.Bar, Plugins.Ghost];\n')
            (decoder / 'lib/plugins/Ghost.ts').write_text(plugin('Ghost', '22'))
            (decoder / 'lib/plugins/Ghost.test.ts').write_text('// untracked test\n')
            (decoder / 'lib/plugins/Bar.test.ts').write_text('// untracked test for tracked plugin\n')
            self.assertEqual(generate(), before)
            self.assertNotIn('Ghost', before)
            self.assertNotIn('Bar.test.ts', before)


if __name__ == '__main__':
    unittest.main()
