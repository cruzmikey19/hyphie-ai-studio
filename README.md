# Hyphie AI Studio

Open-source, local-first automation tools for independent creators and small businesses. Early development; not yet a complete AI platform.

## Hyphie Vault v0.1

A read-only file inventory and duplicate detection utility. Requires Python 3.10+; no third-party dependencies.

```sh
python hyphie_vault.py "path/to/assets"
python -m unittest discover -s tests -v
```

To save a report, redirect output to a new file outside the scanned folder:

```sh
python hyphie_vault.py "path/to/assets" > inventory.json
```

Vault reads regular files, calculates SHA-256 hashes, reports sizes and relative paths, and groups identical hashes and sizes. It does not move or delete files or contact a server. It skips dot-prefixed files and directories and symbolic links. Use on a stable folder you control, not an untrusted directory being modified concurrently. Hard links may appear as duplicates; byte totals are logical sizes, not actual reclaimable space. Matching hashes are candidate duplicates, not permission to delete anything. Reports can contain sensitive filenames; keep them private. Exit code 1 indicates partial results with scan errors; 2 indicates invalid input.

## Project status

Four inventory tests passed on Linux. Windows and macOS testing pending. Proposed next milestones: aggregate asset summaries, optional local Ollama integration, and safe organization previews.

## Contributing

Bug reports, reproducible test cases, accessibility feedback and documentation improvements are welcome. Please omit private filenames, credentials and customer data. Discuss larger changes in an issue before submitting a pull request.

MIT licensed; see LICENSE.
