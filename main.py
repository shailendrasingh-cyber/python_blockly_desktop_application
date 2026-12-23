import sys
import os
import io
import contextlib

from PyQt5.QtWidgets import QApplication, QMainWindow
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import QObject, pyqtSlot, QUrl
from PyQt5.QtWebChannel import QWebChannel


class Bridge(QObject):

    def __init__(self, view):
        super().__init__()
        self.view = view

    @pyqtSlot(str)
    def runCode(self, code):
        output = self.execute_code(code)
        self.view.page().runJavaScript(f"showOutput(`{output}`)")

    def execute_code(self, code):
        buffer = io.StringIO()
        try:
            with contextlib.redirect_stdout(buffer):
                exec(code, {})
        except Exception as e:
            return str(e)
        return buffer.getvalue()

    @pyqtSlot(str)
    def saveProject(self, xml_text):
        with open("project.xml", "w") as f:
            f.write(xml_text)

    @pyqtSlot()
    def loadProject(self):
        if os.path.exists("project.xml"):
            with open("project.xml", "r") as f:
                xml_text = f.read()

            safe_xml = xml_text.replace("`", "\\`")
            self.view.page().runJavaScript(f"loadWorkspace(`{safe_xml}`)")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("AIBO8 CodeBlocks AI (Lite)")
        self.setGeometry(100, 100, 1000, 600)

        self.view = QWebEngineView()
        self.setCentralWidget(self.view)

        self.bridge = Bridge(self.view)

        self.channel = QWebChannel()
        self.channel.registerObject("pyBridge", self.bridge)
        self.view.page().setWebChannel(self.channel)

        base_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(base_dir, "ui", "index.html")

        self.view.load(QUrl.fromLocalFile(file_path))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
    
    
    