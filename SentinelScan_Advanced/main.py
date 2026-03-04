import sys
from PyQt6.QtWidgets import QApplication
from src.gui.main_window import MainWindow

def main():
    """
    Main entry point for SentinelScan Advanced.
    """
    app = QApplication(sys.argv)
    
    # Set application metadata
    app.setApplicationName("SentinelScan Advanced")
    app.setApplicationVersion("1.0.0")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
