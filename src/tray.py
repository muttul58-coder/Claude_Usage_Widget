"""System tray integration for Claude Usage Widget."""

from PyQt6.QtGui import QAction, QIcon, QPixmap, QPainter, QColor, QFont
from PyQt6.QtWidgets import QMenu, QSystemTrayIcon

from .constants import APP_NAME


def create_default_icon() -> QIcon:
    """Create a simple default icon programmatically."""
    pixmap = QPixmap(64, 64)
    pixmap.fill(QColor(0, 0, 0, 0))
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setBrush(QColor("#D97706"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(4, 4, 56, 56, 12, 12)
    painter.setPen(QColor("white"))
    painter.setFont(QFont("Segoe UI", 30, QFont.Weight.Bold))
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "C")
    painter.end()
    return QIcon(pixmap)


from PyQt6.QtCore import Qt


class TrayManager:
    """Manages the system tray icon and menu."""

    def __init__(self, main_window):
        self.main_window = main_window
        self.tray_icon = QSystemTrayIcon(main_window)
        self.tray_icon.setIcon(create_default_icon())
        self.tray_icon.setToolTip(APP_NAME)
        self._setup_menu()
        self.tray_icon.activated.connect(self._on_activated)
        self.tray_icon.show()
        # Give main window reference to tray
        main_window.tray_icon = self.tray_icon

    def _setup_menu(self):
        menu = QMenu()

        self.usage_action = QAction("사용량: 조회 중...", self.main_window)
        self.usage_action.setEnabled(False)
        menu.addAction(self.usage_action)

        self.reset_action = QAction("재설정: 조회 중...", self.main_window)
        self.reset_action.setEnabled(False)
        menu.addAction(self.reset_action)

        menu.addSeparator()

        show_action = QAction("창 열기", self.main_window)
        show_action.triggered.connect(self._show_window)
        menu.addAction(show_action)

        refresh_action = QAction("새로고침", self.main_window)
        refresh_action.triggered.connect(self._refresh)
        menu.addAction(refresh_action)

        menu.addSeparator()

        quit_action = QAction("종료", self.main_window)
        quit_action.triggered.connect(self._quit)
        menu.addAction(quit_action)

        self.tray_icon.setContextMenu(menu)

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            if self.main_window.isVisible():
                self.main_window.hide()
            else:
                self._show_window()

    def _show_window(self):
        self.main_window.show()
        self.main_window.raise_()
        self.main_window.activateWindow()

    def _refresh(self):
        central = self.main_window.centralWidget()
        if hasattr(central, "_refresh_usage"):
            central._refresh_usage()

    def _quit(self):
        self.tray_icon.hide()
        from PyQt6.QtWidgets import QApplication

        QApplication.quit()

    def update_usage(self, usage_info):
        """Update tray tooltip and menu with usage data."""
        if usage_info is None:
            self.tray_icon.setToolTip(f"{APP_NAME} - 연결 실패")
            self.usage_action.setText("사용량: 조회 실패")
            self.reset_action.setText("재설정: 조회 실패")
            return

        summary = usage_info.taskbar_summary()
        tooltip = f"{APP_NAME} - [{summary}]"
        self.tray_icon.setToolTip(tooltip)
        self.usage_action.setText(
            f"사용량: {usage_info.tokens_used:,} / {usage_info.tokens_limit:,} "
            f"({usage_info.usage_percent:.0f}%)"
        )
        self.reset_action.setText(f"재설정: {usage_info.reset_time_remaining()}")
