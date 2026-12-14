"""
Custom Avatar Manager — Desktop tool for Drive Photo & Video Gallery.
Reads [Gallery Data]/gallery_data.js, lets you preview every person's current
thumbnail, pick a better photo, crop/zoom (auto-centered on face metadata),
and save 400x400 {PersonName}.jpg files into [Gallery Data]/Custom Avatars/.
"""

import base64
import json
import os
import re
import sys
from pathlib import Path

from PIL import Image, ImageOps
from PyQt6.QtCore import Qt, QPointF, QRectF, QSize, pyqtSignal
from PyQt6.QtGui import QColor, QIcon, QImage, QPainter, QPen, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSlider,
    QSplitter,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
    QGridLayout,
)


def pil_to_qpixmap(pil_img: Image.Image) -> QPixmap:
    rgb = pil_img.convert("RGB")
    data = rgb.tobytes("raw", "RGB")
    qimg = QImage(data, rgb.width, rgb.height, rgb.width * 3, QImage.Format.Format_RGB888)
    return QPixmap.fromImage(qimg.copy())


def load_gallery_data(js_path: Path) -> dict:
    txt = js_path.read_text(encoding="utf-8", errors="replace")
    idx = txt.find("{")
    if idx < 0:
        raise ValueError("Invalid gallery_data.js: no JSON object found.")
    payload = txt[idx:].rstrip(";\n\r\t ")
    return json.loads(payload)


def find_custom_avatar(custom_dir: Path, name: str):
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        cand = custom_dir / f"{name}{ext}"
        if cand.is_file():
            return cand
    return None


class CropCanvas(QWidget):
    """Interactive square crop widget with drag-to-pan and wheel/slider zoom."""

    zoomChanged = pyqtSignal(float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 320)
        self.pil_img = None
        self.pixmap = None
        self.crop_size = 240
        self.zoom = 1.0
        self.pan_x = 0.0
        self.pan_y = 0.0
        self._dragging = False
        self._last_pos = QPointF()

    def set_image(self, pil_img: Image.Image, face_rect=None):
        self.pil_img = pil_img
        self.pixmap = pil_to_qpixmap(pil_img)
        self.reset_view(face_rect)

    def _base_scale(self) -> float:
        if not self.pil_img:
            return 1.0
        w, h = self.pil_img.size
        return max(self.crop_size / max(1, w), self.crop_size / max(1, h))

    def reset_view(self, face_rect=None):
        if not self.pil_img:
            self.zoom = 1.0
            self.pan_x = 0.0
            self.pan_y = 0.0
            self.update()
            return
        w, h = self.pil_img.size
        base = self._base_scale()
        if face_rect and len(face_rect) == 4:
            cx, cy, rw, rh = face_rect
            face_px = max(rw * w, rh * h) * base
            target_zoom = (self.crop_size * 0.58) / max(10.0, face_px)
            self.zoom = max(1.0, min(15.0, target_zoom))
            scale = base * self.zoom
            self.pan_x = (0.5 - cx) * w * scale
            self.pan_y = (0.5 - cy) * h * scale
        else:
            self.zoom = 1.0
            self.pan_x = 0.0
            self.pan_y = 0.0
        self.zoomChanged.emit(self.zoom)
        self.update()

    def set_zoom(self, z: float):
        old_z = self.zoom
        new_z = max(1.0, min(15.0, float(z)))
        if old_z > 0 and new_z != old_z:
            ratio = new_z / old_z
            self.pan_x *= ratio
            self.pan_y *= ratio
        self.zoom = new_z
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.pixmap:
            self._dragging = True
            self._last_pos = event.position()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)

    def mouseMoveEvent(self, event):
        if self._dragging:
            delta = event.position() - self._last_pos
            self._last_pos = event.position()
            self.pan_x += delta.x()
            self.pan_y += delta.y()
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._dragging = False
            self.setCursor(Qt.CursorShape.OpenHandCursor)

    def wheelEvent(self, event):
        if not self.pixmap:
            return
        factor = 1.15 if event.angleDelta().y() > 0 else (1.0 / 1.15)
        self.set_zoom(self.zoom * factor)
        self.zoomChanged.emit(self.zoom)

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#0d1017"))
        if not self.pixmap or not self.pil_img:
            p.setPen(QColor("#64748b"))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Select a photo to crop")
            return

        w, h = self.pil_img.size
        scale = self._base_scale() * self.zoom
        draw_w = w * scale
        draw_h = h * scale
        cx = self.width() / 2.0 + self.pan_x
        cy = self.height() / 2.0 + self.pan_y
        target = QRectF(cx - draw_w / 2.0, cy - draw_h / 2.0, draw_w, draw_h)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        p.drawPixmap(target, self.pixmap, QRectF(0, 0, w, h))

        # Dim outside crop square
        box_x = (self.width() - self.crop_size) / 2.0
        box_y = (self.height() - self.crop_size) / 2.0
        shade = QColor(0, 0, 0, 150)
        p.fillRect(QRectF(0, 0, self.width(), box_y), shade)
        p.fillRect(QRectF(0, box_y + self.crop_size, self.width(), self.height() - (box_y + self.crop_size)), shade)
        p.fillRect(QRectF(0, box_y, box_x, self.crop_size), shade)
        p.fillRect(QRectF(box_x + self.crop_size, box_y, self.width() - (box_x + self.crop_size), self.crop_size), shade)

        p.setPen(QPen(QColor("#3b82f6"), 2))
        p.drawRect(QRectF(box_x, box_y, self.crop_size, self.crop_size))

    def export_cropped_pil(self, out_size: int = 400):
        if not self.pil_img:
            return None
        w, h = self.pil_img.size
        scale = self._base_scale() * self.zoom
        draw_w = w * scale
        draw_h = h * scale
        img_left = self.width() / 2.0 + self.pan_x - draw_w / 2.0
        img_top = self.height() / 2.0 + self.pan_y - draw_h / 2.0
        box_x = (self.width() - self.crop_size) / 2.0
        box_y = (self.height() - self.crop_size) / 2.0

        src_x0 = (box_x - img_left) / scale
        src_y0 = (box_y - img_top) / scale
        src_side = self.crop_size / scale

        # Clamp/pad cleanly using Pillow transform/crop on RGB canvas
        crop_box = (src_x0, src_y0, src_x0 + src_side, src_y0 + src_side)
        cropped = self.pil_img.convert("RGB").transform(
            (out_size, out_size),
            Image.Transform.EXTENT,
            crop_box,
            resample=Image.Resampling.BICUBIC,
        )
        return cropped


class AvatarManagerWindow(QMainWindow):
    def __init__(self, js_path: Path):
        super().__init__()
        self.js_path = js_path
        self.app_dir = js_path.parent
        self.custom_dir = self.app_dir / "Custom Avatars"
        self.custom_dir.mkdir(parents=True, exist_ok=True)
        self.data = load_gallery_data(js_path)
        self.people = [p for p in self.data.get("people", []) if p.get("count", 0) > 0]
        self.items_by_person = {}
        for it in self.data.get("items", []):
            if it.get("type") != "image":
                continue
            for pn in it.get("people") or []:
                self.items_by_person.setdefault(pn, []).append(it)

        self.current_person = None
        self.current_face_rect = None
        self.session_updated = set()
        self._pack_cache = {}
        self.setWindowTitle("Drive Gallery — Custom Thumbnail Manager")
        self.resize(1220, 780)
        ico = self.app_dir / "assets" / "drive_icon.ico"
        if ico.is_file():
            self.setWindowIcon(QIcon(str(ico)))

        self._build_ui()
        self._apply_dark_theme()
        self.populate_people_list()

    def _apply_dark_theme(self):
        self.setStyleSheet("""
            QMainWindow, QWidget { background: #0f1117; color: #e2e8f0; font-family: 'Segoe UI', sans-serif; }
            QLineEdit, QComboBox { background: #151821; border: 1px solid #2d3748; border-radius: 6px; padding: 6px 10px; color: #f8fafc; }
            QListWidget { background: #151821; border: 1px solid #2d3748; border-radius: 8px; outline: none; }
            QListWidget::item { padding: 6px 8px; border-radius: 6px; }
            QListWidget::item:selected { background: #1e3a5f; color: #ffffff; }
            QPushButton { background: #1e293b; border: 1px solid #334155; border-radius: 6px; padding: 7px 12px; color: #f1f5f9; font-weight: 600; }
            QPushButton:hover { background: #334155; }
            QPushButton#primaryBtn { background: #2563eb; border-color: #3b82f6; color: #ffffff; }
            QPushButton#primaryBtn:hover { background: #1d4ed8; }
            QScrollArea { border: 1px solid #2d3748; border-radius: 8px; background: #151821; }
        """)

    def _build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        main_layout = QVBoxLayout(root)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(10)

        # Top toolbar
        top = QHBoxLayout()
        title = QLabel(f"<b>Custom Portrait Manager</b>  <span style='color:#94a3b8;'>({len(self.people)} people)</span>")
        top.addWidget(title)
        top.addStretch()
        open_js_btn = QPushButton("📂 Open gallery_data.js...")
        open_js_btn.clicked.connect(self.choose_gallery_js)
        export_updated_btn = QPushButton("✨ Export Updated Only...")
        export_updated_btn.clicked.connect(self.export_updated_thumbnails)
        export_all_btn = QPushButton("📦 Export All Active...")
        export_all_btn.clicked.connect(self.export_all_thumbnails)
        top.addWidget(open_js_btn)
        top.addWidget(export_updated_btn)
        top.addWidget(export_all_btn)
        main_layout.addLayout(top)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter, 1)

        # Left: People list / grid
        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(0, 0, 6, 0)
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Search people...")
        self.search_box.textChanged.connect(self.populate_people_list)
        sort_view_row = QHBoxLayout()
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(["Sort: Last Name", "Sort: First Name", "Sort: Photo Count"])
        self.sort_combo.currentIndexChanged.connect(self.populate_people_list)
        self.view_toggle_btn = QPushButton("⊞ Grid")
        self.view_toggle_btn.setToolTip("Toggle between List and Grid view")
        self.view_toggle_btn.clicked.connect(self.toggle_left_view)
        sort_view_row.addWidget(self.sort_combo, 1)
        sort_view_row.addWidget(self.view_toggle_btn)
        ll.addWidget(self.search_box)
        ll.addLayout(sort_view_row)

        self.left_stack = QStackedWidget()
        self.people_list = QListWidget()
        self.people_list.setIconSize(QSize(44, 44))
        self.people_list.currentItemChanged.connect(self.on_person_selected)
        self.left_stack.addWidget(self.people_list)

        self.people_grid_scroll = QScrollArea()
        self.people_grid_scroll.setWidgetResizable(True)
        self.people_grid_host = QWidget()
        self.people_grid_layout = QGridLayout(self.people_grid_host)
        self.people_grid_layout.setSpacing(8)
        self.people_grid_scroll.setWidget(self.people_grid_host)
        self.left_stack.addWidget(self.people_grid_scroll)

        ll.addWidget(self.left_stack, 1)
        splitter.addWidget(left)

        # Middle: Person's photos
        mid = QWidget()
        ml = QVBoxLayout(mid)
        ml.setContentsMargins(6, 0, 6, 0)
        mid_hdr = QHBoxLayout()
        self.mid_label = QLabel("Select a person")
        pick_file_btn = QPushButton("📁 Pick Any Image...")
        pick_file_btn.clicked.connect(self.pick_external_image)
        mid_hdr.addWidget(self.mid_label, 1)
        mid_hdr.addWidget(pick_file_btn)
        ml.addLayout(mid_hdr)

        self.photo_scroll = QScrollArea()
        self.photo_scroll.setWidgetResizable(True)
        self.photo_grid_host = QWidget()
        self.photo_grid = QGridLayout(self.photo_grid_host)
        self.photo_grid.setSpacing(8)
        self.photo_scroll.setWidget(self.photo_grid_host)
        ml.addWidget(self.photo_scroll, 1)
        splitter.addWidget(mid)

        # Right: Cropper & Save
        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(6, 0, 0, 0)
        self.crop_title = QLabel("<b>Portrait Cropper</b>")
        rl.addWidget(self.crop_title)
        self.cropper = CropCanvas()
        self.cropper.zoomChanged.connect(self._sync_slider_from_canvas)
        rl.addWidget(self.cropper, 1)

        zrow = QHBoxLayout()
        zrow.addWidget(QLabel("Zoom:"))
        self.zoom_slider = QSlider(Qt.Orientation.Horizontal)
        self.zoom_slider.setRange(100, 1500)
        self.zoom_slider.setValue(100)
        self.zoom_slider.valueChanged.connect(lambda v: self.cropper.set_zoom(v / 100.0))
        zrow.addWidget(self.zoom_slider, 1)
        reset_btn = QPushButton("Reset Face")
        reset_btn.clicked.connect(lambda: self.cropper.reset_view(self.current_face_rect))
        zrow.addWidget(reset_btn)
        rl.addLayout(zrow)

        act_row = QHBoxLayout()
        save_btn = QPushButton("💾 Save Custom Avatar (400×400)")
        save_btn.setObjectName("primaryBtn")
        save_btn.clicked.connect(self.save_current_avatar)
        export_one_btn = QPushButton("📤 Export This Image...")
        export_one_btn.clicked.connect(self.export_single_avatar)
        act_row.addWidget(save_btn, 1)
        act_row.addWidget(export_one_btn)
        rl.addLayout(act_row)

        self.status_lbl = QLabel(f"Custom folder: {self.custom_dir}")
        self.status_lbl.setStyleSheet("color:#94a3b8; font-size:11px;")
        self.status_lbl.setWordWrap(True)
        rl.addWidget(self.status_lbl)
        splitter.addWidget(right)
        splitter.setSizes([290, 480, 420])

    def _sync_slider_from_canvas(self, z: float):
        self.zoom_slider.blockSignals(True)
        self.zoom_slider.setValue(int(round(z * 100)))
        self.zoom_slider.blockSignals(False)

    def _person_sort_key(self, p):
        name = p["name"]
        mode = self.sort_combo.currentIndex()
        if mode == 2:
            return (-p.get("count", 0), name.lower())
        if mode == 1:
            return (name.lower(),)
        parts = name.split()
        last = parts[-1].lower() if len(parts) > 1 else parts[0].lower()
        first = " ".join(parts[:-1]).lower() if len(parts) > 1 else ""
        return (last, first, name.lower())

    def _get_person_icon(self, p: dict) -> tuple[QIcon, bool]:
        custom = find_custom_avatar(self.custom_dir, p["name"])
        img_path = custom if custom else (self.app_dir / p["avatar"] if p.get("avatar") else None)
        if img_path and img_path.is_file():
            pm = QPixmap(str(img_path))
            if not pm.isNull():
                return QIcon(pm.scaled(44, 44, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)), bool(custom)
        return QIcon(), bool(custom)

    def toggle_left_view(self):
        is_grid = self.left_stack.currentIndex() == 0
        self.left_stack.setCurrentIndex(1 if is_grid else 0)
        self.view_toggle_btn.setText("☰ List" if is_grid else "⊞ Grid")
        if is_grid:
            self.populate_people_grid()

    def _select_person_by_name(self, name: str):
        for i in range(self.people_list.count()):
            it = self.people_list.item(i)
            p = it.data(Qt.ItemDataRole.UserRole)
            if p and p["name"] == name:
                self.people_list.setCurrentItem(it)
                break
        if self.left_stack.currentIndex() == 1:
            self.populate_people_grid()

    def _make_grid_card(self, p: dict) -> QPushButton:
        name = p["name"]
        custom = find_custom_avatar(self.custom_dir, name)
        img_path = custom if custom else (self.app_dir / p["avatar"] if p.get("avatar") else None)
        size = 136
        canvas = QPixmap(size, size)
        canvas.fill(QColor("#151821"))
        painter = QPainter(canvas)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        if img_path and img_path.is_file():
            pm = QPixmap(str(img_path))
            if not pm.isNull():
                scaled = pm.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
                sx = max(0, (scaled.width() - size) // 2)
                sy = max(0, (scaled.height() - size) // 2)
                painter.drawPixmap(0, 0, scaled, sx, sy, size, size)
        # Top dark bar with person's name on top of the image
        painter.fillRect(0, 0, size, 28, QColor(10, 12, 18, 200))
        painter.setPen(QColor("#f8fafc"))
        font = painter.font()
        font.setBold(True)
        font.setPointSize(8)
        painter.setFont(font)
        painter.drawText(6, 2, size - 12, 24, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, name)
        if custom:
            painter.fillRect(5, size - 21, 56, 16, QColor(37, 99, 235, 220))
            painter.setPen(QColor("#ffffff"))
            font.setPointSize(7)
            painter.setFont(font)
            painter.drawText(5, size - 21, 56, 16, Qt.AlignmentFlag.AlignCenter, "★ Custom")
        painter.end()

        btn = QPushButton()
        btn.setFixedSize(size + 6, size + 6)
        btn.setIcon(QIcon(canvas))
        btn.setIconSize(QSize(size, size))
        is_selected = self.current_person and self.current_person["name"] == name
        if is_selected:
            btn.setStyleSheet("QPushButton { border: 2px solid #3b82f6; padding: 1px; }")
        btn.setToolTip(f"{name} ({p.get('count', 0)} media)")
        btn.clicked.connect(lambda _chk=False, nm=name: self._select_person_by_name(nm))
        return btn

    def populate_people_grid(self):
        while self.people_grid_layout.count():
            child = self.people_grid_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        q = self.search_box.text().strip().lower()
        filtered = [p for p in self.people if not q or q in p["name"].lower()]
        filtered.sort(key=self._person_sort_key)
        cols = 2
        for idx, p in enumerate(filtered):
            self.people_grid_layout.addWidget(self._make_grid_card(p), idx // cols, idx % cols)

    def populate_people_list(self):
        q = self.search_box.text().strip().lower()
        cur_name = self.current_person["name"] if self.current_person else None
        self.people_list.clear()
        filtered = [p for p in self.people if not q or q in p["name"].lower()]
        filtered.sort(key=self._person_sort_key)
        for p in filtered:
            icon, is_custom = self._get_person_icon(p)
            badge = " ★ Custom" if is_custom else ""
            item = QListWidgetItem(icon, f"{p['name']}  ({p.get('count', 0)}){badge}")
            item.setData(Qt.ItemDataRole.UserRole, p)
            self.people_list.addItem(item)
            if cur_name and p["name"] == cur_name:
                self.people_list.setCurrentItem(item)
        if self.left_stack.currentIndex() == 1:
            self.populate_people_grid()

    def on_person_selected(self, current, previous):
        if not current:
            return
        p = current.data(Qt.ItemDataRole.UserRole)
        self.current_person = p
        name = p["name"]
        items = self.items_by_person.get(name, [])
        self.mid_label.setText(f"<b>{name}</b> — {len(items)} image(s) (click one to crop)")

        # Clear old grid
        while self.photo_grid.count():
            child = self.photo_grid.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        cols = 3
        for idx, it in enumerate(items[:120]):
            btn = QPushButton()
            btn.setFixedSize(136, 136)
            btn.setToolTip(it.get("name", ""))
            pm = self._get_item_thumb_pixmap(it)
            if pm and not pm.isNull():
                btn.setIcon(QIcon(pm.scaled(124, 124, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)))
                btn.setIconSize(QSize(124, 124))
            else:
                btn.setText(it.get("name", "Photo")[:14])
            btn.clicked.connect(lambda _chk=False, item=it: self.load_item_into_cropper(item))
            self.photo_grid.addWidget(btn, idx // cols, idx % cols)

        # Load current avatar preview into cropper if custom exists, else first photo
        custom = find_custom_avatar(self.custom_dir, name)
        if custom:
            self.load_path_into_cropper(custom, None, f"{name} (Current Custom)")
        elif items:
            self.load_item_into_cropper(items[0])

    def _get_item_thumb_pixmap(self, item: dict):
        tpack = item.get("tpack")
        tid = item.get("tid")
        if tpack and tid:
            if tpack not in self._pack_cache:
                pack_file = self.app_dir / "thumbs" / f"pack_{tpack}.js"
                self._pack_cache[tpack] = {}
                if pack_file.is_file():
                    try:
                        txt = pack_file.read_text(encoding="utf-8", errors="replace")
                        nl = txt.find("\n")
                        eq = txt.find("=", nl if nl >= 0 else 0)
                        idx = txt.find("{", eq if eq >= 0 else 0)
                        end = txt.rfind("}")
                        if idx >= 0 and end > idx:
                            self._pack_cache[tpack] = json.loads(txt[idx:end + 1])
                    except Exception:
                        pass
            data_uri = self._pack_cache[tpack].get(tid, "")
            if "," in data_uri:
                try:
                    raw = base64.b64decode(data_uri.split(",", 1)[1])
                    pm = QPixmap()
                    if pm.loadFromData(raw):
                        return pm
                except Exception:
                    pass
        thumb_rel = item.get("thumb") or item.get("path") or ""
        thumb_path = (self.app_dir / thumb_rel).resolve()
        if thumb_path.is_file():
            return QPixmap(str(thumb_path))
        return None

    def load_item_into_cropper(self, item: dict):
        orig_path = (self.app_dir / (item.get("path") or "")).resolve()
        if not orig_path.is_file():
            orig_path = (self.app_dir / (item.get("thumb") or "")).resolve()
        if not orig_path.is_file():
            QMessageBox.warning(self, "Missing File", f"Could not find image:\n{orig_path}")
            return
        face_rect = None
        if self.current_person and isinstance(item.get("faces"), dict):
            face_rect = item["faces"].get(self.current_person["name"])
        self.load_path_into_cropper(orig_path, face_rect, item.get("name", orig_path.name))

    def load_path_into_cropper(self, img_path: Path, face_rect, label: str):
        try:
            with Image.open(img_path) as im:
                im = ImageOps.exif_transpose(im).convert("RGB")
                self.current_face_rect = face_rect
                self.cropper.set_image(im, face_rect)
                self.crop_title.setText(f"<b>Portrait Cropper:</b> {label}")
        except Exception as e:
            QMessageBox.warning(self, "Image Error", f"Could not open image:\n{e}")

    def pick_external_image(self):
        if not self.current_person:
            QMessageBox.information(self, "Select Person", "Select a person on the left first.")
            return
        fp, _ = QFileDialog.getOpenFileName(self, "Choose Portrait Image", str(self.app_dir.parent), "Images (*.jpg *.jpeg *.png *.webp *.bmp)")
        if fp:
            self.load_path_into_cropper(Path(fp), None, Path(fp).name)

    def save_current_avatar(self):
        if not self.current_person:
            return
        cropped = self.cropper.export_cropped_pil(400)
        if not cropped:
            return
        name = self.current_person["name"]
        out_path = self.custom_dir / f"{name}.jpg"
        cropped.save(out_path, format="JPEG", quality=93)
        self.session_updated.add(name)
        self.status_lbl.setText(f"Saved: {out_path} ({len(self.session_updated)} updated this session)")
        self.populate_people_list()

    def export_single_avatar(self):
        if not self.current_person:
            QMessageBox.information(self, "Select Person", "Select a person first.")
            return
        cropped = self.cropper.export_cropped_pil(400)
        if not cropped:
            return
        name = self.current_person["name"]
        default_out = str(self.custom_dir / f"{name}.jpg")
        fp, _ = QFileDialog.getSaveFileName(self, f"Export Portrait for {name}", default_out, "JPEG Image (*.jpg *.jpeg)")
        if not fp:
            return
        cropped.save(fp, format="JPEG", quality=93)
        self.status_lbl.setText(f"Exported single image: {fp}")

    def export_updated_thumbnails(self):
        targets = []
        if self.session_updated:
            targets = [p for p in self.people if p["name"] in self.session_updated]
            mode_label = f"{len(targets)} updated in this session"
        else:
            targets = [p for p in self.people if find_custom_avatar(self.custom_dir, p["name"]) is not None]
            mode_label = f"{len(targets)} custom avatars in Custom Avatars/"
        if not targets:
            QMessageBox.information(self, "Nothing to Export", "No updated or custom avatars found yet.")
            return
        dest_str = QFileDialog.getExistingDirectory(self, f"Export {mode_label} to Folder", str(self.custom_dir))
        if not dest_str:
            return
        self._export_people_list(targets, Path(dest_str), mode_label)

    def _export_people_list(self, people_subset, dest_dir: Path, label: str):
        dest_dir.mkdir(parents=True, exist_ok=True)
        exported = 0
        for p in people_subset:
            name = p["name"]
            src = find_custom_avatar(self.custom_dir, name)
            if not src and p.get("avatar"):
                cand = self.app_dir / p["avatar"]
                if cand.is_file():
                    src = cand
            if not src:
                continue
            out = dest_dir / f"{name}.jpg"
            if src.resolve() == out.resolve():
                exported += 1
                continue
            try:
                with Image.open(src) as im:
                    im.convert("RGB").save(out, format="JPEG", quality=93)
                exported += 1
            except Exception:
                pass
        QMessageBox.information(
            self,
            "Export Complete",
            f"Exported {exported} thumbnail(s) ({label}) as {{PersonName}}.jpg to:\n{dest_dir}\n\n"
            "Run Update Gallery.bat to bake Custom Avatars into gallery_data.js.",
        )

    def export_all_thumbnails(self):
        dest_str = QFileDialog.getExistingDirectory(self, "Choose Export Folder (default: Custom Avatars)", str(self.custom_dir))
        if not dest_str:
            return
        self._export_people_list(self.people, Path(dest_str), "all active thumbnails")

    def choose_gallery_js(self):
        fp, _ = QFileDialog.getOpenFileName(self, "Open gallery_data.js", str(self.app_dir), "JavaScript (*.js)")
        if not fp:
            return
        win = AvatarManagerWindow(Path(fp))
        win.show()
        self._child_win = win
        self.close()


def main():
    app = QApplication(sys.argv)
    default_js = Path(__file__).resolve().parent / "gallery_data.js"
    if len(sys.argv) > 1 and Path(sys.argv[1]).is_file():
        default_js = Path(sys.argv[1]).resolve()
    elif not default_js.is_file():
        fp, _ = QFileDialog.getOpenFileName(None, "Locate gallery_data.js", os.getcwd(), "JavaScript (*.js)")
        if not fp:
            return
        default_js = Path(fp)
    win = AvatarManagerWindow(default_js)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
