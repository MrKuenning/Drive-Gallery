<p align="center">
  🚀 <strong><a href="https://mrkuenning.github.io">Explore more apps &amp; tools in the MrKuenning App Portfolio →</a></strong>
</p>

# Drive Photo & Video Gallery

<p align="center">
  <img src="DRIVE_ROOT/%5BGallery%20Data%5D/assets/icon.png" alt="Drive Photo & Video Gallery Logo" width="128" />
</p>

A portable, 100% offline photo and home video gallery that turns any thumbdrive or media folder into a fast, searchable browser experience without modifying your original files.

![Version](https://img.shields.io/badge/Version-1.8.2-blue?style=flat)
![Language](https://img.shields.io/badge/Runtime-Python%203.8%2B%20%7C%20HTML5%2FJS-blue?style=flat)
![UI](https://img.shields.io/badge/UI-PyQt6%20%7C%20Vanilla%20JS-purple?style=flat)
![Engine](https://img.shields.io/badge/Engine-Pillow%20%7C%20pyexiv2%20%7C%20FFmpeg-green?style=flat)
![Platforms](https://img.shields.io/badge/Platforms-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey?style=flat)

---

## 🖼️ Main Screenshot

<p align="center">
  <img width="820" alt="Drive Photo & Video Gallery — Main Timeline View" src="https://github.com/user-attachments/assets/a1be805d-17db-442e-aff9-bc7ba6894710" />
  <br>
  <em>Standalone offline gallery running directly in any web browser with zero server or setup.</em>
</p>

---

## ✨ Key Features

* **Browse by Time, Folders, or Videos:** Jump across decades, years, and months on the timeline rail, explore your original folder layout, or switch to a dedicated videos and DVD chapters view.
* **Find Anyone & Explore Your Family Tree:** Automatically groups tagged people into portrait cards, lets you filter to photos where specific people appear together, and builds an interactive multi-generation family tree with bios and dates.
* **Instant Search & Keyword Tags:** Type in the search bar for live people and tag suggestions, combine multiple filters at once, or browse a colorful tag cloud to jump straight to matching memories.
* **Full-Screen Viewer & Slideshow:** Zoom and pan around high-resolution photos, switch the mouse wheel between zooming and browsing, run an automatic slideshow, print cleanly, or look up where a file lives on your drive.
* **Safe & Portable:** Drop one setup tool onto any USB drive or media folder—your original photos and videos are never altered, and the gallery opens offline on any computer.

<p align="center">
  <img width="780" alt="People Portraits Grid View" src="https://github.com/user-attachments/assets/aa5b5b21-497a-485d-9039-862de3b2a3c5" />
  <br>
  <em>People Portraits grid with automatically cropped faces and photo counts.</em>
</p>

<p align="center">
  <img width="780" alt="Interactive Family Tree View" src="https://github.com/user-attachments/assets/46af959a-d509-4c43-803a-52dea0f82e61" />
  <br>
  <em>Interactive Family Tree with zoom, pan, and click-to-focus lineage.</em>
</p>

<p align="center">
  <img width="780" alt="Keyword Tags Cloud View" src="https://github.com/user-attachments/assets/b6224c10-04f5-4f48-bec1-1ae201a40aa2" />
  <br>
  <em>Keyword Tags cloud with pastel colors and frequency scaling.</em>
</p>

<!-- TODO: Add screenshot of Fullscreen Photo/Video Viewer (Lightbox) with topbar controls & slideshow -->

<!-- TODO: Add screenshot of Videos & DVD Chapters view -->

---

## 🚀 Quick Start

### Prebuilt Release (Windows — No Installation Needed)
1. Download **`Create.Gallery.exe`** from **[GitHub Releases](../../releases)** and copy it to the root of your USB drive or media folder.
2. Double-click **`Create.Gallery.exe`** to open the setup wizard and review detected folders.
3. Click **Create Gallery** — it indexes your media without touching any originals, sets up `[Gallery Data]/`, and cleans up the setup file from the root automatically.
4. Double-click **`Open Photo Gallery.html`** in the drive root anytime to open your gallery in any browser.

| 1. Drop `build_gallery.exe` on Drive | 2. Detect Media Folders |
| :---: | :---: |
| <img width="420" alt="Drive root before building gallery" src="https://github.com/user-attachments/assets/ca4f56c3-f9c3-4e07-95eb-514e8315d81d" /> | <img width="420" alt="Create Gallery Wizard detecting folders" src="https://github.com/user-attachments/assets/8a7222b8-24f1-4560-85d1-5db7dd284a91" /> |
| **3. Indexing Photos & Metadata** | **4. Setup Complete Summary** |
| <img width="420" alt="Wizard indexing photos" src="https://github.com/user-attachments/assets/3e2d6b83-9caf-4c09-bac7-882cd700fa82" /> | <img width="420" alt="Completed wizard summary" src="https://github.com/user-attachments/assets/ac0f3643-9eee-44ff-9f7c-9a14c66d2e98" /> |

<details>
<summary>Install and Run from Source (Windows / macOS / Linux)</summary>

**Requirements:**
- **Python 3.8+**
- **FFmpeg** *(optional, for video & chapter thumbnails — `imageio-ffmpeg` can be installed automatically via pip)*

**Steps:**
1. Clone the repository or copy `DRIVE_ROOT/[Gallery Data]/build_gallery.py` to the root of your media drive:
   ```bash
   git clone https://github.com/MrKuenning/Drive-Gallery.git
   ```
2. Install Python dependencies (or let `build_gallery.py` offer to install missing packages automatically on first run):
   ```bash
   pip install Pillow PyQt6 pyexiv2 imageio-ffmpeg
   ```
3. Run the builder from your media drive root:
   ```bash
   python build_gallery.py
   ```
   *(Pass `--yes` for non-interactive CLI mode, or `--watch` to auto-rebuild when files change.)*
4. Double-click **`Open Photo Gallery.html`** to launch the gallery.

</details>

---

## 📖 Usage Guide

### 1. Browsing by Timeline, Folders & Videos
* **Timeline:** Use the left decade/year/month rail to jump to any date. Switch between **Newest**, **Oldest**, or **Random** (click again to reshuffle), toggle **Square / Mosaic** layout, and group by **None**, **Day**, **Month**, or **Year** (defaults to `Year`). Hover **⤢ Size** to adjust thumbnail size.
* **Folders:** Browse your drive's original directory tree. Folders start contracted; use **⊞ Expand All** or **⊟ Contract All** to navigate quickly.
* **Videos:** Switch between **Timeline**, **Detail**, and **📀 DVDs** (when DVD chapters are configured in `Videos.txt`). Empty tabs (Videos, People, Tags) hide automatically when no matching items exist.

<!-- TODO: Add screenshot of Folder Tree Browser -->

<!-- TODO: Add screenshot of Videos & DVD Chapters view -->

### 2. Searching & Filtering
* Type in the top search bar to see live **People** and **Tags** suggestions with item counts (clicking a suggestion jumps to the Timeline with that filter applied), or keep typing to match filenames, titles, folders, and comments.
* Click **👥 Filters** to open the side panel. Enable **Allow Multiple filters** on the active filters bar to combine multiple people and tags together.

<!-- TODO: Add screenshot of Search Autocomplete dropdown and Active Filters sidebar -->

### 3. Viewing Photos, Zooming & Slideshow
Click any thumbnail to open the fullscreen viewer:
* **Mouse Wheel Mode (`Scroll: Zoom | Next / Prev`):** Toggle whether scrolling zooms in/out (up to 600%) or steps through images.
* **Slideshow (`▶ Slideshow`):** Auto-plays photos at `3s`, `5s`, `8s`, or `12s` intervals and waits for videos to finish before advancing.
* **Shortcuts & Tools:** Drag to pan, double-click to toggle zoom, `←` / `→` to step, `F` for fullscreen, `P` to print cleanly, `📁 Find File` to see the exact folder path from `Gallery Root`, and `I` to cycle details (`Full | Simple | Hide`).

<!-- TODO: Add screenshot of Fullscreen Photo/Video Viewer (Lightbox) with topbar controls -->

### 4. People, Bios & Family Tree (`People.txt`)
* Click **👤 People** to view the **🌳 Family Tree** (default when relationships exist) or switch to **👥 Grid** in the top toolbar.
* Use the centered filter box to narrow the Grid or highlight matching people in the Family Tree, and click any person in the tree to focus on their branch (`← Back to Tree` returns to the full view).

### 5. Keyword Tags
* Click **🏷️ Tags** to browse the tag cloud. Toggle **🎨 Colors** (pastel tints), **Text Case** (`Original | Aa Capitalized | ALL CAPS`), **📏 Scale by Amount**, and sort order (**📊 By Amount** or **🔤 By Name**).

### 6. Updating & Extra Tools
* Whenever you add or reorganize media, run **`[Gallery Data]/Update Gallery.bat`** (or `build_gallery.exe` / `build_gallery.py`).
* Use **`Extra Tools/Tool - Family Tree Editor.py`** to visually edit `People.txt` relationships and bios, or **`Extra Tools/Tool - Custom Avatar Manager.py`** to crop and export custom portraits into `[Gallery Data]/Custom Avatars/`.

<!-- TODO: Add screenshot of Extra Tools (Family Tree Editor / Custom Avatar Manager) -->

---

## ⚙️ All Features (Technical)

<details>
<summary>Click to expand full technical feature list</summary>

* **Runtime & Packaging:**
  * Python `3.8+` CLI & PyQt6 GUI wizard (`build_gallery.py`), compiled for Windows via PyInstaller `--onefile` (`Create.Gallery.exe` / `build_gallery.exe`).
  * Uses `getattr(sys, "frozen", False)` and `sys._MEIPASS` for portable drive-root path anchoring regardless of drive letter, and extracts version-stamped (`v1.8.2`) assets (`Gallery.html`, `Update Gallery.bat`, `Make Your Own Drive Gallery Instructions.txt`, `Example Files/`, and itself).
  * Forces UTF-8 console output (`sys.stdout.reconfigure(encoding="utf-8", errors="replace")`) to prevent Windows codepage crashes.
* **Metadata & Media Indexing:**
  * Reads EXIF/IPTC/XMP via `Pillow` and `pyexiv2` (`XMP-mwg-rs:RegionList` face coordinates, `XMP-MP:RegionPersonDisplayName`, `XMP-dc:Subject`, `IPTC:Keywords`, exposure/camera tags, and EXIF orientation).
  * Parses optional `People.txt` (bios, `Born`/`Died`, bidirectional `Spouse`/`Parents`/`Children`), `Videos.txt` (`DVD`, `Chapter`, `Title`, `Date`, `Description`, `People`, `Tags`, `Thumb`), and `Gallery.txt` (`Title`, `Exclude` folder/subfolder/file patterns).
  * Reads MP4 metadata via `ffprobe` and extracts video/chapter thumbnails via `ffmpeg` / `imageio-ffmpeg`.
* **Zero-CORS Storage & Frontend Performance:**
  * Compiles index into `window.GALLERY_DATA` (`gallery_data.js`) and packs WebP thumbnails into chunked `.js` files (`thumbs/pack_XXX.js` @ `35` items; `thumbs/chpack_XXX.js` @ `60` chapters) loaded lazily via `IntersectionObserver` with an LRU cache (`24` packs max).
  * Pure HTML5/CSS3/Vanilla JS (`Gallery.html`) with progressive section/chunk DOM rendering for galleries over `250` items, `decoding="async"`, responsive CSS `@media` toolbar breakpoints (inline → `⚙ Sorting ▾` dropdown → hidden count badges), and `localStorage` state persistence.
* **Family Tree Layout Engine:**
  * Union-Find grouping merges spouses and siblings onto shared generation rows, top-down/bottom-up rank relaxation aligns in-laws directly above their children, connected components prevent unrelated families from interleaving, and 5-pass iterative X-alignment centers sibling blocks and parent units with SVG connector routing.

</details>

---

## 📋 Additional Info

### Configuration & Data Files
* **`[Gallery Data]/Gallery.txt`:** Optional custom browser tab `Title:` and comma-separated `Exclude:` folders, subfolder paths, or filenames *(can also be placed in the drive root)*.
* **`[Gallery Data]/People.txt`:** Optional `[Person Name]` blocks for birth/death dates, bios, and Family Tree relationships.
* **`[Gallery Data]/Videos.txt`:** Optional `[filename.mp4]` blocks for video titles, dates, people, tags, and DVD chapters *(can be placed in `[Gallery Data]`, drive root, or alongside videos)*.
* **`[Gallery Data]/Example Files/`:** Ready-to-edit templates (`Example People.txt`, `Example Videos.txt`, `Example Gallery.txt`).
* **`[Gallery Data]/Custom Avatars/`:** Drop `{PersonName}.jpg` (or `.png`) here to permanently override auto-cropped face portraits.
* **Cache & Preferences:** Packed thumbnails/chapters live in `[Gallery Data]/thumbs/`, face avatars in `[Gallery Data]/avatars/`, media index in `[Gallery Data]/gallery_data.js`, and user UI preferences in browser `localStorage`.

### Project Structure

<details>
<summary>Click to expand repository structure</summary>

```text
App1 - Drive App/
├── DRIVE_ROOT/
│   ├── Open Photo Gallery.html                  # Cross-platform root launcher
│   ├── [Gallery Data]/
│   │   ├── Gallery.html                         # Standalone offline gallery app
│   │   ├── build_gallery.py                     # Portable Python builder & PyQt6 wizard
│   │   ├── Update Gallery.bat                   # 1-click gallery updater
│   │   ├── Make Your Own Drive Gallery Instructions.txt
│   │   ├── Example Files/
│   │   │   ├── Example Gallery.txt
│   │   │   ├── Example People.txt
│   │   │   └── Example Videos.txt
│   │   ├── Custom Avatars/
│   │   │   └── README.txt
│   │   ├── assets/
│   │   │   ├── icon.png
│   │   │   └── drive_icon.ico
│   │   ├── thumbs/                              # Chunked WebP pack_*.js & chpack_*.js (ignored)
│   │   ├── avatars/                             # Cropped face portraits (ignored)
│   │   └── gallery_data.js                      # Generated zero-CORS media index (ignored)
│   └── Test Media/                              # Local sample media (ignored)
├── Extra Tools/
│   ├── Tool - Custom Avatar Manager.py          # Desktop portrait cropper & exporter
│   └── Tool - Family Tree Editor.py             # Visual People.txt family tree editor
├── Releases/                                    # Release build outputs & test flash drive
├── CHANGELOG.md
├── LICENSE
└── README.md
```

</details>
