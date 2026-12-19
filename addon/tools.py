"""Optional, local Deckform tools. SPDX-License-Identifier: AGPL-3.0-or-later."""
import hashlib
import html
import json
import math
import os
from pathlib import Path
from time import monotonic

from aqt import dialogs, mw
from aqt.main import ExperimentFlag
from aqt.qt import (
    QComboBox, QDialog, QHBoxLayout, QLabel, QPlainTextEdit, QPushButton,
    QTimer, Qt, QVBoxLayout,
)
from aqt.utils import showWarning


def tool_style(palette):
    paper, sheet, ink, accent, wash, edge = palette
    return f"""
    QDialog {{background:{paper};}}
    QLabel {{color:{ink};}}
    QComboBox, QPushButton, QPlainTextEdit {{
      background:{sheet};color:{ink};border:1px solid {edge};
      border-radius:8px;padding:8px;
    }}
    QPushButton:hover {{background:{wash};color:{accent};}}
    QPushButton#primary {{background:{accent};color:{sheet};font-weight:600;}}
    QPushButton:disabled {{color:gray;}}
    QPlainTextEdit:focus {{border-color:{accent};}}
    """


def browse_style(browser, palette, enabled, folio):
    """Limit styling to the browser window and controls, leaving field contents native."""
    paper, sheet, ink, accent, wash, edge = palette
    table = browser.form.tableView
    tree = browser.sidebarTree
    search = browser.form.searchEdit
    switch = getattr(browser, "_switch", None)
    if not hasattr(browser, "_df_base"):
        if not enabled:
            return
        colors = None
        if switch is not None and isinstance(getattr(switch,"_left_color",None),dict):
            colors = switch._left_color, switch._right_color
        widgets = (browser, table, tree, search, browser.sidebarDockWidget)
        browser._df_base = ([(w, w.styleSheet()) for w in widgets], table.showGrid(),
                            table.verticalHeader().defaultSectionSize(), colors)
    originals, grid, size, colors = browser._df_base
    family = 'font-family:"Georgia";font-size:14px;' if folio else ""
    # Only the built-in Browse editor's surrounding controls. No note reads,
    # contenteditable changes, JavaScript listeners or global editor hooks.
    web = getattr(getattr(browser, "editor", None), "web", None)
    if web is not None:
        chrome = f"""
        body:has(.note-editor) {{background:{paper} !important;}}
        .note-editor .editor-toolbar {{border-color:{edge};}}
        .note-editor .editor-toolbar button:not(:active):not(.active) {{
          background:{sheet};color:{ink};border-color:{edge};
        }}
        .note-editor .editor-toolbar button:enabled:hover {{background:{wash} !important;color:{accent} !important;}}
        .note-editor .editor-toolbar button:disabled {{opacity:.52;}}
        .note-editor .editor-toolbar .label-button,
        .note-editor :is(.field-name,.label-name,.field-label) {{color:{accent};{family}}}
        """ if enabled else ""
        web.eval("""(() => {
          document.getElementById('df-browse-ui')?.remove();
          const css=%s;
          if(css) {
            const style=document.createElement('style');
            style.id='df-browse-ui';
            style.textContent=css;
            document.head.append(style);
          }
        })()""" % json.dumps(chrome))
    if not enabled:
        for w, css in originals:
            w.setStyleSheet(css)
        table.setShowGrid(grid)
        table.verticalHeader().setDefaultSectionSize(size)
        if colors:
            switch._left_color, switch._right_color = colors
            switch.update()
        del browser._df_base
        return
    common = f"color:{ink};border:1px solid {edge};border-radius:{4 if folio else 8}px;"
    fields = f"background:{sheet};{common} padding:6px 8px;selection-background-color:{wash};selection-color:{ink};"
    if colors:
        # Only the window's private switch instance receives new color tokens.
        switch._left_color = dict(colors[0],light=accent,dark=accent)
        switch._right_color = dict(colors[1],light=ink,dark=ink)
        switch.update()
    for widget, original in originals:
        if widget is browser:
            css = f"""
            QMainWindow, QWidget#centralwidget, QWidget#widget, QSplitter::handle {{background:{paper};}}
            QMainWindow::separator {{background:{edge};width:1px;}}
            QMenuBar {{background:{sheet};color:{ink};border-bottom:1px solid {edge};}}
            QMenuBar::item:selected {{background:{wash};color:{accent};}}
            """
        elif widget is browser.sidebarDockWidget:
            css = f"""
            QDockWidget {{background:{paper};color:{ink};}}
            QLineEdit {{ {fields} }}
            QLineEdit:focus {{border-color:{accent};}}
            QToolBar {{background:{paper};border:none;spacing:2px;}}
            QToolButton {{background:transparent;border:none;border-radius:5px;padding:4px;}}
            QToolButton:checked,QToolButton:hover {{background:{wash};}}
            """
        elif widget is search:
            css = f"""
            QComboBox {{ {fields} }}
            QComboBox:focus {{border-color:{accent};}}
            QLineEdit {{background:{sheet};color:{ink};border:none;}}
            QComboBox::drop-down {{border:none;width:20px;}}
            QAbstractItemView {{background:{sheet}; color:{ink};selection-background-color:{wash};selection-color:{ink};}}
            """
        else:
            css = f"""
            QTableView,QTreeView {{background:{sheet};alternate-background-color:{paper};
              {common} selection-background-color:{wash};selection-color:{ink};}}
            QTreeView {{background:{paper};border:none;{family}}}
            QTreeView::item {{padding:4px 0;border-radius:5px;}}
            QHeaderView {{background:{paper};}}
            QHeaderView::section {{background:{paper};color:{accent};border:0;
              padding:6px;font-weight:600;border-bottom:1px solid {edge};{family}}}
            QTableView::item:hover,QTreeView::item:hover {{background:{wash};}}
            QTreeView::item:selected {{background:{wash};color:{accent};}}
            QScrollBar:vertical {{background:{paper};width:10px;}}
            QScrollBar::handle:vertical {{background:{edge};min-height:24px;border-radius:4px;}}
            QScrollBar::handle:vertical:hover {{background:{accent};}}
            QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {{height:0;}}
            QScrollBar::add-page:vertical,QScrollBar::sub-page:vertical {{background:none;}}
            """
        widget.setStyleSheet(original + "\n" + css)
    table.setShowGrid(False)
    table.verticalHeader().setDefaultSectionSize(max(size, 29))


class Notebook(QDialog):
    """One plain-text file per deck, scoped to the current local profile."""

    def __init__(self, did, palette, drafts):
        super().__init__(mw)
        self.setWindowTitle("Deck notes")
        self.resize(470, 350)
        self.setStyleSheet(tool_style(palette))
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        digest = hashlib.sha256(str(mw.pm.profileFolder()).encode()).hexdigest()
        self.folder = Path(__file__).parent / "user_files" / digest
        self.deck = QComboBox()
        for d in mw.col.decks.all_names_and_ids():
            self.deck.addItem(d.name, str(d.id))
        self.deck.setCurrentIndex(max(0, self.deck.findData(str(did))))
        self.editor = QPlainTextEdit()
        self.editor.setPlaceholderText("Write a note for this deck…")
        self.editor.setTabChangesFocus(True)
        self.info = QLabel()
        self.info.setWordWrap(True)
        self.save_timer = QTimer(self)
        self.save_timer.setSingleShot(True)
        self.save_timer.timeout.connect(self.save)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)
        layout.addWidget(self.deck)
        layout.addWidget(self.editor)
        line = QHBoxLayout()
        line.addWidget(self.info, 1)
        if drafts:
            self.create = QPushButton("Draft card")
            self.create.setObjectName("primary")
            self.create.setToolTip("Select text to open a draft in Anki’s Add window")
            self.create.setEnabled(False)
            self.create.clicked.connect(self.make_draft)
            self.editor.selectionChanged.connect(
                lambda: self.create.setEnabled(bool(self.editor.textCursor().selectedText().strip()))
            )
            line.addWidget(self.create)
        layout.addLayout(line)
        self.file = None
        self.dirty = False
        self.deck.currentIndexChanged.connect(self.load)
        self.editor.textChanged.connect(self.changed)
        self.load()

    def load(self):
        if not self.save():
            self.deck.blockSignals(True)
            self.deck.setCurrentIndex(self.deck.findData(self.file.stem))
            self.deck.blockSignals(False)
            return
        self.file = self.folder / (self.deck.currentData() + ".txt")
        try:
            text = self.file.read_text(encoding="utf-8") if self.file.exists() else ""
        except (OSError, UnicodeError):
            self.editor.setReadOnly(True)
            self.info.setText("Could not read this note.")
            text = ""
        else:
            self.editor.setReadOnly(False)
            self.info.setText("Local only · Select text to draft a card" if hasattr(self,"create") else "Local only")
        self.editor.setPlainText(text)
        self.dirty = False
        self.save_timer.stop()

    def changed(self):
        self.dirty = True
        self.save_timer.start(600)

    def save(self):
        if not self.dirty:
            return True
        try:
            self.folder.mkdir(parents=True, exist_ok=True, mode=0o700)
            tmp = self.file.with_suffix(".tmp")
            tmp.write_text(self.editor.toPlainText(), encoding="utf-8")
            os.replace(tmp, self.file)
        except OSError:
            self.info.setText("Save failed. Copy your text before leaving.")
            return False
        self.dirty = False
        self.info.setText("Saved locally")
        return True

    def make_draft(self):
        text = self.editor.textCursor().selectedText().replace("\u2029", "\n").strip()
        if not text or not self.save():
            return
        if any(dialogs.getInstance(key) is not None for key in ("AddCards", "NewAddCards")):
            showWarning("Finish or close the open Add window first. Its draft is unchanged.", parent=self)
            return
        did = int(self.deck.currentData())
        deck = mw.col.decks.get(did, default=False)
        if not deck or deck.get("dyn"):
            showWarning("Choose a regular deck for this card.", parent=self)
            return
        model = mw.col.models.by_name("Basic") or mw.col.models.current()
        if not model or model["type"] != 0 or len(model["flds"]) < 2:
            showWarning("Select a standard note type with at least two fields in Anki first.", parent=self)
            return
        draft = mw.col.new_note(model)
        draft.fields[0] = html.escape(text).replace("\n", "<br>")
        key = "NewAddCards" if mw.col.experiment_enabled(ExperimentFlag.SVELTE_EDITOR) else "AddCards"
        window = dialogs.open(key, mw)
        window.set_note(draft, deck_id=did)
        window.activateWindow()

    def done(self, result):
        if self.save():
            super().done(result)

    def closeEvent(self, event):
        if self.save():
            super().closeEvent(event)
        else:
            event.ignore()


class Pomodoro:
    """One deadline timer. Seconds repaint only while the control is visible."""

    def __init__(self, prefs, status, notify, colors):
        self.prefs, self.status, self.notify, self.colors = prefs, status, notify, colors
        self.timer = QTimer(mw)
        self.timer.setSingleShot(True)
        self.timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.timer.timeout.connect(self.complete)
        self.window = None
        self.phase = ""
        self.remaining = 0

    def seconds(self):
        return max(0, math.ceil(self.end - monotonic())) if self.timer.isActive() else self.remaining

    def open(self):
        if self.window is None:
            self.window = QDialog(mw)
            self.window.setWindowTitle("Pomodoro")
            self.window.setMinimumWidth(290)
            layout = QVBoxLayout(self.window)
            layout.setContentsMargins(24, 22, 24, 22)
            self.label = QLabel()
            self.time = QLabel()
            self.time.setStyleSheet("font-size:38px;font-weight:600;padding:10px")
            for w in (self.label, self.time):
                w.setAlignment(Qt.AlignmentFlag.AlignCenter)
                layout.addWidget(w)
            self.primary = QPushButton()
            self.primary.setObjectName("primary")
            self.primary.clicked.connect(self.toggle)
            layout.addWidget(self.primary)
            reset = QPushButton("Reset session")
            reset.clicked.connect(self.reset)
            layout.addWidget(reset)
            self.pulse = QTimer(self.window)
            self.pulse.timeout.connect(self.paint)
            self.window.finished.connect(lambda _: self.pulse.stop())
        self.window.setStyleSheet(tool_style(self.colors()))
        self.paint()
        if self.timer.isActive():
            self.pulse.start(1000)
        self.window.show()
        self.window.raise_()
        self.window.activateWindow()

    def paint(self):
        if not self.window:
            return
        running = self.timer.isActive()
        self.label.setText(self.phase or "Focus")
        seconds = self.seconds() if self.phase else self.prefs()["focus"] * 60
        self.time.setText("%02d:%02d" % divmod(seconds, 60))
        self.primary.setText("Pause" if running else "Start " + (self.phase or "Focus").lower()
                             if seconds in (self.prefs()["focus"]*60, self.prefs()["rest"]*60) else "Resume")

    def toggle(self):
        if self.timer.isActive():
            self.remaining = self.seconds()
            self.timer.stop()
            self.pulse.stop()
        else:
            if not self.phase:
                self.phase = "Focus"
                self.remaining = self.prefs()["focus"] * 60
            self.end = monotonic() + self.remaining
            self.timer.start(self.remaining * 1000)
            if self.window and self.window.isVisible():
                self.pulse.start(1000)
        self.paint()
        self.status()

    def complete(self):
        self.timer.stop()
        if self.window:
            self.pulse.stop()
        self.phase = "Break" if self.phase == "Focus" else "Focus"
        self.remaining = 60 * self.prefs()["rest" if self.phase == "Break" else "focus"]
        self.paint()
        self.status()
        self.notify("Time for a break" if self.phase == "Break" else "Break complete")

    def reset(self):
        self.timer.stop()
        self.phase = ""
        self.remaining = 0
        if self.window:
            self.pulse.stop()
        self.paint()
        self.status()
