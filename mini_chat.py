import sys
import html

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QTextBrowser,
    QLineEdit,
    QPushButton,
    QHBoxLayout,
    QVBoxLayout
)


class MiniChat(QWidget):

    def __init__(self):
        super().__init__()

        # Create the chat history area
        self.history = QTextBrowser()
        self.history.setOpenLinks(False)

        # Create the message input box
        self.input = QLineEdit()
        self.input.setPlaceholderText("Type here...")

        # Create the Send button
        send_button = QPushButton("Send")

        # Connect the button and Enter key to the send method
        send_button.clicked.connect(self.send)
        self.input.returnPressed.connect(self.send)

        # Arrange the input box and button horizontally
        row = QHBoxLayout()
        row.addWidget(self.input, 1)
        row.addWidget(send_button)

        # Arrange the chat history and input row vertically
        layout = QVBoxLayout()
        layout.addWidget(self.history, 1)
        layout.addLayout(row)

        self.setLayout(layout)

    def send(self):

        # Get the message and remove unnecessary spaces
        text = self.input.text().strip()

        # Do not send an empty message
        if not text:
            return

        # Clear the input box
        self.input.clear()

        # Display the user's message
        self.history.append("<b>You:</b> " + html.escape(text))

        # Display the bot's response
        self.history.append("<b>Bot:</b> I heard: " + html.escape(text))


if __name__ == "__main__":

    app = QApplication(sys.argv)

    chat = MiniChat()
    chat.resize(400, 300)
    chat.show()

    sys.exit(app.exec())
