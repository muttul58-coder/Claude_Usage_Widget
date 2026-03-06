#!/usr/bin/env python3
"""Claude Usage Widget - Main entry point.

A desktop widget to monitor Anthropic Claude API usage and rate limits.
Shows usage stats and reset time in the taskbar and system tray.
"""

import sys

from PyQt6.QtWidgets import QApplication

from src.constants import APP_NAME
from src.tray import TrayManager
from src.widgets import DashboardWidget, MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setQuitOnLastWindowClosed(False)

    window = MainWindow()
    tray = TrayManager(window)

    # Connect dashboard usage updates to tray
    def on_central_changed():
        central = window.centralWidget()
        if isinstance(central, DashboardWidget):
            original_update = central._update_display

            def patched_update(info):
                original_update(info)
                tray.update_usage(info)

            central._update_display = patched_update

    # Patch when dashboard is shown
    original_set_central = window.setCentralWidget

    def patched_set_central(widget):
        original_set_central(widget)
        on_central_changed()

    window.setCentralWidget = patched_set_central

    # Show window
    window.show()

    # If dashboard is already loaded (auto-login), patch it
    on_central_changed()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
