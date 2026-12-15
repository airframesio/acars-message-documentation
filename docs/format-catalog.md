# Format catalog and confidence model

The [version 1 catalog](../catalog/formats.json) describes individual ACARS payload formats, backed by a [JSON Schema](../catalog/schema.json). It starts with 20/POS, 12/N-space, 16/N-space, 30/EA, 2L/DAT and frequency changes, plus a shared-label OOOI family and a wildcard FPN example. It is a curated subset of the research tree; the [inventory](decoder-inventory.md) remains the complete discovery index.

A label is a routing/category field, not a unique payload specification. The catalog separates the two 20/POS field counts, the two 16/N-space layouts and the short/long frequency forms into separate entries. The OOOI family spans six registered labels. FPN explicitly records its implementation's wildcard registration; the H1 label in that entry identifies the checked payload context and does not restrict the wildcard parser to H1.

## Research confidence and implementation state

These fields are independent, manually reviewed assessments. They are never derived from filenames, registration counts, or the decoder's `decoded` flag.

| Research confidence | Meaning |
| --- | --- |
| `observed` | A payload or recognizable structure has been recorded; field interpretations may remain unknown. |
| `hypothesized` | The proposed interpretation or grouping is tentative and needs additional evidence. |
| `corroborated` | The stated interpretation is supported by multiple consistent examples or an authoritative source. Cite that evidence and retain any narrower unknowns. |

| Implementation state | Meaning |
| --- | --- |
| `unknown` | Evidence does not establish support for the bounded format, or a known interpretation problem prevents a reliable assessment. |
| `unsupported` | The assessed format is not handled at the recorded revision, supported by source inspection and representative dispatcher checks. A single failed sample is insufficient to establish this for a whole family. |
| `partial` | Some fields or variants are handled; important fields, interpretation or residual data remain unresolved. |
| `implemented` | Source inspection and recorded checks support handling the specifically described layout. This is not exhaustive validation or standards certification. |

For example, both 20/POS variants return `full` from the decoder while extracting only coordinates. They are assessed as `partial` here. The long numeric frequency sample also returns `full`, but its meaning/scaling remains unresolved, so its implementation state is `unknown`. Jetstar DAT remains `unknown`: no dedicated parser was found and the redacted example is not decoded, but the entire family has not been proven unsupported. No initial entry is promoted to `corroborated` merely because its parser returns successfully.

## Catalog fields

- `schema_version` identifies the catalog contract. Breaking structural changes require a new version and migration guidance.
- `id` identifies a format, independently of its display title or research filename. Keep IDs stable; create another ID when splitting a materially different layout.
- `labels`, `sublabels`, `preambles` and `envelope` identify framing. Preamble strings are exact, including spaces. An empty preamble list means no fixed prefix is asserted. Empty sublabels mean none established for this entry, not proof that sublabels cannot occur. A source qualifier such as `S ` does not prove it was observed in the cited capture.
- `direction` records known traffic direction or `unknown`. Do not infer it from a plugin name.
- `scope` records observed operator/aircraft context. Empty lists mean unknown. Observations do not imply exclusive use by those operators.
- `research_paths` point to local observations. `implementation_paths` identify source files and distinguish `label` registration from `wildcard` registration.
- `source_revision` and the top-level `decoder` pin all decoder evidence and dispatch observations to one clean source revision. Resolve decoder paths as `repository/blob/revision/path`; research paths are relative to this documentation repository.
- `unknown_fields` and `assessment` explain the limits of each interpretation and support claim. An empty unknown list describes only the bounded entry, not all variants of its label.
- `evidence_refs` resolve to research, source or test entries in the top-level `evidence` list. A note explains what each source establishes.
- `fixture_ids` resolve to `dispatch_checks` IDs. For version 1 these are recorded dispatcher observations, not a general fixture contract or a claim of correct expected semantics. Exact inputs, provenance and projected output (`decoded`, plugin, level, raw fields and residual text) are stored together. Future reference fixtures can build on these IDs without discarding provenance.

The Jetstar example replaces apparent CAP/FO identifiers with `REDACTED` and says so in its provenance. The OOOI sample converts a research page's displayed `\r` into CRLF and records that normalization. The checksum-only FPN example comes from an existing decoder test, not an observed flight capture. No sample normalization is implicit.

## Validate changes

Python 3.10 or newer is required. From the repository root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python scripts/validate_catalog.py
.venv/bin/python -m unittest discover -s scripts -p 'test_*.py'
python3 scripts/audit_repository.py
```

The JSON Schema checks required fields, enums, structure and nonempty evidence lists. The validator additionally rejects duplicate IDs, dangling evidence/sample references, missing research files, missing evidence for research/implementation paths, mismatched source revisions and samples assigned to the wrong label. Tests exercise rejection cases and the many-to-many relationships. CI runs these checks without a decoder checkout or live capture service. Dependency installation requires package access; validation itself makes no network calls.

To reproduce all 12 recorded observations against source, use a trusted, clean decoder checkout at the catalog revision with its development dependencies already installed:

```sh
.venv/bin/python scripts/validate_catalog.py --decoder /path/to/acars-decoder-typescript
```

This optional command runs Node and the decoder checkout's `ts-node` against `lib/MessageDecoder.ts`, rather than using a possibly stale `dist` build. It checks decoder evidence paths and compares dispatcher output with the stored observations. It refuses a dirty or different source revision and never rewrites the catalog. Review any changed result before deliberately editing an observation or revision; schema validation alone does not establish protocol correctness.

## Extending the catalog

Add a format only when its boundaries and supporting evidence can be described. Reuse a label across entries for distinct payload layouts; use multiple labels within an entry when source or captures establish a shared family, explaining which combinations were actually checked. Include the wildcard path when relevant. Record unknowns rather than guessing values or declaring unsupported formats from missing standalone plugin names.

Human-readable indexes can be generated once the catalog structure stabilizes. Registration totals are not a support percentage and must not be used to calculate one.
