# 📜 Changelog

All notable changes to the **Drive Photo & Video Gallery** project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.8.2] - 2026-12-14

### Added
* **Chunked WebP Thumbnail & Chapter Packs (`pack_*.js` & `chpack_*.js`):**
  * Packed both main thumbnails (`35` items per `pack_*.js`) and video chapter previews (`60` chapters per `chpack_*.js`) into WebP `.js` chunks with `IntersectionObserver` lazy loading and LRU eviction, eliminating thousands of loose `.jpg` files in `thumbs/`.
* **Random Sort Order (`🎲 Random`):**
  * Added a **Random** sort option next to Newest and Oldest for exploring media; clicking again reshuffles.
* **Search Autocomplete Dropdown:**
  * Typing in the top search bar now shows matching People and Tags with item counts; clicking a suggestion jumps to Timeline with that filter applied.
* **3-Way Tag Case Toggle (`Original | Aa Capitalized | ALL CAPS`):**
  * Replaced the 2-way caps toggle with a 3-way text case selector on the Tags page and side filter panel (`Aa Capitalized` by default).
* **Lightbox Slideshow Autoplay (`▶ Slideshow` / `⏸ Pause`):**
  * Added an autoplay slideshow button and speed selector (`3s | 5s | 8s | 12s`) to the lightbox topbar; photos advance on timer while videos advance on `ended`.
* **Folder & Subfolder Exclusions (`Gallery.txt` `Exclude:`):**
  * `Gallery.txt` now supports `Exclude:` lines for folders, subfolder paths (e.g. `Test Media/Original Camcorder DVD Disc Images`), or filenames; the setup GUI lists `Gallery.txt`, `People.txt`, `Videos.txt`, and highlights excluded folders.
* **`Example Files/` & Version-Stamped Extraction (`v1.8.2`):**
  * Bundled `Example People.txt`, `Example Videos.txt`, and `Example Gallery.txt` into `[Gallery Data]\Example Files\` and stamped extracted assets with `v1.8.2` so outdated files auto-refresh on update.
* **Extra Desktop Tools (`Extra Tools/`):**
  * Added standalone helper scripts `Tool - Family Tree Editor.py` (visual editor for `People.txt`) and `Tool - Custom Avatar Manager.py` (preview, crop, and export custom portraits to `Custom Avatars/`).
* **Tabbed Gallery Guide (`How to Use | Make Your Own | FAQs | Advanced Features`):**
  * Reorganized the in-app `?` / `ℹ` help modal into four scannable tabs with dedicated config examples and a link to the GitHub repository.
* **Tags Page Toggles:**
  * Added **🎨 Colors** (deterministic pastel tag colors), **🔠 ALL CAPS**, and **📏 Scale by Amount** toggles on the Tags page.
* **People & Tree Filter Box:**
  * Added a centered filter/highlight search box (with active highlight and `✕` clear button) to both the People Grid and Family Tree views.
* **Lightbox Mouse Wheel Mode Toggle (`🔍` / `⇅`):**
  * Added a persistent toggle in the lightbox topbar to switch mouse wheel scrolling between zooming and browsing next/previous images.
* **"Where to Find This File" Modal (`📁`):**
  * Replaced "Open Containing Folder" and "Open Original File" with a clean modal showing the folder path from `Gallery Root` and exact filename.
* **`build_gallery.py` Metadata Detection:**
  * Setup/update summary card now detects and displays `People.txt` and `Videos.txt` when present.

### Changed & Improved
* **Responsive Top Toolbar:**
  * Added a hover vertical **⤢ Size** slider, a **⚙ Sorting ▾** dropdown for narrow screens, `Square`/`Mosaic` icons with labels at full width, and progressive hiding of count badges on very narrow displays.
  * Automatically hides **Videos**, **People**, and **Tags** tabs (and **Filters** button) when no matching items exist.
* **Large Gallery Performance & Timeline Rail:**
  * Added progressive section/chunk rendering for galleries over 250 items and hidden date tags (`data-tl-*`) so the Timeline Rail works under **Year**, **Day**, **Month**, and **None** groupings.
* **Family Tree Layout & Controls:**
  * Updated generation assignment so spouses and siblings always share a row and in-laws align above their children.
  * Moved **Grid / Family Tree** and **All People / In Photos** toggles into the top toolbar, pinned `.ft-toolbar` to the top, and moved **← Back to Tree** inside the top-left corner of the tree canvas.
* **Updated Defaults & UI Polish:**
  * Set default timeline grouping to **Year**, default folder tree to **contracted**, default Tags to **Pastel + Scale by Amount + Aa Capitalized**, and default People view to **Family Tree**.
  * Removed the redundant **Grid** mode from the Videos tab.
  * Redesigned the lightbox topbar (`Scroll: Zoom | Next / Prev`, `▶ Slideshow`, `Print`, `Find File`, `Details`) with cohesive dark rounded buttons and crisp SVG icons, and reset viewport scroll when switching tabs.
  * Updated Print (`@page { margin: 0; }`) to suppress browser headers/footers, and removed the purple circle behind the `✨` AI Edit badge.

---

## [1.8] - 2026-12-06

### Added
* **Optional People Bios & Lifespans (`People.txt`):**
  * `build_gallery.py` now parses an optional `People.txt` in `[Gallery Data]` (or auto-moves one from the drive root during setup) supporting `[Person Name]` blocks with `Born`, `Died`, and `Note` (`Bio` / `Description`).
  * People cards display subtle birth/death years (4-digit year on thumbnails, full dates in bio panels) and an `ℹ` info button, while filtering the Timeline to a single person shows a subtle bio banner at the top.
* **Interactive Family Tree (`👥 Grid | 🌳 Family Tree`):**
  * When relationship fields (`Spouse`, `Parents` / `Mother` / `Father`, `Children`) are present in `People.txt`, the People tab unlocks a generational Family Tree with bidirectional relationship normalization and support for 0-photo ancestors.
  * Features **parent-aligned subtree layout**, staggered color-coded SVG family buses, **Auto-Fit** (`⊡ Fit`) + zoom controls (`−` / `100%` / `+`), drag-to-pan, and a **Focus Branch** mode with a sticky side bio & family panel and `← Back to Full Tree` button.
  * Clicking **More Info & Tree** on a person's timeline banner (or **Family Tree** in their bio modal) jumps straight to their **Focus Branch**.
* **DVD & Video Register (`Videos.txt`) & `📀 DVDs` View:**
  * Added support for `Videos.txt` (`[filename.mp4]` blocks with `DVD`, `Chapter`, `Date`, `Title`, `Description`, `People`, `Tags`, `Thumb`), unlocking a **📀 DVDs** mode in the Videos tab alongside **Timeline**, **Grid**, and **Detail** (all keeping the left timeline rail visible).
* **People Last-Name Alphabet Rail:**
  * When sorting People by **Last Name**, a quick-jump `A–Z` alphabet rail appears on the left edge of the screen.
* **`embed_mp4_metadata.py` Smart Skip Option:**
  * Added an option in `embed_mp4_metadata.py` to check and skip MP4 files whose embedded metadata already matches, reducing unnecessary re-tagging.

### Changed & Improved
* **Expanded `Make Your Own Drive Gallery Instructions.txt` & `build_gallery.exe`:**
  * Added step-by-step documentation for all advanced features (`People.txt` bios, Family Tree relationships, `Videos.txt` descriptions/DVD chapters, video people tagging, and custom avatars) both in the standalone instructions file and embedded inside `build_gallery.exe`.

---

## [1.7] - 2026-11-23

### Added
* **Multi-Person Filtering ("Two-Person Tagging"):**
  * Selecting people in the right filter sidebar now toggles multiple selections (`activePeople`), filtering the gallery to photos and videos where **all** selected people appear together, with individual removable chips in the filter bar.
* **Lightbox Print Button (`🖨` / `P`):**
  * Added a print button to the top lightbox controls (and `P` keyboard shortcut) that opens the full-resolution photo in a clean, print-ready window.
* **Camera & Exposure EXIF Metadata:**
  * `build_gallery.py` now extracts optional camera model, focal length, aperture (`f/`), shutter speed, and ISO from EXIF (via `pyexiv2` or Pillow fallback) and displays them alongside resolution and file size in the lightbox footer.
* **3-Level Lightbox Details Toggle (`Full` | `Simple` | `Hide`):**
  * Replaced the single collapse button with a persistent **Full | Simple | Hide** segmented toggle (also cycled via `ℹ` / `I`):
    * **Full:** Date, folder, `# of #`, resolution, file size, camera details, AI Edit/comment, people, and tags.
    * **Simple:** Date, folder, `# of #`, and people.
    * **Hide:** Collapses the footer and keeps a floating `# of # • ▲ Show Details` pill in the bottom-right corner.

### Changed & Improved
* **First-Run Setup & Self-Cleanup:**
  * Improved the standalone GUI builder / launcher (`Create Gallery.exe` / `.pyw`) self-deletion flow after first-run initialization and widened the `Make Your Own Drive Gallery Instructions.txt` layout.

---

## [1.6] - 2026-11-19

### Added
* **People First/Last Name Sorting & Family Grouping:**
  * Replaced generic name sorting on the People screen with **First Name** and **Last Name** options.
  * When sorted by **Last Name**, people are automatically grouped into sections by family last name (with single-word names grouped under **Other (Single Name)**).
* **Filter Sidebar Sorting:**
  * Added compact sort controls to the right filter sidebar for both **People** (`Count | First | Last`) and **Tags** (`Count | Name`), synced with the full People/Tags pages.
* **"Tagged Only" People Filter:**
  * Added a **👤 Tagged Only** toggle button in the header to filter the gallery down to only photos/videos with people tagged.
* **`AIEdit` Thumbnail Badge & Lightbox Notice:**
  * Photos tagged `AIEdit` now display a compact circular `✨` badge on the thumbnail and an **AI Edit** notice in the lightbox details panel.
* **Pre-Scan Count & Live Progress Bar:**
  * `build_gallery.py` now counts total photos and videos to scan before confirmation and displays a 44-character progress bar (`[...] XX% (n/total)`) while indexing.

### Changed & Improved
* **Evenly Distributed Header & Larger Search Box:** Enlarged the search bar (up to `380px`) and centered it between the middle controls and the right-hand Filters/Fullscreen buttons.
* **Friendlier Indexer UX & Large-Image Support:**
  * Softened the missing library prompt into a friendly **HELPER LIBRARIES SETUP** dialog.
  * Updated update mode prompt to `"Are you ready to update the gallery [Y/n]:"`, added a color-coded summary box (photos, videos, people, tags, folders), and kept the window open on completion.
  * Simplified setup output to `[*] Initializing Drive Gallery structure...` and disabled Pillow's `MAX_IMAGE_PIXELS` limit so high-resolution panoramas and flatbed scans process without `DecompressionBombWarning`.

---

## [1.5] - 2026-11-18

### Added
* **Mosaic View (Justified Rows):**
  * Added Google Photos-style justified rows layout (`Mosaic`) as the default gallery view, storing `w` and `h` dimensions in `gallery_data.js` for zero-jump rendering.
  * Simplified the aspect toggle to **Square | Mosaic** (removed **Full** view) and increased the thumbnail size slider max to `600px`.
* **Lightbox Two-Way Face Highlighting:**
  * Hovering a person's face in the lightbox draws a box and name pill over their face while highlighting their chip at the bottom; hovering a person's chip at the bottom highlights their face in the photo.
* **EXIF Library Check & Install Prompt:**
  * Added startup check in `build_gallery.py` for `Pillow` and `pyexiv2`, prompting to install missing libraries via `pip` when running as Python source, plus a notice if `ffmpeg`/`ffprobe` is missing.

### Changed & Fixed
* **Full-Height Lightbox Side Navigation:** Replaced the small circular prev/next arrows with full-height edge click zones while keeping click-off-to-close on the backdrop.
* **EXIF & Oldest Filesystem Date Fixes:** Fixed Pillow EXIF Sub-IFD (`0x8769`) lookup for `DateTimeOriginal` and updated the filesystem date fallback to use the oldest of modified (`st_mtime`) and created (`st_ctime`) timestamps.
* **Header, People & Assets Cleanup:** Removed the redundant `Drive Gallery` header title text, removed the duplicate hover edit button on People cards, added `onerror` fallback to scanned avatars when `localStorage` overrides are stale, consolidated icons into `.gallery-app/assets/`, and made `build_gallery.py` remove itself from the drive root after first-run setup.

---

## [2.3.0] - 2026-11-13

### Added
* **Single-Avatar-Per-Person Indexing & On-Demand Square Cropper:**
  * Replaced bulk pre-cropping of every detected face in every photo with a lean, single-avatar-per-person indexing model.
  * `build_gallery.py` now crops **at most ONE default avatar per person** (or respects custom overrides in `Custom Avatars/`), reducing `.gallery-app/avatars/` from hundreds or thousands of files down to 1 image per person.
  * Metadata face regions are stored as lightweight normalized coordinates `[cx, cy, rw, rh]` in `gallery_data.js` without generating extra files on disk.
  * Clicking **Change Photo** on any person opens a scrollable photo browser of all images they appear in; selecting any photo opens the interactive **Square Selection Box Cropper** (`✂️ Crop Face`), automatically pre-centered and zoomed onto their face when metadata coordinates exist.
  * Added **💾 Download** in the cropper to export a 400×400 JPG (`{PersonName}.jpg`) for easy placement into `.gallery-app/Custom Avatars/`.
* **Standalone EXE Builder Script (`.gallery-app/build_exe.bat`):**
  * Added a 1-click Windows batch script to recompile `build_gallery.py` into both `.gallery-app/Create Gallery.exe` and `.gallery-app/build_gallery.exe` via PyInstaller whenever needed, automatically cleaning up temporary build artifacts.

### Changed & Improved
* **Larger, Easier-to-Use Thumbnail Size Slider:**
  * Doubled the thumbnail size slider width (`60px` → `120px`), added a `6px` track and `16px` thumb handle, and wrapped it in a bordered pill container.
* **More Obvious Active Filters & Clear Button:**
  * Moved **`✕ Clear Filters`** directly alongside the active filter chips instead of the far-right edge, styled as a clear red pill button.
  * Highlighted the active filter bar with a subtle blue tint (`🔍 Active Filters:`) so it is immediately noticeable.
  * Enhanced the empty-state screen to explicitly list which active filters are hiding photos alongside a prominent **`✕ Clear All Filters`** button.

---

## [2.2.0] - 2026-11-13

### Added
* **Self-Contained Embedded Icons & Multi-Resolution ICO Synthesis:**
  * Embedded base64 payload of the official application favicon (`EMBEDDED_FAVICON_B64`) directly inside `build_gallery.py`.
  * On clean or empty drives where only `build_gallery.py` (or `Create Gallery.exe`) is present, setup automatically provisions `favicon.png` and `app_icon.png` into `.gallery-app/`.
  * Utilizes Pillow to synthesize multi-resolution icon files (`drive_icon.ico` and `app_icon.ico` at 16x16, 32x32, 48x48, and 64x64) and copies `drive_icon.ico` to the drive root for `autorun.inf`.
* **Friendly, Colorized Confirmation Dialogs:**
  * Redesigned console prompts for both **First Time Setup** and **Update** modes with clean ANSI color styling (Cyan, Green, Yellow, Blue) and clear non-destructive reassurance.
* **Standalone Windows Executable (`Create Gallery.exe`) & Dual-Engine Auto-Extraction:**
  * Compiled standalone executable bundled with `drive_icon.ico`, Pillow, pyexiv2, and the embedded gallery web app, installing both `build_gallery.exe` and `build_gallery.py` into `.gallery-app/`.
  * Implemented `sys.frozen` drive path resolution and UTF-8 Windows console safeguards.

---

## [2.1.0] - 2026-11-12

### Added
* **Custom People Avatars & Face Cropping:**
  * Interactive manual avatar cropper (`✂️ Adjust`) with drag-to-pan and zoom slider.
  * Permanent thumbdrive avatar overrides via `.gallery-app/Custom Avatars/{PersonName}.jpg`.
* **Timeline Decade Hierarchy & EXIF Orientation Normalization:**
  * Dynamic decade/year/month rail and automatic `ImageOps.exif_transpose` thumbnail rotation.
* **Automated Cache Purging:**
  * `purge_unused_assets()` automatically cleans orphaned thumbnails and avatars.
