import sys

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QHBoxLayout,
    QVBoxLayout
)

from PySide6.QtCore import Qt


class MainWindow(QWidget):

    def __init__(self):
        super().__init__()

        # Create the three labels
        left = QLabel("Drop a PDF or image here")
        right = QLabel("Preview")
        bottom = QLabel("Chat")

        # Same look for all three labels
        for label in (left, right, bottom):
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setStyleSheet("border: 2px dashed gray;")

        # Center the text inside each label
        left.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bottom.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Add a dashed border to each label
        left.setStyleSheet("border: 2px dashed gray;")
        right.setStyleSheet("border: 2px dashed gray;")
        bottom.setStyleSheet("border: 2px dashed gray;")

        # Arrange the left and right labels in a row
        top_row = QHBoxLayout()
        top_row.addWidget(left)
        top_row.addWidget(right)

        # Arrange the top row and bottom label in a column
        main = QVBoxLayout()
        main.addLayout(top_row, 3)
        main.addWidget(bottom, 1)

        # Apply the main layout to the window
        self.setLayout(main)

        # Set the window title and size
        self.setWindowTitle("Privacy Shield")
        self.resize(900, 600)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
