import sys

from PySide6.QtWidgets import QApplication, QScrollArea, QLabel
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt


class ImageViewer(QScrollArea):

    def __init__(self, path):
        super().__init__()

        # Load the original image
        self.original = QPixmap(path)

        # Create a label to display the image
        self.label = QLabel()
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Put the label inside the scroll area
        self.setWidget(self.label)
        self.setWidgetResizable(True)

        # Disable horizontal scrolling
        self.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        # Fit the image to the available width
        self.fit_to_width()

    def fit_to_width(self):

        # Check whether the image loaded successfully
        if self.original.isNull():
            self.label.setText("Could not load the image")
            return

        # Get the available width
        width = max(self.viewport().width() - 20, 100)

        # Resize the image while keeping its proportions
        self.label.setPixmap(
            self.original.scaledToWidth(
                width,
                Qt.TransformationMode.SmoothTransformation
            )
        )

    def resizeEvent(self, event):

        # Run the original resize event
        super().resizeEvent(event)

        # Adjust the image to the new window size
        self.fit_to_width()


if __name__ == "__main__":

    app = QApplication(sys.argv)

    
    viewer = ImageViewer("previews/doc_02_redacted_page_1.png")

    # Set the initial window size
    viewer.resize(500, 400)

    # Display the viewer
    viewer.show()

    sys.exit(app.exec())
