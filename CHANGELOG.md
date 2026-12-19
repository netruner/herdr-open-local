# Release notes

## 2.0.0-rc.6 - 2026-12-19

- Transfer remote worker responses in bounded, checksum-verified frames so HTML
  bundles, videos and downloads within the existing 25 MB limit survive hc's
  8 MiB stdout cap. A changing source or incomplete response reports a transfer
  error. Frames re-read the source without creating remote temporary files.
- Identify the remote session folder and offer copying its path instead of
  unsupported Open, Finder and Quick Look actions. Skip it in bulk downloads.

Verified on macOS with a remote Mac: an approximately 12 MB HTML page and its
24-file bundle, PNG transfer, and a 13 MB video transfer and download. Copied
files matched the source SHA-256 checksums. Opening the HTML from the live panel
in Safari passed, followed by user acceptance. Windows and Linux desktop checks
remain outstanding.

Existing users: download the RC6 ZIP, extract it, then run `python3 install.py`
and `python3 install.py --apply`. The installer backs up replaced files and
preserves saved items, filters and existing menu/shortcut configuration.

## 2.0.0-rc.5

First public preview for Herdr. The release includes the English and Polish panel, terminal and transcript discovery, local previews, remote file copies, filtered downloads and separate favorites for filters and individual items.

The compact toolbar keeps search and downloads in reach. Settings holds filter editing, startup behavior, imports, refresh and language selection.

Tested primarily with Codex on macOS. See [Compatibility](COMPATIBILITY.md) for the scope of Linux, Windows and other client checks.
