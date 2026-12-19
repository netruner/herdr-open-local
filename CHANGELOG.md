# Release notes

## Unreleased

- Transfer remote worker responses in bounded, checksum-verified frames so HTML
  bundles, videos and downloads within the existing 25 MB limit survive hc's
  8 MiB stdout cap. A changing source or incomplete response reports a transfer
  error. Frames re-read the source without creating remote temporary files.
- Identify the remote session folder and offer copying its path instead of
  unsupported Open, Finder and Quick Look actions. Skip it in bulk downloads.

## 2.0.0-rc.5

First public preview for Herdr. The release includes the English and Polish panel, terminal and transcript discovery, local previews, remote file copies, filtered downloads and separate favorites for filters and individual items.

The compact toolbar keeps search and downloads in reach. Settings holds filter editing, startup behavior, imports, refresh and language selection.

Tested primarily with Codex on macOS. See [Compatibility](COMPATIBILITY.md) for the scope of Linux, Windows and other client checks.
