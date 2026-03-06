"""PyQt6 widgets for Claude Usage Widget."""

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QIcon
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .api_service import AnthropicAPIService, RateLimitInfo
from .constants import APP_NAME, POLL_INTERVAL_MS
from .key_manager import delete_api_key, load_api_key, save_api_key


class LoginWidget(QWidget):
    """Login widget for API key input."""

    login_success = pyqtSignal(str)  # emits API key on success

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(15)

        # Title
        title = QLabel("Claude API 로그인")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Description
        desc = QLabel("Anthropic API 키를 입력하세요.\n키는 안전하게 OS 키체인에 저장됩니다.")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setStyleSheet("color: #666;")
        layout.addWidget(desc)

        layout.addSpacing(10)

        # API Key input
        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("sk-ant-api03-...")
        self.key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.key_input.setMinimumHeight(40)
        self.key_input.setStyleSheet(
            "QLineEdit { padding: 8px; border: 2px solid #ddd; border-radius: 6px; "
            "font-size: 14px; } QLineEdit:focus { border-color: #D97706; }"
        )
        self.key_input.returnPressed.connect(self._on_login)
        layout.addWidget(self.key_input)

        # Show/Hide toggle
        toggle_layout = QHBoxLayout()
        self.show_key_btn = QPushButton("키 표시")
        self.show_key_btn.setCheckable(True)
        self.show_key_btn.setStyleSheet(
            "QPushButton { border: none; color: #D97706; font-size: 12px; }"
        )
        self.show_key_btn.toggled.connect(self._toggle_key_visibility)
        toggle_layout.addStretch()
        toggle_layout.addWidget(self.show_key_btn)
        layout.addLayout(toggle_layout)

        # Login button
        self.login_btn = QPushButton("로그인")
        self.login_btn.setMinimumHeight(45)
        self.login_btn.setStyleSheet(
            "QPushButton { background-color: #D97706; color: white; border: none; "
            "border-radius: 6px; font-size: 16px; font-weight: bold; } "
            "QPushButton:hover { background-color: #B45309; } "
            "QPushButton:pressed { background-color: #92400E; } "
            "QPushButton:disabled { background-color: #ccc; }"
        )
        self.login_btn.clicked.connect(self._on_login)
        layout.addWidget(self.login_btn)

        # Status label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)

        layout.addStretch()

    def _toggle_key_visibility(self, checked: bool):
        if checked:
            self.key_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.show_key_btn.setText("키 숨기기")
        else:
            self.key_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.show_key_btn.setText("키 표시")

    def _on_login(self):
        api_key = self.key_input.text().strip()
        if not api_key:
            self.status_label.setText("API 키를 입력하세요")
            self.status_label.setStyleSheet("color: red;")
            return

        self.login_btn.setEnabled(False)
        self.status_label.setText("확인 중...")
        self.status_label.setStyleSheet("color: #666;")

        # Force UI update
        from PyQt6.QtCore import QCoreApplication

        QCoreApplication.processEvents()

        service = AnthropicAPIService(api_key)
        valid, message = service.validate_key()

        if valid:
            save_api_key(api_key)
            self.status_label.setText(message)
            self.status_label.setStyleSheet("color: green;")
            self.login_success.emit(api_key)
        else:
            self.status_label.setText(message)
            self.status_label.setStyleSheet("color: red;")
            self.login_btn.setEnabled(True)


class UsageBar(QFrame):
    """A labeled progress bar for usage display."""

    def __init__(self, label: str, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 5, 0, 5)
        layout.setSpacing(3)

        # Header row
        header = QHBoxLayout()
        self.label = QLabel(label)
        self.label.setFont(QFont("Segoe UI", 11))
        self.value_label = QLabel("0 / 0")
        self.value_label.setFont(QFont("Segoe UI", 11))
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        header.addWidget(self.label)
        header.addWidget(self.value_label)
        layout.addLayout(header)

        # Progress bar
        self.progress = QProgressBar()
        self.progress.setMinimum(0)
        self.progress.setMaximum(100)
        self.progress.setTextVisible(False)
        self.progress.setMinimumHeight(12)
        self.progress.setStyleSheet(
            "QProgressBar { border: none; border-radius: 6px; background-color: #E5E7EB; } "
            "QProgressBar::chunk { border-radius: 6px; background-color: #D97706; }"
        )
        layout.addWidget(self.progress)

    def update_values(self, used: int, limit: int):
        self.value_label.setText(f"{used:,} / {limit:,}")
        percent = int((used / limit) * 100) if limit > 0 else 0
        self.progress.setValue(percent)
        # Color changes based on usage
        if percent >= 90:
            color = "#EF4444"  # red
        elif percent >= 70:
            color = "#F59E0B"  # amber
        else:
            color = "#D97706"  # orange (default)
        self.progress.setStyleSheet(
            f"QProgressBar {{ border: none; border-radius: 6px; background-color: #E5E7EB; }} "
            f"QProgressBar::chunk {{ border-radius: 6px; background-color: {color}; }}"
        )


class DashboardWidget(QWidget):
    """Main dashboard showing usage information."""

    logout_requested = pyqtSignal()

    def __init__(self, api_key: str, parent=None):
        super().__init__(parent)
        self.api_key = api_key
        self.api_service = AnthropicAPIService(api_key)
        self.usage_info: RateLimitInfo | None = None
        self._setup_ui()
        self._setup_timer()
        self._refresh_usage()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        # Header
        header = QHBoxLayout()
        title = QLabel("Claude API 사용량")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        header.addWidget(title)
        header.addStretch()

        self.refresh_btn = QPushButton("새로고침")
        self.refresh_btn.setStyleSheet(
            "QPushButton { border: 1px solid #D97706; color: #D97706; "
            "border-radius: 4px; padding: 5px 12px; font-size: 12px; } "
            "QPushButton:hover { background-color: #FFF7ED; }"
        )
        self.refresh_btn.clicked.connect(self._refresh_usage)
        header.addWidget(self.refresh_btn)
        layout.addLayout(header)

        # Connection status
        self.status_label = QLabel("연결됨")
        self.status_label.setStyleSheet("color: green; font-size: 12px;")
        layout.addWidget(self.status_label)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #E5E7EB;")
        layout.addWidget(sep)

        # Reset time
        reset_frame = QFrame()
        reset_frame.setStyleSheet(
            "QFrame { background-color: #FFF7ED; border-radius: 8px; padding: 10px; }"
        )
        reset_layout = QHBoxLayout(reset_frame)
        reset_icon = QLabel("⏱")
        reset_icon.setFont(QFont("Segoe UI", 18))
        reset_layout.addWidget(reset_icon)
        reset_text_layout = QVBoxLayout()
        reset_title = QLabel("재설정까지")
        reset_title.setFont(QFont("Segoe UI", 11))
        reset_title.setStyleSheet("color: #92400E;")
        self.reset_value = QLabel("조회 중...")
        self.reset_value.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        self.reset_value.setStyleSheet("color: #D97706;")
        reset_text_layout.addWidget(reset_title)
        reset_text_layout.addWidget(self.reset_value)
        reset_layout.addLayout(reset_text_layout)
        reset_layout.addStretch()
        layout.addWidget(reset_frame)

        # Usage bars
        self.total_bar = UsageBar("전체 토큰")
        layout.addWidget(self.total_bar)

        self.input_bar = UsageBar("입력 토큰")
        layout.addWidget(self.input_bar)

        self.output_bar = UsageBar("출력 토큰")
        layout.addWidget(self.output_bar)

        self.requests_bar = UsageBar("요청 수")
        layout.addWidget(self.requests_bar)

        # Separator
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.HLine)
        sep2.setStyleSheet("color: #E5E7EB;")
        layout.addWidget(sep2)

        # API Key info + Logout
        bottom = QHBoxLayout()
        key_display = self.api_key[:10] + "•" * 20
        self.key_label = QLabel(f"API 키: {key_display}")
        self.key_label.setStyleSheet("color: #888; font-size: 11px;")
        bottom.addWidget(self.key_label)
        bottom.addStretch()

        logout_btn = QPushButton("로그아웃")
        logout_btn.setStyleSheet(
            "QPushButton { border: 1px solid #EF4444; color: #EF4444; "
            "border-radius: 4px; padding: 4px 10px; font-size: 11px; } "
            "QPushButton:hover { background-color: #FEF2F2; }"
        )
        logout_btn.clicked.connect(self._on_logout)
        bottom.addWidget(logout_btn)
        layout.addLayout(bottom)

        # Last updated
        self.updated_label = QLabel("")
        self.updated_label.setStyleSheet("color: #aaa; font-size: 10px;")
        self.updated_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(self.updated_label)

        layout.addStretch()

    def _setup_timer(self):
        self.poll_timer = QTimer(self)
        self.poll_timer.timeout.connect(self._refresh_usage)
        self.poll_timer.start(POLL_INTERVAL_MS)

        # Reset countdown timer (updates every second)
        self.countdown_timer = QTimer(self)
        self.countdown_timer.timeout.connect(self._update_countdown)
        self.countdown_timer.start(1000)

    def _refresh_usage(self):
        self.refresh_btn.setEnabled(False)
        self.status_label.setText("조회 중...")
        self.status_label.setStyleSheet("color: #666; font-size: 12px;")

        from PyQt6.QtCore import QCoreApplication

        QCoreApplication.processEvents()

        info = self.api_service.fetch_usage()
        if info:
            self.usage_info = info
            self._update_display(info)
            self.status_label.setText("연결됨")
            self.status_label.setStyleSheet("color: green; font-size: 12px;")
        else:
            self.status_label.setText("조회 실패")
            self.status_label.setStyleSheet("color: red; font-size: 12px;")

        self.refresh_btn.setEnabled(True)

    def _update_display(self, info: RateLimitInfo):
        self.reset_value.setText(info.reset_time_remaining())
        self.total_bar.update_values(info.tokens_used, info.tokens_limit)
        self.input_bar.update_values(info.input_tokens_used, info.input_tokens_limit)
        self.output_bar.update_values(info.output_tokens_used, info.output_tokens_limit)
        self.requests_bar.update_values(info.requests_used, info.requests_limit)
        self.updated_label.setText(
            f"마지막 업데이트: {info.fetched_at.strftime('%H:%M:%S')}"
        )
        # Update window title
        window = self.window()
        if window:
            window.setWindowTitle(f"{APP_NAME} - [{info.taskbar_summary()}]")

    def _update_countdown(self):
        if self.usage_info:
            self.reset_value.setText(self.usage_info.reset_time_remaining())

    def _on_logout(self):
        reply = QMessageBox.question(
            self,
            "로그아웃",
            "로그아웃하시겠습니까?\nAPI 키가 삭제됩니다.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            delete_api_key()
            self.poll_timer.stop()
            self.countdown_timer.stop()
            self.logout_requested.emit()


class MainWindow(QMainWindow):
    """Main application window."""

    usage_updated = pyqtSignal(object)  # emits RateLimitInfo or None

    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(420, 520)
        self.resize(420, 560)
        self._center_window()
        self._apply_style()

        # Try auto-login with saved key
        saved_key = load_api_key()
        if saved_key:
            self._show_dashboard(saved_key)
        else:
            self._show_login()

    def _center_window(self):
        from PyQt6.QtGui import QGuiApplication

        screen = QGuiApplication.primaryScreen()
        if screen:
            geo = screen.availableGeometry()
            x = (geo.width() - self.width()) // 2
            y = (geo.height() - self.height()) // 2
            self.move(x, y)

    def _apply_style(self):
        self.setStyleSheet(
            "QMainWindow { background-color: #FFFFFF; } "
            "QWidget { font-family: 'Segoe UI', 'Malgun Gothic', sans-serif; }"
        )

    def _show_login(self):
        self.setWindowTitle(APP_NAME)
        login = LoginWidget()
        login.login_success.connect(self._show_dashboard)
        self.setCentralWidget(login)

    def _show_dashboard(self, api_key: str):
        dashboard = DashboardWidget(api_key)
        dashboard.logout_requested.connect(self._show_login)
        self.setCentralWidget(dashboard)

    def closeEvent(self, event):
        """Minimize to tray instead of closing."""
        if hasattr(self, "tray_icon") and self.tray_icon is not None:
            self.hide()
            event.ignore()
        else:
            event.accept()
