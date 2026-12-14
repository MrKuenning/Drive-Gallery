import hashlib
import re
import sys
from collections import defaultdict, deque
from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QKeySequence,
    QPainter,
    QPainterPath,
    QPen,
    QShortcut,
)
from PyQt6.QtWidgets import (
    QApplication,
    QCompleter,
    QFileDialog,
    QFormLayout,
    QGraphicsItem,
    QGraphicsLineItem,
    QGraphicsPathItem,
    QGraphicsRectItem,
    QGraphicsScene,
    QGraphicsTextItem,
    QGraphicsView,
    QGroupBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


class Person:
    def __init__(self, name):
        self.name = name
        self.born = ""
        self.died = ""
        self.spouse = ""
        self.parents = []
        self.children = []
        self.note = ""
        self.extra_fields = {}

    def is_unlinked(self, all_people):
        has_spouse = bool(self.spouse and self.spouse in all_people)
        has_parents = any(p in all_people for p in self.parents)
        has_children = any(c in all_people for c in self.children)
        return not (has_spouse or has_parents or has_children)


def parse_people_txt(filepath):
    people = {}
    current = None
    with open(filepath, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line:
                continue
            header_match = re.match(r"^\[(.+)\]$", line)
            if header_match:
                name = header_match.group(1).strip()
                current = Person(name)
                people[name] = current
                continue
            if current and ":" in line:
                key, val = line.split(":", 1)
                key = key.strip()
                val = val.strip()
                if key == "Born":
                    current.born = val
                elif key == "Died":
                    current.died = val
                elif key == "Spouse":
                    current.spouse = val
                elif key == "Parents":
                    current.parents = [p.strip() for p in val.split(",") if p.strip()]
                elif key == "Children":
                    current.children = [c.strip() for c in val.split(",") if c.strip()]
                elif key == "Note":
                    current.note = val
                else:
                    current.extra_fields[key] = val
    return people


def serialize_people_txt(people):
    blocks = []
    for name, p in people.items():
        lines = [
            f"[{p.name}]",
            f"Born: {p.born}",
            f"Died: {p.died}",
            f"Spouse: {p.spouse}",
            f"Parents: {', '.join(p.parents)}",
            f"Children: {', '.join(p.children)}",
            f"Note: {p.note}",
        ]
        for k, v in p.extra_fields.items():
            lines.append(f"{k}: {v}")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + "\n"


def pastel_link_color(source_key, child_name, index=0, total=1):
    """Returns a soft, distinct pastel QColor unique to each parent/couple-to-child linkage."""
    if total > 1:
        hue = int((index * (360.0 / total)) % 360)
    else:
        digest = hashlib.md5(f"{source_key}->{child_name}".encode("utf-8")).hexdigest()
        hue = int(digest[:4], 16) % 360

    color = QColor()
    color.setHsl(hue, 175, 195)
    return color


COLOR_SELECTED = QColor("#ffd700")
COLOR_SPOUSE = QColor("#ff6b8b")
COLOR_PARENT = QColor("#4cc9f0")
COLOR_CHILD = QColor("#72efdd")


class PersonNodeItem(QGraphicsRectItem):
    WIDTH = 185
    HEIGHT = 72

    def __init__(self, person, role_highlight, on_select_callback):
        super().__init__(0, 0, self.WIDTH, self.HEIGHT)
        self.person = person
        self.on_select_callback = on_select_callback
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        if role_highlight == "selected":
            self.setBrush(QBrush(QColor("#2b579a")))
            self.setPen(QPen(COLOR_SELECTED, 3.0))
            text_color = QColor("#ffffff")
            sub_color = QColor("#dce6f2")
            tag_text = "★ SELECTED"
            tag_color = COLOR_SELECTED
        elif role_highlight == "spouse":
            self.setBrush(QBrush(QColor("#472430")))
            self.setPen(QPen(COLOR_SPOUSE, 2.6))
            text_color = QColor("#ffe6ec")
            sub_color = QColor("#f2b8c6")
            tag_text = "♥ SPOUSE"
            tag_color = COLOR_SPOUSE
        elif role_highlight == "parent":
            self.setBrush(QBrush(QColor("#1c3b4a")))
            self.setPen(QPen(COLOR_PARENT, 2.6))
            text_color = QColor("#e6f8ff")
            sub_color = QColor("#b3e5f5")
            tag_text = "▲ PARENT"
            tag_color = COLOR_PARENT
        elif role_highlight == "child":
            self.setBrush(QBrush(QColor("#1c423b")))
            self.setPen(QPen(COLOR_CHILD, 2.6))
            text_color = QColor("#e6fff9")
            sub_color = QColor("#b5f2e4")
            tag_text = "▼ CHILD"
            tag_color = COLOR_CHILD
        else:
            self.setBrush(QBrush(QColor("#2d2d30")))
            self.setPen(QPen(QColor("#5a5a60"), 1.5))
            text_color = QColor("#e8e8e8")
            sub_color = QColor("#b0b0b5")
            tag_text = ""
            tag_color = None

        title = QGraphicsTextItem(person.name, self)
        title.setDefaultTextColor(text_color)
        title.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        title.setPos(8, 5)

        dates = []
        if person.born:
            dates.append(f"b. {person.born}")
        if person.died:
            dates.append(f"d. {person.died}")
        sub = QGraphicsTextItem(" | ".join(dates) if dates else " ", self)
        sub.setDefaultTextColor(sub_color)
        sub.setFont(QFont("Segoe UI", 8))
        sub.setPos(8, 27)

        if tag_text:
            badge = QGraphicsTextItem(tag_text, self)
            badge.setDefaultTextColor(tag_color)
            badge.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
            badge.setPos(8, 48)

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        self.on_select_callback(self.person.name)


class ZoomableGraphicsView(QGraphicsView):
    def __init__(self, scene, on_zoom_changed=None):
        super().__init__(scene)
        self.on_zoom_changed = on_zoom_changed
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def wheelEvent(self, event):
        factor = 1.15 if event.angleDelta().y() > 0 else 1 / 1.15
        self.apply_zoom(factor)

    def apply_zoom(self, factor):
        current_scale = self.transform().m11()
        new_scale = current_scale * factor
        if 0.08 <= new_scale <= 4.0:
            self.scale(factor, factor)
            if self.on_zoom_changed:
                self.on_zoom_changed(self.transform().m11())

    def reset_zoom(self):
        self.resetTransform()
        if self.on_zoom_changed:
            self.on_zoom_changed(1.0)

    def fit_all(self):
        rect = self.scene().itemsBoundingRect()
        if not rect.isNull():
            self.fitInView(rect.adjusted(-40, -40, 40, 40), Qt.AspectRatioMode.KeepAspectRatio)
            if self.on_zoom_changed:
                self.on_zoom_changed(self.transform().m11())


class AutocompleteLineEdit(QLineEdit):
    def __init__(self, placeholder=""):
        super().__init__()
        self.setPlaceholderText(placeholder)
        self._completer = QCompleter([])
        self._completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self._completer.setFilterMode(Qt.MatchFlag.MatchContains)
        self._completer.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        self.setCompleter(self._completer)

    def set_choices(self, names):
        self._completer.model().setStringList(names)


class FamilyTreeEditor(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Family Tree Editor (people.txt)")
        self.resize(1600, 950)
        self.setMinimumSize(1024, 680)

        self.filepath = None
        self.people = {}
        self.selected_name = None
        self._loading_ui = False

        self._build_ui()
        self._setup_shortcuts()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(8, 8, 8, 8)

        toolbar = QHBoxLayout()
        self.btn_open = QPushButton("Open people.txt")
        self.btn_open.clicked.connect(self.open_file)
        self.btn_save = QPushButton("Save")
        self.btn_save.clicked.connect(self.save_file)
        self.btn_save_as = QPushButton("Save As...")
        self.btn_save_as.clicked.connect(self.save_file_as)
        self.btn_add_person = QPushButton("+ Add Person")
        self.btn_add_person.clicked.connect(self.add_person)
        self.btn_del_person = QPushButton("- Delete Person")
        self.btn_del_person.clicked.connect(self.delete_person)

        self.btn_fit = QPushButton("Fit Tree to Window")
        self.btn_fit.clicked.connect(lambda: self.view.fit_all())
        self.btn_zoom_reset = QPushButton("100%")
        self.btn_zoom_reset.clicked.connect(lambda: self.view.reset_zoom())
        self.lbl_zoom = QLabel("Zoom: 100%")
        self.lbl_zoom.setStyleSheet("color: #aaa; margin-left: 6px;")

        self.lbl_file = QLabel("No file loaded")
        self.lbl_file.setStyleSheet("color: #888; margin-left: 12px;")

        for w in [
            self.btn_open,
            self.btn_save,
            self.btn_save_as,
            self.btn_add_person,
            self.btn_del_person,
            self.btn_fit,
            self.btn_zoom_reset,
            self.lbl_zoom,
            self.lbl_file,
        ]:
            toolbar.addWidget(w)
        toolbar.addStretch()
        main_layout.addLayout(toolbar)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)
        main_layout.addWidget(splitter, 1)

        left_widget = QWidget()
        left_widget.setMinimumWidth(210)
        left_widget.setMaximumWidth(360)
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Filter roster...")
        self.search_input.textChanged.connect(self.refresh_roster)
        self.roster_list = QListWidget()
        self.roster_list.currentRowChanged.connect(self.on_roster_row_changed)
        left_layout.addWidget(self.search_input)
        left_layout.addWidget(self.roster_list)
        splitter.addWidget(left_widget)

        self.scene = QGraphicsScene()
        self.scene.setBackgroundBrush(QBrush(QColor("#14171c")))
        self.view = ZoomableGraphicsView(self.scene, self._on_zoom_changed)
        splitter.addWidget(self.view)

        right_widget = QWidget()
        right_widget.setMinimumWidth(340)
        right_widget.setMaximumWidth(520)
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)

        details_group = QGroupBox("Person Details")
        form = QFormLayout(details_group)
        self.edit_name = QLineEdit()
        self.edit_name.editingFinished.connect(self.on_name_changed)
        self.edit_born = QLineEdit()
        self.edit_born.textEdited.connect(lambda t: self._update_field("born", t))
        self.edit_died = QLineEdit()
        self.edit_died.textEdited.connect(lambda t: self._update_field("died", t))
        self.edit_note = QTextEdit()
        self.edit_note.setMaximumHeight(65)
        self.edit_note.textChanged.connect(self.on_note_changed)

        form.addRow("Name:", self.edit_name)
        form.addRow("Born:", self.edit_born)
        form.addRow("Died:", self.edit_died)
        form.addRow("Note:", self.edit_note)
        right_layout.addWidget(details_group)

        spouse_group = QGroupBox("Spouse")
        spouse_layout = QVBoxLayout(spouse_group)
        spouse_row = QHBoxLayout()
        self.edit_spouse = AutocompleteLineEdit("Type spouse name...")
        self.edit_spouse.editingFinished.connect(self.on_spouse_edited)
        self.btn_clear_spouse = QPushButton("Clear")
        self.btn_clear_spouse.clicked.connect(self.clear_spouse)
        spouse_row.addWidget(self.edit_spouse, 1)
        spouse_row.addWidget(self.btn_clear_spouse)

        self.btn_sync_children = QPushButton("Sync Children w/ Spouse")
        self.btn_sync_children.setToolTip(
            "Copy all children between this person and their spouse, and link both as parents."
        )
        self.btn_sync_children.clicked.connect(self.sync_children_with_spouse)
        spouse_layout.addLayout(spouse_row)
        spouse_layout.addWidget(self.btn_sync_children)
        right_layout.addWidget(spouse_group)

        parents_group = QGroupBox("Parents")
        parents_layout = QVBoxLayout(parents_group)
        self.list_parents = QListWidget()
        self.list_parents.setMaximumHeight(75)
        p_ctrl = QHBoxLayout()
        self.input_add_parent = AutocompleteLineEdit("Type parent name...")
        self.input_add_parent.returnPressed.connect(self.link_parent)
        btn_link_parent = QPushButton("Link")
        btn_link_parent.clicked.connect(self.link_parent)
        btn_unlink_parent = QPushButton("Unlink")
        btn_unlink_parent.clicked.connect(self.unlink_parent)
        p_ctrl.addWidget(self.input_add_parent, 1)
        p_ctrl.addWidget(btn_link_parent)
        p_ctrl.addWidget(btn_unlink_parent)
        parents_layout.addWidget(self.list_parents)
        parents_layout.addLayout(p_ctrl)
        right_layout.addWidget(parents_group)

        siblings_group = QGroupBox("Siblings (Shared Parents)")
        siblings_layout = QVBoxLayout(siblings_group)
        self.list_siblings = QListWidget()
        self.list_siblings.setMaximumHeight(75)
        s_ctrl = QHBoxLayout()
        self.input_add_sibling = AutocompleteLineEdit("Type sibling name...")
        self.input_add_sibling.returnPressed.connect(self.link_sibling)
        btn_link_sibling = QPushButton("Link")
        btn_link_sibling.clicked.connect(self.link_sibling)
        btn_unlink_sibling = QPushButton("Unlink")
        btn_unlink_sibling.clicked.connect(self.unlink_sibling)
        s_ctrl.addWidget(self.input_add_sibling, 1)
        s_ctrl.addWidget(btn_link_sibling)
        s_ctrl.addWidget(btn_unlink_sibling)
        siblings_layout.addWidget(self.list_siblings)
        siblings_layout.addLayout(s_ctrl)
        right_layout.addWidget(siblings_group)

        children_group = QGroupBox("Children")
        children_layout = QVBoxLayout(children_group)
        self.list_children = QListWidget()
        self.list_children.setMaximumHeight(95)
        c_ctrl = QHBoxLayout()
        self.input_add_child = AutocompleteLineEdit("Type child name...")
        self.input_add_child.returnPressed.connect(self.link_child)
        btn_link_child = QPushButton("Link")
        btn_link_child.clicked.connect(self.link_child)
        btn_unlink_child = QPushButton("Unlink")
        btn_unlink_child.clicked.connect(self.unlink_child)
        c_ctrl.addWidget(self.input_add_child, 1)
        c_ctrl.addWidget(btn_link_child)
        c_ctrl.addWidget(btn_unlink_child)
        children_layout.addWidget(self.list_children)
        children_layout.addLayout(c_ctrl)
        right_layout.addWidget(children_group)

        right_layout.addStretch()
        splitter.addWidget(right_widget)

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 5)
        splitter.setStretchFactor(2, 2)
        splitter.setSizes([250, 960, 390])

    def _setup_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+S"), self, self.save_file)
        QShortcut(QKeySequence("Ctrl++"), self, lambda: self.view.apply_zoom(1.2))
        QShortcut(QKeySequence("Ctrl+="), self, lambda: self.view.apply_zoom(1.2))
        QShortcut(QKeySequence("Ctrl+-"), self, lambda: self.view.apply_zoom(1 / 1.2))
        QShortcut(QKeySequence("Ctrl+0"), self, lambda: self.view.fit_all())

    def _on_zoom_changed(self, scale):
        self.lbl_zoom.setText(f"Zoom: {int(round(scale * 100))}%")

    # --- File I/O ---
    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open people.txt", "", "Text Files (*.txt);;All Files (*)"
        )
        if not path:
            return
        try:
            self.people = parse_people_txt(path)
            self.filepath = path
            self.lbl_file.setText(path)
            self.refresh_roster()
            if self.people:
                first = next(iter(self.people))
                self.select_person(first)
                self.view.fit_all()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to parse file:\n{e}")

    def save_file(self):
        if not self.filepath:
            return self.save_file_as()
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                f.write(serialize_people_txt(self.people))
            self.statusBar().showMessage(f"Saved to {self.filepath}", 3000)
        except Exception as e:
            QMessageBox.critical(self, "Save Error", str(e))

    def save_file_as(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Save people.txt", self.filepath or "people.txt", "Text Files (*.txt)"
        )
        if path:
            self.filepath = path
            self.lbl_file.setText(path)
            self.save_file()

    # --- Person Management ---
    def add_person(self):
        name, ok = QInputDialog.getText(self, "Add Person", "Full Name:")
        name = name.strip()
        if not ok or not name:
            return
        if name in self.people:
            QMessageBox.warning(self, "Duplicate", f"'{name}' already exists.")
            return
        self.people[name] = Person(name)
        self.refresh_roster()
        self.select_person(name)

    def delete_person(self):
        if not self.selected_name or self.selected_name not in self.people:
            return
        target = self.selected_name
        reply = QMessageBox.question(
            self,
            "Delete Person",
            f"Delete '{target}' and remove all links to them?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        del self.people[target]
        for p in self.people.values():
            if p.spouse == target:
                p.spouse = ""
            if target in p.parents:
                p.parents.remove(target)
            if target in p.children:
                p.children.remove(target)

        self.selected_name = next(iter(self.people), None)
        self.refresh_roster()
        if self.selected_name:
            self.select_person(self.selected_name)
        else:
            self.scene.clear()

    # --- Selection & UI Sync ---
    def refresh_roster(self):
        query = self.search_input.text().strip().lower()
        self.roster_list.blockSignals(True)
        self.roster_list.clear()
        for name, person in self.people.items():
            if not query or query in name.lower():
                label = f"{name}  [Unlinked]" if person.is_unlinked(self.people) else name
                self.roster_list.addItem(label)
                item = self.roster_list.item(self.roster_list.count() - 1)
                item.setData(Qt.ItemDataRole.UserRole, name)
                if person.is_unlinked(self.people):
                    item.setForeground(QColor("#e5a93b"))
                if name == self.selected_name:
                    self.roster_list.setCurrentItem(item)
        self.roster_list.blockSignals(False)

    def on_roster_row_changed(self, row):
        if row < 0:
            return
        item = self.roster_list.item(row)
        if item:
            name = item.data(Qt.ItemDataRole.UserRole)
            if name and name in self.people:
                self.select_person(name)

    def select_person(self, name):
        if name not in self.people:
            return
        self.selected_name = name
        self._loading_ui = True
        p = self.people[name]

        self.edit_name.setText(p.name)
        self.edit_born.setText(p.born)
        self.edit_died.setText(p.died)
        self.edit_note.setPlainText(p.note)

        other_names = sorted([n for n in self.people if n != name])

        self.edit_spouse.set_choices(other_names)
        self.edit_spouse.setText(p.spouse)

        self.list_parents.clear()
        self.list_parents.addItems(p.parents)
        self.input_add_parent.clear()
        self.input_add_parent.set_choices([n for n in other_names if n not in p.parents])

        siblings = self._get_siblings(name)
        self.list_siblings.clear()
        self.list_siblings.addItems(siblings)
        self.input_add_sibling.clear()
        self.input_add_sibling.set_choices([n for n in other_names if n not in siblings])

        self.list_children.clear()
        self.list_children.addItems(p.children)
        self.input_add_child.clear()
        self.input_add_child.set_choices([n for n in other_names if n not in p.children])

        self._loading_ui = False
        self.refresh_roster()
        self.render_full_tree()

    def _get_siblings(self, name):
        p = self.people.get(name)
        if not p or not p.parents:
            return []
        sibs = set()
        for parent_name in p.parents:
            parent = self.people.get(parent_name)
            if parent:
                for child in parent.children:
                    if child != name:
                        sibs.add(child)
        for other_name, other in self.people.items():
            if other_name != name and any(par in other.parents for par in p.parents):
                sibs.add(other_name)
        return sorted(sibs)

    def _resolve_typed_person(self, raw_text):
        typed = raw_text.strip()
        if not typed:
            return None
        for existing in self.people:
            if existing.lower() == typed.lower():
                return existing

        reply = QMessageBox.question(
            self,
            "Person Not Found",
            f"'{typed}' does not exist in people.txt yet.\nCreate a new entry for '{typed}' and link them?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.people[typed] = Person(typed)
            return typed
        return None

    # --- Field Edits ---
    def _update_field(self, attr, value):
        if self._loading_ui or not self.selected_name:
            return
        setattr(self.people[self.selected_name], attr, value.strip())
        self.render_full_tree()

    def on_note_changed(self):
        if self._loading_ui or not self.selected_name:
            return
        self.people[self.selected_name].note = self.edit_note.toPlainText().replace("\n", " ").strip()

    def on_name_changed(self):
        if self._loading_ui or not self.selected_name:
            return
        old_name = self.selected_name
        new_name = self.edit_name.text().strip()
        if not new_name or new_name == old_name:
            self.edit_name.setText(old_name)
            return
        if new_name in self.people:
            QMessageBox.warning(self, "Name Exists", f"'{new_name}' already exists.")
            self.edit_name.setText(old_name)
            return

        updated_people = {}
        for k, person in self.people.items():
            if k == old_name:
                person.name = new_name
                updated_people[new_name] = person
            else:
                updated_people[k] = person

            if person.spouse == old_name:
                person.spouse = new_name
            person.parents = [new_name if x == old_name else x for x in person.parents]
            person.children = [new_name if x == old_name else x for x in person.children]

        self.people = updated_people
        self.selected_name = new_name
        self.select_person(new_name)

    # --- Bidirectional Relationship Linking ---
    def on_spouse_edited(self):
        if self._loading_ui or not self.selected_name:
            return
        person = self.people[self.selected_name]
        typed = self.edit_spouse.text().strip()

        if not typed:
            self.clear_spouse()
            return

        resolved = self._resolve_typed_person(typed)
        if not resolved or resolved == person.name:
            self.edit_spouse.setText(person.spouse)
            return

        old_spouse = person.spouse
        if old_spouse in self.people and old_spouse != resolved:
            if self.people[old_spouse].spouse == person.name:
                self.people[old_spouse].spouse = ""

        person.spouse = resolved
        if resolved in self.people:
            self.people[resolved].spouse = person.name

        self.select_person(person.name)

    def clear_spouse(self):
        if not self.selected_name:
            return
        person = self.people[self.selected_name]
        old_spouse = person.spouse
        if old_spouse in self.people and self.people[old_spouse].spouse == person.name:
            self.people[old_spouse].spouse = ""
        person.spouse = ""
        self.select_person(person.name)

    def sync_children_with_spouse(self):
        if not self.selected_name:
            return
        person = self.people[self.selected_name]
        spouse_name = person.spouse
        if not spouse_name or spouse_name not in self.people:
            QMessageBox.information(
                self, "No Spouse", "Assign a valid spouse first before syncing children."
            )
            return

        spouse = self.people[spouse_name]
        combined_children = list(dict.fromkeys(person.children + spouse.children))
        person.children = list(combined_children)
        spouse.children = list(combined_children)

        for child_name in combined_children:
            if child_name in self.people:
                child = self.people[child_name]
                if person.name not in child.parents:
                    child.parents.append(person.name)
                if spouse.name not in child.parents:
                    child.parents.append(spouse.name)

        self.select_person(person.name)
        self.statusBar().showMessage(
            f"Synced {len(combined_children)} children between {person.name} and {spouse.name}.",
            4000,
        )

    def link_parent(self):
        if not self.selected_name:
            return
        parent_name = self._resolve_typed_person(self.input_add_parent.text())
        if not parent_name or parent_name == self.selected_name:
            return
        child = self.people[self.selected_name]
        if parent_name not in child.parents:
            child.parents.append(parent_name)
        if parent_name in self.people:
            parent = self.people[parent_name]
            if child.name not in parent.children:
                parent.children.append(child.name)
        self.select_person(child.name)

    def unlink_parent(self):
        item = self.list_parents.currentItem()
        if not self.selected_name or not item:
            return
        parent_name = item.text()
        child = self.people[self.selected_name]
        if parent_name in child.parents:
            child.parents.remove(parent_name)
        if parent_name in self.people and child.name in self.people[parent_name].children:
            self.people[parent_name].children.remove(child.name)
        self.select_person(child.name)

    def link_child(self):
        if not self.selected_name:
            return
        child_name = self._resolve_typed_person(self.input_add_child.text())
        if not child_name or child_name == self.selected_name:
            return
        parent = self.people[self.selected_name]
        if child_name not in parent.children:
            parent.children.append(child_name)
        if child_name in self.people:
            child = self.people[child_name]
            if parent.name not in child.parents:
                child.parents.append(parent.name)
        self.select_person(parent.name)

    def unlink_child(self):
        item = self.list_children.currentItem()
        if not self.selected_name or not item:
            return
        child_name = item.text()
        parent = self.people[self.selected_name]
        if child_name in parent.children:
            parent.children.remove(child_name)
        if child_name in self.people and parent.name in self.people[child_name].parents:
            self.people[child_name].parents.remove(parent.name)
        self.select_person(parent.name)

    def link_sibling(self):
        if not self.selected_name:
            return
        sib_name = self._resolve_typed_person(self.input_add_sibling.text())
        if not sib_name or sib_name == self.selected_name:
            return
        person = self.people[self.selected_name]
        sib = self.people[sib_name]

        shared_parents = list(dict.fromkeys(person.parents + sib.parents))
        if not shared_parents:
            parent_name, ok = QInputDialog.getText(
                self,
                "Shared Parent Required",
                "people.txt stores siblings via shared parents.\nEnter a shared parent's name to link them:",
            )
            parent_name = parent_name.strip()
            if not ok or not parent_name:
                return
            if parent_name not in self.people:
                self.people[parent_name] = Person(parent_name)
            shared_parents = [parent_name]

        for p_name in shared_parents:
            if p_name not in person.parents:
                person.parents.append(p_name)
            if p_name not in sib.parents:
                sib.parents.append(p_name)
            if p_name in self.people:
                par = self.people[p_name]
                if person.name not in par.children:
                    par.children.append(person.name)
                if sib.name not in par.children:
                    par.children.append(sib.name)

        self.select_person(person.name)

    def unlink_sibling(self):
        item = self.list_siblings.currentItem()
        if not self.selected_name or not item:
            return
        sib_name = item.text()
        person = self.people[self.selected_name]
        sib = self.people.get(sib_name)
        if not sib:
            return

        common_parents = [p for p in person.parents if p in sib.parents]
        if not common_parents:
            return

        reply = QMessageBox.question(
            self,
            "Unlink Sibling",
            f"Remove shared parent link(s) ({', '.join(common_parents)}) from {person.name}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        for p_name in common_parents:
            if p_name in person.parents:
                person.parents.remove(p_name)
            if p_name in self.people and person.name in self.people[p_name].children:
                self.people[p_name].children.remove(person.name)

        self.select_person(person.name)

    # --- Middle-Out Generational Solver (Oldest at Top -> Youngest at Bottom) ---
    def _compute_generations(self):
        """
        Builds generations outward from a middle anchor (selected person if linked,
        otherwise the first linked person):
        - Parents expand upward (gen - 1), children expand downward (gen + 1),
          and spouses/siblings align onto the same row (gen).
        - Handles any disconnected linked subtrees via BFS from their own anchor.
        - Shifts all rows so the oldest generation is at the top (row 0) and the
          youngest generation is at the bottom.
        """
        linked_names = [
            name for name, p in self.people.items() if not p.is_unlinked(self.people)
        ]
        if not linked_names:
            return {}

        linked_set = set(linked_names)

        # Build sibling & spouse peer lookup
        peers_same_row = defaultdict(set)
        parent_to_kids = defaultdict(list)
        for name in linked_names:
            for par in self.people[name].parents:
                if par in linked_set:
                    parent_to_kids[par].append(name)
            sp = self.people[name].spouse
            if sp in linked_set:
                peers_same_row[name].add(sp)
                peers_same_row[sp].add(name)

        for kids in parent_to_kids.values():
            for i in range(len(kids)):
                for j in range(i + 1, len(kids)):
                    a, b = kids[i], kids[j]
                    peers_same_row[a].add(b)
                    peers_same_row[b].add(a)

        gen = {}

        def expand_from_seed(seed_name, start_gen=0):
            gen[seed_name] = start_gen
            queue = deque([seed_name])
            while queue:
                curr = queue.popleft()
                c_gen = gen[curr]
                p = self.people[curr]

                # Peers (spouses & siblings) sit on the same generation row
                for peer in peers_same_row[curr]:
                    if peer not in gen:
                        gen[peer] = c_gen
                        queue.append(peer)

                # Parents sit one generation above
                for par in p.parents:
                    if par in linked_set and par not in gen:
                        gen[par] = c_gen - 1
                        queue.append(par)

                # Children sit one generation below
                for ch in p.children:
                    if ch in linked_set and ch not in gen:
                        gen[ch] = c_gen + 1
                        queue.append(ch)

                # Also check if anyone else lists curr as parent or child
                for other_name in linked_names:
                    if other_name in gen:
                        continue
                    other = self.people[other_name]
                    if curr in other.children and other_name not in gen:
                        gen[other_name] = c_gen - 1
                        queue.append(other_name)
                    elif curr in other.parents and other_name not in gen:
                        gen[other_name] = c_gen + 1
                        queue.append(other_name)

        # Start from the selected person if they are in the tree
        primary_seed = (
            self.selected_name if self.selected_name in linked_set else linked_names[0]
        )
        expand_from_seed(primary_seed, 0)

        # Expand any remaining disconnected linked components
        for name in linked_names:
            if name not in gen:
                expand_from_seed(name, 0)

        # Settle peer alignment and strict child-below-parent ordering
        for _ in range(max(40, len(linked_names) * 5)):
            changed = False

            for name in linked_names:
                for peer in peers_same_row[name]:
                    if gen[peer] != gen[name]:
                        target = min(gen[name], gen[peer])
                        gen[name] = target
                        gen[peer] = target
                        changed = True

            for name in linked_names:
                valid_parents = [par for par in self.people[name].parents if par in linked_set]
                if valid_parents:
                    req = 1 + max(gen[par] for par in valid_parents)
                    if gen[name] < req:
                        gen[name] = req
                        changed = True

            if not changed:
                break

        # Shift so row 0 is the oldest generation at the top
        min_g = min(gen.values())
        for name in gen:
            gen[name] -= min_g

        generations = defaultdict(list)
        for name in linked_names:
            generations[gen[name]].append(name)

        return generations

    def _get_parent_anchor_for_child(self, child_name, node_positions, w, h):
        child = self.people.get(child_name)
        if not child:
            return None

        valid_parents = [p for p in child.parents if p in node_positions]
        if not valid_parents:
            return None

        for i in range(len(valid_parents)):
            p1 = valid_parents[i]
            sp1 = self.people[p1].spouse
            if sp1 in valid_parents and sp1 != p1:
                pair = tuple(sorted([p1, sp1]))
                pos1 = node_positions[pair[0]]
                pos2 = node_positions[pair[1]]
                mid_x = (pos1.x() + w / 2.0 + pos2.x() + w / 2.0) / 2.0
                anchor_y = max(pos1.y(), pos2.y()) + h
                return (f"couple:{pair[0]}&{pair[1]}", pair, mid_x, anchor_y)

        if len(valid_parents) >= 2:
            p1, p2 = valid_parents[0], valid_parents[1]
            pair = tuple(sorted([p1, p2]))
            pos1 = node_positions[pair[0]]
            pos2 = node_positions[pair[1]]
            mid_x = (pos1.x() + w / 2.0 + pos2.x() + w / 2.0) / 2.0
            anchor_y = max(pos1.y(), pos2.y()) + h
            return (f"pair:{pair[0]}&{pair[1]}", pair, mid_x, anchor_y)

        p_only = valid_parents[0]
        pos_only = node_positions[p_only]
        return (
            f"single:{p_only}",
            (p_only,),
            pos_only.x() + w / 2.0,
            pos_only.y() + h,
        )

    def _get_role_for_person(self, name):
        if not self.selected_name or self.selected_name not in self.people:
            return None
        if name == self.selected_name:
            return "selected"
        sel = self.people[self.selected_name]
        if sel.spouse == name or self.people[name].spouse == self.selected_name:
            return "spouse"
        if name in sel.parents or self.selected_name in self.people[name].children:
            return "parent"
        if name in sel.children or self.selected_name in self.people[name].parents:
            return "child"
        return None

    def render_full_tree(self):
        self.scene.clear()
        if not self.people:
            return

        w = PersonNodeItem.WIDTH
        h = PersonNodeItem.HEIGHT
        h_gap = 48
        spouse_gap = 12

        generations = self._compute_generations()
        if not generations:
            return

        node_positions = {}
        gen_of = {}
        for g_idx, names in generations.items():
            for n in names:
                gen_of[n] = g_idx

        row_widths = {}
        ordered_units_by_gen = {}
        for gen_idx in sorted(generations.keys()):
            row_names = generations[gen_idx]
            placed = set()
            units = []
            for name in row_names:
                if name in placed:
                    continue
                p = self.people[name]
                sp = p.spouse
                if sp and sp in row_names and sp not in placed:
                    units.append([name, sp])
                    placed.add(name)
                    placed.add(sp)
                else:
                    units.append([name])
                    placed.add(name)

            def unit_sort_key(unit):
                parent_xs = []
                child_xs = []
                for member in unit:
                    for par in self.people[member].parents:
                        if par in node_positions:
                            parent_xs.append(node_positions[par].x())
                    for ch in self.people[member].children:
                        if ch in node_positions:
                            child_xs.append(node_positions[ch].x())
                if parent_xs:
                    return (0, sum(parent_xs) / len(parent_xs), unit[0])
                if child_xs:
                    return (1, sum(child_xs) / len(child_xs), unit[0])
                return (2, 0.0, unit[0])

            units.sort(key=unit_sort_key)

            ordered_units_by_gen[gen_idx] = units
            total_w = 0
            for u_idx, unit in enumerate(units):
                total_w += len(unit) * w + (len(unit) - 1) * spouse_gap
                if u_idx < len(units) - 1:
                    total_w += h_gap
            row_widths[gen_idx] = total_w

        band_edge_counts = defaultdict(int)
        for child_name, child in self.people.items():
            if child_name not in gen_of:
                continue
            c_gen = gen_of[child_name]
            valid_parents = [p for p in child.parents if p in gen_of]
            if valid_parents:
                p_gen = max(gen_of[p] for p in valid_parents)
                band_edge_counts[(p_gen, c_gen)] += 1

        sorted_gens = sorted(ordered_units_by_gen.keys())
        gen_y = {}
        current_y = 0
        rail_pitch = 14

        for g_idx in sorted_gens:
            gen_y[g_idx] = current_y
            max_rails_below = max(
                [cnt for (pg, _), cnt in band_edge_counts.items() if pg == g_idx] + [0]
            )
            gap_below = max(115, 42 + max_rails_below * rail_pitch + 32)
            current_y += h + gap_below

        for gen_idx in sorted_gens:
            y_pos = gen_y[gen_idx]
            cursor_x = -row_widths[gen_idx] / 2
            for unit in ordered_units_by_gen[gen_idx]:
                for m_idx, name in enumerate(unit):
                    node_positions[name] = QPointF(cursor_x, y_pos)
                    role = self._get_role_for_person(name)
                    item = PersonNodeItem(
                        self.people[name],
                        role,
                        self.select_person,
                    )
                    item.setPos(cursor_x, y_pos)
                    self.scene.addItem(item)
                    cursor_x += w + (spouse_gap if m_idx < len(unit) - 1 else 0)
                cursor_x += h_gap

        spouse_pen = QPen(QColor("#b86b7e"), 2.0, Qt.PenStyle.SolidLine)
        spouse_highlight_pen = QPen(COLOR_SPOUSE, 3.2, Qt.PenStyle.SolidLine)
        drawn_spouses = set()
        for name, pos in node_positions.items():
            sp = self.people[name].spouse
            if sp and sp in node_positions:
                pair = tuple(sorted([name, sp]))
                if pair not in drawn_spouses:
                    drawn_spouses.add(pair)
                    sp_pos = node_positions[sp]
                    left_pos, right_pos = (pos, sp_pos) if pos.x() < sp_pos.x() else (sp_pos, pos)
                    line = QGraphicsLineItem(
                        left_pos.x() + w,
                        left_pos.y() + h / 2,
                        right_pos.x(),
                        right_pos.y() + h / 2,
                    )
                    is_sel_spouse = self.selected_name in pair
                    line.setPen(spouse_highlight_pen if is_sel_spouse else spouse_pen)
                    line.setZValue(4 if is_sel_spouse else -1)
                    self.scene.addItem(line)

        linkages = []
        for child_name in node_positions:
            anchor_info = self._get_parent_anchor_for_child(child_name, node_positions, w, h)
            if not anchor_info:
                continue
            source_key, parent_tuple, anchor_x, anchor_y = anchor_info
            c_pos = node_positions[child_name]
            c_gen = gen_of.get(child_name, 1)
            p_gen = max(gen_of.get(p, 0) for p in parent_tuple)
            linkages.append(
                {
                    "source_key": source_key,
                    "parents": parent_tuple,
                    "child": child_name,
                    "start_x": anchor_x,
                    "start_y": anchor_y,
                    "end_x": c_pos.x() + w / 2.0,
                    "end_y": c_pos.y(),
                    "band": (p_gen, c_gen),
                }
            )

        band_groups = defaultdict(list)
        for idx, lk in enumerate(linkages):
            band_groups[lk["band"]].append(idx)

        total_links = len(linkages)
        parent_link_pen = QPen(COLOR_PARENT, 3.0)
        child_link_pen = QPen(COLOR_CHILD, 3.0)

        for lk_idx, lk in enumerate(linkages):
            band_list = band_groups[lk["band"]]
            lane_idx = band_list.index(lk_idx)
            lane_count = len(band_list)

            lane_offset = (lane_idx - (lane_count - 1) / 2.0) * 12.0
            sx = lk["start_x"] + lane_offset
            sy = lk["start_y"]
            ex = lk["end_x"] + lane_offset
            ey = lk["end_y"]

            band_top = sy + 18
            rail_y = band_top + lane_idx * rail_pitch
            if rail_y > ey - 16:
                rail_y = sy + (ey - sy) * 0.5

            path = QPainterPath()
            path.moveTo(sx, sy)
            path.lineTo(sx, rail_y)
            path.lineTo(ex, rail_y)
            path.lineTo(ex, ey)

            pastel = pastel_link_color(lk["source_key"], lk["child"], lk_idx, total_links)
            edge_pen = QPen(pastel, 2.2)
            edge_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            edge_pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)

            path_item = QGraphicsPathItem(path)
            if self.selected_name == lk["child"]:
                path_item.setPen(parent_link_pen)
                path_item.setZValue(5)
            elif self.selected_name in lk["parents"]:
                path_item.setPen(child_link_pen)
                path_item.setZValue(5)
            else:
                path_item.setPen(edge_pen)
                path_item.setZValue(-10 + lane_idx)
            self.scene.addItem(path_item)

        self.scene.setSceneRect(self.scene.itemsBoundingRect().adjusted(-60, -60, 60, 60))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = FamilyTreeEditor()
    window.show()
    sys.exit(app.exec())