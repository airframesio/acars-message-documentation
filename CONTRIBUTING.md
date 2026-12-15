# Contributing research

Start with the [inventory](docs/decoder-inventory.md) to locate related work. Copy [the research template](research/template.md) for a new format, or extend an existing page with a separately identified variant.

Include the exact label, sublabel and payload framing. Preserve spacing, delimiters, empty fields and line endings. Explain whether displayed `\r` or `\n` is literal text or an escaped control character. Record capture date and source when available; label synthetic or redacted examples and explain changes. Share only data you have permission to contribute, and remove unnecessary personal content.

Separate observations from hypotheses. State unknown fields explicitly. Include units and coordinate/time encoding only when supported by evidence. Airline-specific observations do not establish universal behavior. A plugin registration or successful decode does not establish that every field or every variant is supported.

When comparing against the TypeScript decoder, record its commit, selected plugin, output fields and remaining text. Link the relevant source and tests at that revision. Describe a proposed decoder change separately from current behavior; use the public dispatcher when verifying plugin selection.

For catalog changes, follow the [format catalog guide](docs/format-catalog.md). Keep stable IDs, cite evidence for each assessment, and record unresolved interpretations separately from decoder output.

Before submitting, run:

```sh
python3 scripts/audit_repository.py
python3 -m unittest discover -s scripts -p 'test_audit_repository.py'
```

To refresh the source inventory from a local decoder checkout:

```sh
python3 scripts/audit_repository.py --decoder /path/to/acars-decoder-typescript
```

The generator reads the dispatcher, plugins and test-file list from the decoder checkout's committed `HEAD`; staged, unstaged and untracked decoder changes are excluded. Commit decoder changes before generating an inventory that documents them.

Review the generated diff. The inventory checks literal registered labels; it does not execute payloads or measure decoding coverage. The link check verifies local Markdown file targets in inline links (including optional titles) and resolved full, collapsed and shortcut reference links. Fenced code and inline code examples are excluded; heading anchors, remote URLs and Markdown syntax are not validated. Include the purpose, evidence, open questions and validation in your pull request. Please preserve existing contributor attribution and identify the source of copied examples.
