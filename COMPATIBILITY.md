# Open Local 2.0.0-rc.6 - compatibility

Evidence updated on 2026-12-19. This is a public preview. The system that draws the Herdr window opens the result. The terminal machine supplies files and transcripts. A model change does not affect parsing unless the client changes its output format.

RC6 fixes hc's 8 MiB stdout truncation using bounded response frames and SHA-256
verification. Regression tests cover large single files and HTML bundles,
changed sources, truncated responses and corrupted frames. On Herdr 0.1.21,
macOS to remote macOS transfers passed for an approximately 12 MB HTML page
with 24 bundle files, a PNG and a 13 MB video; local copies matched source
checksums. Video download also passed. The HTML opened in Safari from the live
panel, and the user accepted the fix. This does not certify every native action
or add live Windows/Linux desktop coverage.

RC5 compact and expanded views were rendered on macOS. Settings toggling and filter retention were tested with an in-memory store.

RC4 adds category and extension filters. Panel rendering was checked in Herdr on macOS with a test preset. Reopening with persisted selections was tested with an in-memory settings store.

RC3 was checked on macOS with a remote Mac. Reopening Favorites and downloading both a PNG and an HTML file passed in Herdr. The Linux and Windows results below cover earlier checks only.

## Host combinations

Rows are desktop systems. Columns are terminal systems.

| Desktop / terminal | macOS | Linux | Windows |
| --- | --- | --- | --- |
| macOS | Live panel and local Codex. Remote Mac tested through hc | Worker transfer tested through Lima, no end-to-end hc session | Windows path and bundle fixtures only |
| Linux | No live pair | Ubuntu ARM64 Python tests, no desktop | No live pair |
| Windows | No live pair | No live pair | Dispatch and path fixtures on macOS and Ubuntu only |

The Herdr desktop supports multiple OS families. This does not certify every mod combination. Windows assumes local drive-letter paths. UNC, WSL translation, network shares expressed as file URLs with hostnames and remote directory browsing are outside this release. Native shortcuts and Windows associations require validation on real desktops.

## Agent support

| Client | Automatic source when available | Manual option | Evidence |
| --- | --- | --- | --- |
| Codex CLI | Open rollout JSONL or explicit resume ID | JSONL | Live 0.177.4, local and remote Mac |
| Claude Code | Attached project JSONL or session metadata by PID | JSONL | Real saved logs plus synthetic PID mapping. No live session |
| Antigravity CLI | Attached transcript.jsonl or explicit --conversation ID | JSONL with MODEL / PLANNER_RESPONSE | Real saved CLI logs. No live session or IDE test |
| Gemini CLI | Attached chat file or matching resume ID | JSON or JSONL, gemini or model messages | Synthetic fixtures only |
| OpenCode | Visible terminal text | Session export JSON with messages, info.role and text parts | Synthetic fixture only. No direct database access |
| Other CLI tools | Visible URL and recognizable absolute path patterns | Compatible assistant-role JSON or JSONL | Generic parser tests. No guarantee for custom formats |

Automatic discovery depends on the client keeping the file open or exposing a recognized identifier. The panel does not guess the newest unrelated transcript. When a client hides its target behind a label, the panel needs a readable transcript or an export. Cmd-click cannot restore a destination the terminal never receives. Quoted paths, line wraps, chat truncation and uncommon Markdown may affect recognition.

## Verified and outstanding

- Verified the panel on macOS, installed without restart, using Herdr 0.1.21. Inspected Codex results and a Markdown preview. Checked native layout and menu loading.
- Ran Python smoke and regression tests on macOS and headless Ubuntu 24.04 ARM64. Ran JavaScript model tests on macOS. Verified a remote Mac PNG transfer and generated remote Mac PDF and image previews.
- Copied a synthetic HTML bundle with CSS and PNG from Linux to macOS and checked a thumbnail. Used the same Python worker over a Lima adapter. The test did not use a Linux Herdr desktop.
- Still needed before claiming full support: live Windows and Linux desktops, native picker and clipboard actions, mixed-host Herdr connections, live provider sessions beyond Codex, actual SSH forwarding, and clean installation on another user's machine.

## Reproduction checklist

1. Open a file with spaces and non-ASCII characters, a folder, a PDF, a Markdown document, a PNG and an HTTP URL. Check native app, reveal, clipboard and preview separately.
2. Repeat in a remote terminal with the same path on both machines and different contents. Verify the copied file is the remote version. Test a missing file and a disconnected host.
3. Compare a labeled Markdown link with a plain path, including an old answer. Check the detected provider in the footer. Import an export, refresh and check that another terminal's results are absent.
4. Check an existing custom key and menu for conflicts. Confirm rollback leaves the original layout intact.

## References

[Herdr](https://herdr.dev/download/) · [Open Outside](https://github.com/vtinev/herdr-setup/tree/main/packages/open-outside) · [Fleece](https://github.com/dmazlum/herdr-fleece/tree/main/app) · [On Screen](https://github.com/kerembakir/herdr-mods/tree/main/on-screen) · [Claude Code sessions](https://code.claude.com/docs/en/how-claude-code-works) · [Antigravity transcriptPath](https://antigravity.google/docs/hooks/) · [Gemini CLI sessions](https://geminicli.com/docs/cli/session-management/) · [OpenCode session export](https://opencode.ai/docs/cli/commands)
