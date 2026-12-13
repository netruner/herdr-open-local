# Open Local

An agent finishes a design on another machine and leaves a link called “Mobile preview”. Open Local lists the files and links it can find in that session. Point at the design to preview it, open it on your desktop, or copy its local path into another app.

![Open Local](preview.png)

## What you see

- Center a dialog 1,100 logical pixels wide and 80% of the window height. Use the Herdr theme, 19 px padding and 12 px between sections. In the example the surface is dark slate, cards are almost black, text is white and selected controls are light blue. Use the UI font at 13 px with an 18 px semibold title.
- Put the title, source machine, expanding 36 px search box, Download all, gear and close button in the first row. Show a folder button after a download succeeds.
- The second row offers All, HTML, Images, Documents, Code, Web, Other and Favorite filters. Align Saved files and Recent on the right. Only the active view has a filled accent background.
- Settings expands below the tabs, limited to 210 px with scrolling. Put startup preference, type stars, removable extensions, refresh, import, paste, language and recent history controls here.
- Use two independently scrolling columns separated by 15 px. The left column fills available space. Round each result card by 10 px, outline the selected one and show type, title, filename, actions and a star for a saved item or a dot for a visible match. Saved items include the machine name.
- The 446 px right column contains a 268 px preview, title, original location, native actions, copy options, save controls and an extension toggle when applicable. Hide this column without a selection. The footer shows hints or feedback, source and filtered count.

## How it behaves

- Start in All unless the startup checkbox is on and the user has chosen filters. Match any favorite type or extension, then require every search word in the title or location. An empty match stays empty. Clicking Favorite filters with no choices expands Settings.
- Select the first result and follow hover, clicks and arrow keys. Wait 220 ms before previewing and ignore stale selections. Render Markdown without raw HTML or remote images. Show a website hostname without requesting the page. A missing preview leaves actions usable.
- Slash focuses search. Enter opens, Space requests the native preview outside the input, Escape closes Settings before the dialog. Opening a remote document operates on a local copy. Reveal unsupported types in a file manager. Copy the original path, name, Markdown link or path of a downloaded copy.
- Save individual files and URLs across hosts. Keep recent files per host. Download all snapshots the displayed matches, skips URLs and directories, numbers duplicate filenames and reports saved, skipped and failed counts. Show progress and a folder action.
- Working, blocked, done and idle agents have the same appearance. Refresh explicitly to rescan. Import accepts conversation exports. English is the default and Polish is selectable.

## Built from

Use a standalone mod under `mods/open-local/`. No layout tree or external artwork is required. Declare the dialog, palette entry and file handler in `mod.json`. Export a GPUI View from `main.js` using gpui-kit and gpui-base. Compose vertical header, tab bar, optional settings, horizontal body and footer. Use Herdr theme, window, focus handles, scroll handles, InputState, Checkbox, TextView, timers and spawned tasks. Resolve `props().terminal` before the focused shown terminal, terminal or agent. Use `terminalRows` for selections, `pickFiles` for imports, clipboard methods on the context and `closeOverlay(props().overlay)` to exit. Avoid starting helpers during `checking()`.

Use `mod.open` for the palette and optional shortcut. The optional installer derives a new local menu from the installed menu and calls `openOverlay` with the selected terminal. Add the mod to the personal layout's link handlers for file events. In `link.js` pass the source machine, directory and path to the opener. Keep other link kinds available to Herdr.

Use `shared` and `setShared` for the filter set and startup option, local storage for language and recent paths, and conditional writes with `readTextFile` and `writeTextFile` for saved items under `appHome()/data/open-local`. Identify files by host and URL together.

Through Herdr exec, run Python 3.10+ and use hc get, read, machine ls and exec. Combine terminal text with recognized assistant records from attached logs, resume identifiers or explicit imports. Parse Markdown targets and plain URLs and paths, resolve on the source OS, put visible matches first and deduplicate. Use hc read alone for limited copy mode. Send short Python workers over stdin through the existing connection for remote discovery, previews and copies.

Use macOS open, osascript, qlmanage and sips, Linux xdg-open and optional Sushi, or Windows file associations and Explorer. Optional decoders include Pillow, pdftoppm and pypdfium2. Render static HTML locally with Node, playwright-core and Chromium, disabling page scripts and restricting asset requests to the preview directory. For selected remote loopback URLs use an existing matching OpenSSH alias and temporary local forwarding.

## Watch out

- Keep the installed folder name consistent with helper paths. Check the optional menu against the installed version and preserve existing shortcuts. Never package personal settings or transcripts.
- Limit imports to five files, JSON to 16 MB and JSONL to its last 16 MB per file. Display at most 120 results from discovery, keep 40 recent files per host and show at most 6,000 characters in text previews.
- Honor the remote preview roots. A normal remote HTML open can copy neighboring assets, including unreferenced files, within 600 files and 25 MB total. Download all copies only the selected files with a 25 MB limit per remote file. Keep the dialog open until finished.
- A terminal can hide a link destination. Do not promise universal modifier-click support. An imported transcript may be needed. Remote forwarding expires after 15 minutes. See [compatibility](COMPATIBILITY.md) for client and platform limits.

## Done when

1. Run `herdr-app check mods/open-local` and the local checks in the README. Open the palette entry and search a path containing spaces.
2. Select a remote image and confirm its preview and local copy come from the correct host. Compare Copy path with Save + copy path.
3. Favorite HTML and Images, enable startup filtering and reopen. Check both types, a no-match session and a saved item from another host.
4. Download a filtered selection with duplicate filenames and a web URL. Check both numbered files, skip count and folder action.
5. Toggle Settings twice, switch languages and confirm Escape closes Settings first. Verify the rest of the layout is unchanged.
