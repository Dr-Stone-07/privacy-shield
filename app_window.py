import sys   # used when starting and closing the application
import os    # provides functions for working with file paths
import io    # keeps the thumbnail in memory (no file is written to the disk)

import pymupdf
from PIL import Image, ImageOps
from document_pipeline import redact_document

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QCheckBox,        # the tick boxes
    QFileDialog,
    QHBoxLayout,
    QVBoxLayout,
    QStackedLayout,  # shows ONE of several widgets at a time
    QScrollArea,
    QProgressBar     # The busy bar
)

from PySide6.QtGui import QPixmap    # an image that a QLabel can show
from PySide6.QtCore import Qt, Signal, QThread    # The QThread

# The file types the app accepts (used for dropping)
SUPPORTED = (".pdf", ".png", ".jpg", ".jpeg")

# The size of the thumbnail in pixels (smaller, so the tick boxes fit)
THUMB_SIZE = 170

# The types the user can choose.
# (the key that find_pii uses, the text shown to the user)
TYPE_OPTIONS = [
    ("phone", "Phone numbers"),
    ("email", "Emails"),
    ("card", "Card numbers"),
    ("nic", "ID numbers (NIC)"),
]

# Button looks
GREEN_BUTTON = (
    "QPushButton { padding: 14px 28px; font-size: 16px; font-weight: bold;"
    " background: #2e8b57; color: white; border: none; border-radius: 8px; }"
    "QPushButton:hover { background: #3aa86b; }"
    "QPushButton:disabled { background: #444; color: #888; }"
)

LINK_BUTTON = (
    "QPushButton { color: gray; border: none; padding: 6px; }"
    "QPushButton:hover { color: white; }"
)

# The small < and > buttons of the preview
NAV_BUTTON = (
    "QPushButton { padding: 4px 14px; font-size: 16px; font-weight: bold; }"
    "QPushButton:disabled { color: #555; }"
)

# The look of the busy bar
PROGRESS_BAR = (
    "QProgressBar { border: none; background: #333; border-radius: 5px; }"
    "QProgressBar::chunk { background: #2e8b57; border-radius: 5px; }"
)


# Make a small picture of the first page, and a short info text.
# Everything stays in memory: no thumbnail file is saved.
def make_thumbnail(path, size=THUMB_SIZE):

    if path.lower().endswith(".pdf"):

        doc = pymupdf.open(path)

        try:

            if doc.needs_pass:
                raise ValueError("The PDF needs a password")

            page_count = len(doc)

            if page_count == 0:
                raise ValueError("The PDF has no pages")

            # Draw page 1 as an image, and keep it as PNG bytes
            png_bytes = doc[0].get_pixmap(matrix=pymupdf.Matrix(1, 1)).tobytes("png")

        finally:
            doc.close()

        info = f"PDF, {page_count} page" + ("s" if page_count != 1 else "")

    else:

        with Image.open(path) as img:

            # Fix the rotation of phone photos, then make the image smaller
            img = ImageOps.exif_transpose(img)
            img = img.convert("RGB")
            img.thumbnail((size * 2, size * 2))

            buffer = io.BytesIO()
            img.save(buffer, format="PNG")
            png_bytes = buffer.getvalue()

        info = "Image"

    # Turn the PNG bytes into a QPixmap, and fit it into the box
    pixmap = QPixmap()

    if not pixmap.loadFromData(png_bytes):
        raise ValueError("Could not read the picture")

    pixmap = pixmap.scaled(
        size,
        size,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation
    )

    return pixmap, info


class DropBox(QFrame):

    file_chosen = Signal(str)               # a file was added (it is shown, not processed yet)
    process_requested = Signal(str, object) # the file path AND the set of chosen types
    file_removed = Signal()                 # the user removed the file
    error_happened = Signal(str)            # a message for the user

    def __init__(self):
        super().__init__()

        # Name used by the style rules below (so only this frame gets the border)
        self.setObjectName("dropbox")

        # Allow this box to accept dragged files
        self.setAcceptDrops(True)

        # Store the two border styles
        self.normal_style = "QFrame#dropbox { border: 2px dashed gray; }"
        self.drag_style = "QFrame#dropbox { border: 3px solid #2e8b57; }"

        # Set the normal border
        self.setStyleSheet(self.normal_style)

        # The path of the file that is shown now (None = no file yet)
        self.current_path = None

        # ---------- View 1: no file yet ----------
        self.select_button = QPushButton("Select PDF or image")
        self.select_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.select_button.setStyleSheet(GREEN_BUTTON)
        self.select_button.clicked.connect(self.choose_file)

        self.hint = QLabel("or drop a PDF or image here")
        self.hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.hint.setStyleSheet("color: gray;")

        empty_layout = QVBoxLayout()
        empty_layout.addStretch(1)
        empty_layout.addWidget(self.select_button, alignment=Qt.AlignmentFlag.AlignCenter)
        empty_layout.addWidget(self.hint)
        empty_layout.addStretch(1)

        self.empty_view = QWidget()
        self.empty_view.setLayout(empty_layout)

        # ---------- View 2: a file is added ----------
        self.thumbnail = QLabel()
        self.thumbnail.setStyleSheet("border: 1px solid #555;")

        self.name_label = QLabel()
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_label.setWordWrap(True)
        self.name_label.setStyleSheet("font-weight: bold;")

        self.info_label = QLabel()
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.info_label.setStyleSheet("color: gray;")

        # What to hide
        # "Hide all" ticks or unticks every type below it.
        self.all_box = QCheckBox("Hide all sensitive data")
        self.all_box.setChecked(True)
        self.all_box.clicked.connect(self.on_all_clicked)

        # Names need the NER model (Week 5). Until then the box is disabled,
        # and the text says clearly that names stay visible.
        self.names_box = QCheckBox("Names (not available yet: names stay visible)")
        self.names_box.setEnabled(False)

        # One box for each type in TYPE_OPTIONS. All are ticked at the start (safe default).
        self.type_boxes = {}

        for key, label in TYPE_OPTIONS:
            box = QCheckBox(label)
            box.setChecked(True)
            box.clicked.connect(self.on_type_clicked)
            self.type_boxes[key] = box

        # Shown only when nothing is ticked
        self.choice_hint = QLabel("Tick at least one type.")
        self.choice_hint.setStyleSheet("color: #e0a030;")
        self.choice_hint.hide()

        ticks_layout = QVBoxLayout()
        ticks_layout.setContentsMargins(0, 0, 0, 0)
        ticks_layout.setSpacing(2)
        ticks_layout.addWidget(self.all_box)
        ticks_layout.addWidget(self.names_box)

        for box in self.type_boxes.values():
            ticks_layout.addWidget(box)

        ticks_layout.addWidget(self.choice_hint)

        self.ticks = QWidget()
        self.ticks.setLayout(ticks_layout)

        # The next-step button
        self.process_button = QPushButton("Hide private data")
        self.process_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.process_button.setStyleSheet(GREEN_BUTTON)
        self.process_button.clicked.connect(self.request_processing)

        self.remove_button = QPushButton("Remove file")
        self.remove_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.remove_button.setStyleSheet(LINK_BUTTON)
        self.remove_button.clicked.connect(self.clear_file)

        # The file (left) and the tick boxes (right) are side by side

        # Keep the name and info under the thumbnail from getting too wide
        self.name_label.setMaximumWidth(220)
        self.info_label.setMaximumWidth(220)

        # Left column: thumbnail, name, info
        file_column = QVBoxLayout()
        file_column.addWidget(self.thumbnail, alignment=Qt.AlignmentFlag.AlignCenter)
        file_column.addWidget(self.name_label)
        file_column.addWidget(self.info_label)

        # One row: the left column, a gap, then the tick boxes
        side_by_side = QHBoxLayout()
        side_by_side.addStretch(1)
        side_by_side.addLayout(file_column)
        side_by_side.addSpacing(40)
        side_by_side.addWidget(self.ticks, alignment=Qt.AlignmentFlag.AlignVCenter)
        side_by_side.addStretch(1)

        # The row, then the two buttons under it
        file_layout = QVBoxLayout()
        file_layout.addStretch(1)
        file_layout.addLayout(side_by_side)
        file_layout.addSpacing(16)
        file_layout.addWidget(self.process_button, alignment=Qt.AlignmentFlag.AlignCenter)
        file_layout.addWidget(self.remove_button, alignment=Qt.AlignmentFlag.AlignCenter)
        file_layout.addStretch(1)

        self.file_view = QWidget()
        self.file_view.setLayout(file_layout)

        # Show ONE view at a time
        self.stack = QStackedLayout()
        self.stack.addWidget(self.empty_view)   # index 0
        self.stack.addWidget(self.file_view)    # index 1
        self.setLayout(self.stack)

    # The user clicked "Hide all sensitive data"
    def on_all_clicked(self, checked):

        for box in self.type_boxes.values():
            box.setChecked(checked)

        self.update_choice()

    # The user clicked one type. "Hide all" is ticked only if every type is ticked.
    def on_type_clicked(self, checked):

        all_ticked = all(box.isChecked() for box in self.type_boxes.values())

        self.all_box.setChecked(all_ticked)

        self.update_choice()

    # The set of chosen types, like {"phone", "email"}
    def selected_types(self):

        return {key for key, box in self.type_boxes.items() if box.isChecked()}

    # The green button works only if something is ticked
    def update_choice(self):

        has_choice = len(self.selected_types()) > 0

        self.process_button.setEnabled(has_choice)
        self.choice_hint.setVisible(not has_choice)

    # Back to the safe default (everything ticked)
    def reset_ticks(self):

        self.all_box.setChecked(True)

        for box in self.type_boxes.values():
            box.setChecked(True)

        self.update_choice()

    # NEW: while a file is processed, the user must not change anything
    def set_busy(self, busy):

        # Greys out and blocks the thumbnail, the tick boxes, and the buttons
        self.file_view.setEnabled(not busy)

        # No new files while we work
        self.setAcceptDrops(not busy)

    def choose_file(self):

        # Open the Windows file window. It returns (path, selected filter).
        # Keep the file types in the filter text in sync with SUPPORTED.
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select a PDF or image",
            "",
            "PDF and images (*.pdf *.png *.jpg *.jpeg)"
        )

        # An empty path means the user pressed Cancel
        if path:
            self.set_file(path)

    def set_file(self, path):

        # Make the thumbnail first. If it fails, keep what is shown now.
        try:
            pixmap, info = make_thumbnail(path)

        except (ValueError, OSError, RuntimeError):
            # The file is damaged, empty, or password-protected.
            # The message does not contain the file name.
            self.error_happened.emit(
                "Could not open this file. It may be damaged or password-protected."
            )
            return

        self.current_path = path

        self.thumbnail.setPixmap(pixmap)
        self.name_label.setText(os.path.basename(path))
        self.info_label.setText(info)

        # Every new file starts with everything ticked
        self.reset_ticks()

        # Switch to the file view
        self.stack.setCurrentIndex(1)

        self.file_chosen.emit(path)

    def clear_file(self):

        self.current_path = None

        # Remove the picture of the original page from memory
        self.thumbnail.clear()

        # Back to the safe default
        self.reset_ticks()

        # Back to the "select a file" view
        self.stack.setCurrentIndex(0)

        self.file_removed.emit()

    def request_processing(self):

        types = self.selected_types()

        # Send the chosen types together with the path
        if self.current_path and types:
            self.process_requested.emit(self.current_path, types)

    def path_from_event(self, event):

        # Return the path of the first dragged file, or None if we do not accept it
        if not event.mimeData().hasUrls():
            return None

        urls = event.mimeData().urls()

        if not urls:
            return None

        path = urls[0].toLocalFile()

        if path.lower().endswith(SUPPORTED):
            return path

        return None

    def dragEnterEvent(self, event):

        if self.path_from_event(event):

            # Accept the drag and turn the border green
            event.acceptProposedAction()
            self.setStyleSheet(self.drag_style)

        else:
            event.ignore()

    def dragLeaveEvent(self, event):

        # Restore the normal dashed border
        self.setStyleSheet(self.normal_style)

        event.accept()

    def dropEvent(self, event):

        # Restore the normal dashed border
        self.setStyleSheet(self.normal_style)

        path = self.path_from_event(event)

        if path:
            self.set_file(path)
            event.acceptProposedAction()

        else:
            event.ignore()


# The result area. It is shown only after the data is hidden.
# It shows ONE page at a time, with < and > buttons.
# It only ever receives the paths of REDACTED page pictures.
# The Save button comes in Topic 5.
class PreviewPanel(QFrame):

    new_file_requested = Signal()     # the user wants to process another file

    def __init__(self):
        super().__init__()

        # Name used by the style rule below
        self.setObjectName("preview")
        self.setStyleSheet("QFrame#preview { border: 2px dashed gray; }")

        # The redacted page pictures, and which one is shown
        self.pages = []
        self.page_index = 0

        # The page picture at full size. We always scale from this one.
        self.original = None

        # The label that shows the picture (or a short message)
        self.image_label = QLabel("Preview")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # The scroll area holds the label, so a tall page can be scrolled
        self.scroll = QScrollArea()
        self.scroll.setWidget(self.image_label)
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setStyleSheet("QScrollArea { border: none; }")

        # The page buttons: [<]  Page 1 of 2  [>]
        self.prev_button = QPushButton("<")
        self.prev_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.prev_button.setStyleSheet(NAV_BUTTON)
        self.prev_button.clicked.connect(self.go_previous)

        self.next_button = QPushButton(">")
        self.next_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.next_button.setStyleSheet(NAV_BUTTON)
        self.next_button.clicked.connect(self.go_next)

        self.page_label = QLabel("Page 1 of 1")
        self.page_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        nav_layout = QHBoxLayout()
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.addStretch(1)
        nav_layout.addWidget(self.prev_button)
        nav_layout.addWidget(self.page_label)
        nav_layout.addWidget(self.next_button)
        nav_layout.addStretch(1)

        # A widget around the row, so we can hide the whole row at once
        self.nav = QWidget()
        self.nav.setLayout(nav_layout)
        self.nav.hide()

        # Goes back to the "select a file" step
        self.new_button = QPushButton("Process another file")
        self.new_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.new_button.setStyleSheet(LINK_BUTTON)
        self.new_button.clicked.connect(self.request_new_file)

        layout = QVBoxLayout()
        layout.addWidget(self.scroll, 1)
        layout.addWidget(self.nav)
        layout.addWidget(self.new_button, alignment=Qt.AlignmentFlag.AlignCenter)
        self.setLayout(layout)

    # Show a list of REDACTED page pictures, starting with page 1
    def show_pages(self, paths):

        if not paths:
            self.clear_page()
            self.image_label.setText("The result has no pages to show.")
            return

        self.pages = list(paths)
        self.page_index = 0
        self.show_current()

    # Load and show the picture of the current page
    def show_current(self):

        pixmap = QPixmap(self.pages[self.page_index])

        # QPixmap does not raise an error for a missing or broken file
        if pixmap.isNull():
            self.original = None
            self.image_label.clear()
            self.image_label.setText("Could not show this page.")

        else:
            self.original = pixmap
            self.fit_to_width()

        self.update_nav()

        # A new page starts at the top
        self.scroll.verticalScrollBar().setValue(0)

    # Update the page label and the buttons
    def update_nav(self):

        count = len(self.pages)

        # No buttons for a single page
        self.nav.setVisible(count > 1)

        self.page_label.setText(f"Page {self.page_index + 1} of {count}")

        self.prev_button.setEnabled(self.page_index > 0)
        self.next_button.setEnabled(self.page_index < count - 1)

    # Go to the previous page (stops at the first page)
    def go_previous(self):

        if self.page_index > 0:
            self.page_index -= 1
            self.show_current()

    # Go to the next page (stops at the last page)
    def go_next(self):

        if self.page_index < len(self.pages) - 1:
            self.page_index += 1
            self.show_current()

    # Scale the full-size picture to the width of the visible area
    def fit_to_width(self):

        if self.original is None:
            return

        width = max(self.scroll.viewport().width() - 20, 100)

        self.image_label.setPixmap(
            self.original.scaledToWidth(width, Qt.TransformationMode.SmoothTransformation)
        )

    # Remove the pictures and show the default text again
    def clear_page(self):

        self.pages = []
        self.page_index = 0
        self.original = None
        self.image_label.clear()
        self.image_label.setText("Preview")
        self.nav.hide()

    # Show a short message instead of a picture
    def set_text(self, text):

        self.original = None
        self.image_label.setText(text)

    def request_new_file(self):

        self.new_file_requested.emit()

    # Qt calls this every time the panel changes size
    def resizeEvent(self, event):

        super().resizeEvent(event)
        self.fit_to_width()


# The worker. It runs the slow job in its own thread.
# IMPORTANT: run() must never touch a widget or a QPixmap. It only sends signals.
class ProcessWorker(QThread):

    result_ready = Signal(object)    # the finished result (a dictionary)
    failed = Signal(str)             # only the error TYPE, never the message

    def __init__(self, path, types, parent=None):
        super().__init__(parent)

        self.path = path
        self.types = types

    # Qt runs this in the new thread, after start() is called
    def run(self):

        try:
            result = redact_document(self.path, types=self.types)

        except Exception as error:
            # An error message can contain a file name or a private value,
            # so we send only the name of the error type.
            self.failed.emit(type(error).__name__)
            return

        self.result_ready.emit(result)


class MainWindow(QWidget):

    def __init__(self):
        super().__init__()

        # The worker that is running now (None = nothing is running)
        self.worker = None

        # Create the three areas
        left = DropBox()
        preview = PreviewPanel()
        bottom = QLabel("Chat")

        # Keep references to the widgets we change later
        self.left = left
        self.preview = preview
        self.bottom = bottom

        # The busy bar. Range 0 to 0 means "busy": it moves, but shows no percent.
        # The pipeline does not report its progress, and a made-up percent would be a lie.
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(10)
        self.progress.setStyleSheet(PROGRESS_BAR)
        self.progress.hide()

        # Connect the signals to methods
        self.left.file_chosen.connect(self.on_file_chosen)
        self.left.process_requested.connect(self.on_process_requested)
        self.left.file_removed.connect(self.on_file_removed)
        self.left.error_happened.connect(self.bottom.setText)
        self.preview.new_file_requested.connect(self.on_new_file_requested)

        # Center the text inside the chat label and give it a dashed border
        bottom.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bottom.setStyleSheet("border: 2px dashed gray;")

        # The preview is hidden until there is a result to show
        preview.hide()

        # Arrange the file area and the preview in a row.
        # Only one of them is visible at a time, so it fills the whole row.
        top_row = QHBoxLayout()
        top_row.addWidget(left, 1)
        top_row.addWidget(preview, 1)

        # Arrange the top row, the busy bar, and the bottom label in a column
        main = QVBoxLayout()
        main.addLayout(top_row, 3)
        main.addWidget(self.progress)      # NEW
        main.addWidget(bottom, 1)

        # Apply the main layout to the window
        self.setLayout(main)

        # Set the window title and size
        self.setWindowTitle("Privacy Shield")
        self.resize(900, 700)

    # Show only the file area (states 1 and 2)
    def show_input_view(self):

        self.preview.hide()
        self.left.show()

    # Show only the preview. The caller puts the pictures in the preview first.
    def show_result_view(self):

        self.left.hide()
        self.preview.show()

    def on_file_chosen(self, path):

        # A new file has no result yet, so the old pictures go
        self.preview.clear_page()
        self.show_input_view()

        self.bottom.setText('File added. Press "Hide private data" to start.')

    # CHANGED: the job now runs in a worker thread, so the window never freezes
    def on_process_requested(self, path, types):

        # Never start a second job while one is running
        if self.worker is not None:
            return

        # Block the file area and show the busy bar
        self.left.set_busy(True)
        self.progress.show()

        self.bottom.setText(
            "Working... the first file takes longer, because the models load. Please wait."
        )

        # Make the worker and connect its signals (they arrive in THIS thread)
        worker = ProcessWorker(path, types, self)
        worker.result_ready.connect(self.on_result_ready)
        worker.failed.connect(self.on_failed)
        worker.finished.connect(self.on_worker_finished)

        # Keep a reference, so Python cannot delete the thread while it runs
        self.worker = worker

        worker.start()

    # The job is over (it worked or it failed): the window can be used again
    def finish_processing(self):

        self.progress.hide()
        self.left.set_busy(False)

    # The worker sent a result
    def on_result_ready(self, result):

        self.finish_processing()

        if not result["pages"]:
            self.bottom.setText("The result has no pages to show.")
            return

        # Give ALL redacted pages to the preview
        self.preview.show_pages(result["pages"])
        self.show_result_view()

        page_count = len(result["pages"])

        self.bottom.setText(
            f"Done! I hid {len(result['hidden'])} items on "
            f"{page_count} page{'s' if page_count != 1 else ''}. "
            "Names are not hidden yet."
        )

    # The worker sent an error. We show only the error TYPE.
    def on_failed(self, error_name):

        self.finish_processing()

        self.bottom.setText(f"Could not process this file ({error_name}).")

    # The thread has really ended, so it can be deleted
    def on_worker_finished(self):

        if self.worker is not None:
            self.worker.deleteLater()
            self.worker = None

    def on_file_removed(self):

        # No file means no preview
        self.preview.clear_page()
        self.show_input_view()

        self.bottom.setText("Chat")

    # The user pressed "Process another file"
    def on_new_file_requested(self):

        # clear_file() also removes the old page picture from memory,
        # and it sends file_removed, which shows the file area again
        self.left.clear_file()

    # If the user closes the window while we work, wait for the thread to end.
    # Closing with a running thread would crash with "Destroyed while thread is still running".
    def closeEvent(self, event):

        if self.worker is not None and self.worker.isRunning():
            self.worker.wait()

        event.accept()


# The start block. Without it, Python defines everything and then stops,
# so no window opens and no error is shown.
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())