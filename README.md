# Open Local for Herdr

**Open files from a remote coding session on the computer in front of you.**

Your agent just made three HTML mockups on another machine. Open Local puts them in one searchable panel. Preview each one, open it in your local browser, or download the whole selection to compare later.

![Open Local showing a remote session, file results and an HTML preview of an alpine travel site](preview.png)

*Herdr on macOS with sample files. The panel follows your theme.*

[Download the preview release](https://github.com/netruner/herdr-open-local/releases/tag/v2.0.0-rc.6) · [Compatibility](COMPATIBILITY.md) · [Build recipe](RECIPE.md) · [Po polsku](INSTRUKCJA.md)

## What you can do

| When you need to… | Try this |
| --- | --- |
| Find a link buried in a long answer | Search the current terminal and supported assistant transcripts by title or path. |
| Send a file to another desktop app | Choose **Save + copy path** on a remote file. Paste the local path into the app. |
| Keep the original reference | Copy its source path, filename or Markdown link. |
| Review just the designs | Favorite HTML and Images or a specific extension. Reuse those filters in other sessions. |
| Keep one result handy | **Save item** remembers that file or link with its source machine. |
| Collect a set of deliverables | **Download all** saves the filtered files in a new folder under Downloads. |

**Public preview · 2.0.0-rc.6.** Fixes remote files failing to open or download with an “Unterminated string” JSON error when hc cuts large responses at 8 MiB. The most thoroughly tested setup is Codex CLI on macOS with a local or remote Mac. Windows, Linux and other clients have partial coverage. Read the [test matrix](COMPATIBILITY.md) before relying on a particular combination.

## Quick start

Download and extract the [release ZIP](https://github.com/netruner/herdr-open-local/releases/download/v2.0.0-rc.6/Open-Local-2.0.0-rc.6.zip). Review the files before installing. The mod reads terminal text and supported session files, runs local programs and can transfer files through your existing Herdr connection. See [Data and scope](#data-and-scope).

Use a running Herdr desktop app with a personal clone of a layout, the herdr-app and hc commands in PATH, and Python 3.10 or later. Herdr 0.1.21 on macOS is the reference build. Run the following in the extracted directory. On Windows substitute py -3 for python3. Set HERDR_APP_HOME if your installation uses a different config directory.

    python3 install.py --menu --shortcut
    python3 install.py --menu --shortcut --apply

The first command lists proposed files. Only --apply writes changes. There is no network installer. It snapshots existing files in the Herdr backups folder and validates installed mods. If a custom menu or shortcut conflicts, omit the corresponding flag. The panel remains accessible through the command palette. The optional menu is generated locally from the shipped menu when its structure matches. No copy of Herdr's shipped menu is included.

Remote sessions need Python 3.10+ on the remote computer for file transfer and transcript discovery. No mod installation is needed there. If Python cannot start locally, a basic screen-only copy view may still be available through Herdr.

Open the command palette and choose **Open Local - Files, links and previews**. The optional shortcut is **⌘⇧O** on macOS or **Ctrl+Shift+O** on Windows and Linux. If you only want the panel, copy the folder `mods/open-local` into your Herdr mods directory without overwriting an existing installation. The installer also registers the file link handler.

## Use

### Updating an existing installation

There is no automatic updater. Close the Open Local panel, extract the new ZIP
to a new folder, and run these commands from its `herdr-open-local` directory
while Herdr is running:

    python3 install.py
    python3 install.py --apply

On Windows use `py -3` instead of `python3`. The first command shows the plan;
the second backs up and replaces changed mod files. Saved files, filters,
language preference, recent history and existing menu/shortcut configuration
remain in your Herdr profile. Reopen Open Local after installing. You do not
need to install anything on the remote computer.

### Working with files

**Download all** saves the filtered list to a new Open Local folder in Downloads. Keep the panel open until the summary appears, then select **Show folder**. Each host/path pair is copied once. Name collisions get numbered. Web addresses, directories and symbolic links are skipped. HTML is copied alone. The remote limit is 25 MB per file.

Open **⚙ Settings** to edit favorite categories, change startup behavior, refresh, import, paste, switch languages or clear recent files. Esc collapses settings first, then closes the panel.

Toggle a category in Settings or add a specific extension such as .png from the preview. **Favorite filters** shows entries in the current conversation matching any selected category or extension. Toggle a category off or remove an extension with × in Settings. Enable **Start with favorite filters** to apply this set on opening. With no filters selected the panel opens All. A configured set can have zero matches. **Save item** keeps a specific file or link in **Saved files** across hosts, independently of filters. Import shows all results and refresh preserves the active filter.

- Cmd Shift O on macOS or Ctrl Shift O on Windows and Linux when installed with --shortcut. Shift + right-click a terminal and select Open Local when installed with --menu.
- Hover or use the arrow keys to select. Press Enter to open. Use slash to search. Paste reads the clipboard only when clicked. The dot marks a screen match. Matches use text and can be ambiguous.
- Copy the original path, the name or a Markdown link. On remote files Save + copy path puts the downloaded path on the clipboard. Move permanent copies out of the system cache.
- Import opens a local JSON or JSONL picker. In a remote tab, enter a full path on that host in the search bar and click Import. Refresh returns to automatic detection. Import reads the file at that location and combines results with the terminal screen. Use absolute target paths from the original host.
- Space invokes Quick Look on macOS, GNOME Sushi if available on Linux, or file manager selection on Windows. Some file types are revealed in the file manager instead of launched. The OS association determines the viewer outside macOS.
- For a remote localhost URL with an explicit port, SSH opens a temporary loopback forward for up to 15 minutes. This requires an already trusted, noninteractive OpenSSH alias matching the Herdr machine name and SSH host. The port changes. A forwarded address can break strict redirects and origin checks. This feature is experimental.

## Optional preview dependencies

Text and code need only Python. macOS uses sips for images and the first PDF page. Other systems can use Pillow and either pdftoppm or pypdfium2 with Pillow. Install these for the Python used by the source machine. A small PNG needs no extra decoder. Windows open-file discovery can use psutil.

For static HTML previews, install Node.js and Chrome locally. Install playwright-core in the runtime directory below the actual Herdr app home. From that home run the following optional command. It fetches the package from npm.

    npm install --prefix data/open-local/runtime --ignore-scripts --no-audit --no-fund playwright-core@1.58.2

OPEN_LOCAL_CHROMIUM can specify a trusted Chromium executable. Previews disable page scripts and route requests to local assets under the page directory. A saved QA screenshot can be used for dynamic pages. Automatic web previews never fetch HTTP pages. Opening a page explicitly uses a normal browser with its own behavior.

## Data and scope

The mod reads the chosen terminal screen and foreground process metadata, then inspects attached transcript paths or a manually selected export. An agent process can have multiple conversations open. It parses assistant text only from known records. Visible terminal text can also include user input and command output. JSONL reads are limited to the last 16 MB per file. JSON exports above 16 MB are rejected. At most 120 distinct results are displayed. No telemetry or provider API requests are included.

The source computer runs short Python helpers using hc exec over the selected Herdr connection. Remote hover can transfer preview text, image bytes, a PDF thumbnail or static HTML. Remote preview roots default to Documents/Codex, Projects, projects and work under the remote home. OPEN_LOCAL_PREVIEW_ROOTS adds directories using the OS path separator. Explicit file downloads have a separate 25 MB and 600-file limit. Opening or caching a remote HTML file includes matching static files from its directory tree, even if they are not linked by the page. Only use this with trusted bundles. No remote directory sync or writeback is provided.

The installer merges existing favorites once into data/open-local/favorites.json. Recent paths remain local to each host (40 entries). Recent excludes web links. Avoid favoriting private URLs. Thumbnails are cached under data/open-local/thumbs with cleanup on subsequent previews after 24 hours. Copies created by Open persist in the OS cache under Herdr-Open-Local or herdr-open-local. Remove them when no longer needed.

## Local checks and rollback

Remote responses are transferred in frames below hc's 8 MiB stdout limit and
verified by SHA-256. The existing 25 MB file/bundle limit still applies. Large
responses require repeated reads; if the source changes, retry once it is stable.
Remote session folders offer path copying; select a file to open or download it.

    python3 -B tests/verify.py
    python3 -B tests/test_v2.py
    node tests/test-model.mjs
    node tests/test-filter-panel.mjs
    python3 -B tests/test_downloads.py
    python3 -B tests/test_transport.py
    herdr-app check mods/open-local

To roll back, restore the previous open-local folder from the printed backup. Remove only the new menu, key and link handler entries if added during installation. Restore any earlier personal menu. Compare the backed-up layout and keys with current files to retain unrelated changes. For a first installation, remove the new mod folders after undoing their references. Do not copy backups or personal state into a release.

## Feedback and forks

[Open an issue](https://github.com/netruner/herdr-open-local/issues) with your desktop OS, terminal OS, Herdr version and a small example. Please replace private paths and conversation content with sample data.

Open Local is an independent community mod. The [MIT License](LICENSE) lets you use, modify, share and sell your own version. Keep the copyright and license notice with copies or substantial portions of the software.

If Open Local saved you a few trips between machines, you can [buy me a NeuroCoffee ☕](https://www.buymeacoffee.com/netruner80b).
