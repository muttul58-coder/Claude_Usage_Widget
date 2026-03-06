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

from .api_service import LocalLogService, RateLimitInfo
from .constants import APP_NAME, POLL_INTERVAL_MS
from .key_manager import delete_api_key, load_api_key, save_api_key
from pathlib import Path
from PyQt6.QtWidgets import QFileDialog, QSpinBox


class LogFileWidget(QWidget):
    """Widget for selecting local log file."""

    file_selected = pyqtSignal(str)  # emits log file path on success

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(15)

        # Title
        title = QLabel("로컬 로그 파일 선택")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Description
        desc = QLabel("Claude API 사용량을 기록한 JSON 파일을 선택하세요.\n파일이 없으면 새로 생성됩니다.")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setStyleSheet("color: #666;")
        layout.addWidget(desc)

        layout.addSpacing(10)

        # File path display
        path_layout = QHBoxLayout()
        self.file_path_label = QLabel("파일을 선택하세요")
        self.file_path_label.setStyleSheet("color: #888; padding: 8px; border: 1px solid #ddd; border-radius: 4px;")
        path_layout.addWidget(self.file_path_label)
        layout.addLayout(path_layout)

        # Browse button
        self.browse_btn = QPushButton("파일 선택")
        self.browse_btn.setMinimumHeight(40)
        self.browse_btn.setStyleSheet(
            "QPushButton { background-color: #D97706; color: white; border: none; "
            "border-radius: 6px; font-size: 14px; font-weight: bold; } "
            "QPushButton:hover { background-color: #B45309; } "
            "QPushButton:pressed { background-color: #92400E; }"
        )
        self.browse_btn.clicked.connect(self._on_browse)
        layout.addWidget(self.browse_btn)

        # Or create new
        or_label = QLabel("또는")
        or_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        or_label.setStyleSheet("color: #999;")
        layout.addWidget(or_label)

        # New file creation
        create_layout = QHBoxLayout()
        self.file_name_input = QLineEdit()
        self.file_name_input.setPlaceholderText("파일명 (예: claude_usage.json)")
        self.file_name_input.setMinimumHeight(35)
        self.file_name_input.setStyleSheet(
            "QLineEdit { padding: 8px; border: 1px solid #ddd; border-radius: 4px; "
            "font-size: 12px; }"
        )
        create_layout.addWidget(self.file_name_input)
        layout.addLayout(create_layout)

        # Create button
        self.create_btn = QPushButton("새 파일 생성")
        self.create_btn.setMinimumHeight(40)
        self.create_btn.setStyleSheet(
            "QPushButton { background-color: #10B981; color: white; border: none; "
            "border-radius: 6px; font-size: 14px; font-weight: bold; } "
            "QPushButton:hover { background-color: #059669; } "
            "QPushButton:pressed { background-color: #047857; }"
        )
        self.create_btn.clicked.connect(self._on_create)
        layout.addWidget(self.create_btn)

        # Status label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)

        layout.addStretch()

    def _on_browse(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "로그 파일 선택",
            str(Path.home()),
            "JSON Files (*.json);;All Files (*)"
        )
        if file_path:
            self.file_path_label.setText(file_path)
            self.file_path_label.setStyleSheet("color: #333; padding: 8px; border: 1px solid #ddd; border-radius: 4px;")
            self.status_label.setText("")
            self.selected_path = file_path

    def _on_create(self):
        file_name = self.file_name_input.text().strip()
        if not file_name:
            self.status_label.setText("파일명을 입력하세요")
            self.status_label.setStyleSheet("color: red;")
            return

        if not file_name.endswith('.json'):
            file_name += '.json'

        file_path = str(Path.home() / file_name)
        self.file_path_label.setText(file_path)
        self.file_path_label.setStyleSheet("color: #333; padding: 8px; border: 1px solid #ddd; border-radius: 4px;")
        self.status_label.setText("")
        self.selected_path = file_path

    def get_selected_path(self) -> Optional[str]:
        return getattr(self, 'selected_path', None)

    def on_confirm(self):
        if not self.get_selected_path():
            self.status_label.setText("파일을 선택하세요")
            self.status_label.setStyleSheet("color: red;")
            return False
        self.file_selected.emit(self.get_selected_path())
        return True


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

    def __init__(self, log_file: str, parent=None):
        super().__init__(parent)
        self.log_file = log_file
        self.log_service = LocalLogService(log_file)
        self.usage_info: RateLimitInfo | None = None
        self.poll_interval_minutes = 5  # default 5 minutes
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

        self.interval_btn = QPushButton("⏲ 5분")
        self.interval_btn.setStyleSheet(
            "QPushButton { border: 1px solid #666; color: #666; "
            "border-radius: 4px; padding: 5px 12px; font-size: 12px; } "
            "QPushButton:hover { background-color: #f0f0f0; }"
        )
        self.interval_btn.clicked.connect(self._on_interval_settings)
        header.addWidget(self.interval_btn)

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

        # Log file info + Change file
        bottom = QHBoxLayout()
        from pathlib import Path
        file_name = Path(self.log_file).name
        self.file_label = QLabel(f"파일: {file_name}")
        self.file_label.setStyleSheet("color: #888; font-size: 11px;")
        bottom.addWidget(self.file_label)
        bottom.addStretch()

        change_file_btn = QPushButton("파일 변경")
        change_file_btn.setStyleSheet(
            "QPushButton { border: 1px solid #EF4444; color: #EF4444; "
            "border-radius: 4px; padding: 4px 10px; font-size: 11px; } "
            "QPushButton:hover { background-color: #FEF2F2; }"
        )
        change_file_btn.clicked.connect(self._on_logout)
        bottom.addWidget(change_file_btn)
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
        self._update_poll_interval()

        # Reset countdown timer (updates every second)
        self.countdown_timer = QTimer(self)
        self.countdown_timer.timeout.connect(self._update_countdown)
        self.countdown_timer.start(1000)

    def _update_poll_interval(self):
        """Update poll timer with current interval."""
        interval_ms = self.poll_interval_minutes * 60 * 1000
        self.poll_timer.start(interval_ms)
        self.interval_btn.setText(f"⏲ {self.poll_interval_minutes}분")

    def _refresh_usage(self):
        self.refresh_btn.setEnabled(False)
        self.status_label.setText("조회 중...")
        self.status_label.setStyleSheet("color: #666; font-size: 12px;")

        from PyQt6.QtCore import QCoreApplication

        QCoreApplication.processEvents()

        info = self.log_service.fetch_usage()
        if info:
            self.usage_info = info
            self._update_display(info)
            self.status_label.setText("로컬 로그")
            self.status_label.setStyleSheet("color: green; font-size: 12px;")
        else:
            self.status_label.setText("로그 파일 오류")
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

    def _on_interval_settings(self):
        """Open dialog to set refresh interval."""
        dialog = QMessageBox(self)
        dialog.setWindowTitle("새로고침 설정")
        dialog.setText("자동 새로고침 간격을 설정하세요 (분)")
        dialog.setStandardButtons(QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel)

        # Create spinbox for interval input
        spin_box = QSpinBox()
        spin_box.setMinimum(1)
        spin_box.setMaximum(120)
        spin_box.setValue(self.poll_interval_minutes)
        spin_box.setStyleSheet("QSpinBox { padding: 5px; border: 1px solid #ddd; border-radius: 4px; }")

        dialog.layout().insertWidget(0, spin_box)
        dialog.resize(300, 150)

        if dialog.exec() == QMessageBox.StandardButton.Ok:
            self.poll_interval_minutes = spin_box.value()
            self._update_poll_interval()

    def _on_logout(self):
        reply = QMessageBox.question(
            self,
            "파일 변경",
            "다른 로그 파일을 선택하시겠습니까?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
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

        # Show log file selection
        self._show_file_selection()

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

    def _show_file_selection(self):
        self.setWindowTitle(APP_NAME)
        log_file_widget = LogFileWidget()
        log_file_widget.file_selected.connect(self._show_dashboard)

        # Add confirm button functionality
        from PyQt6.QtWidgets import QVBoxLayout
        old_layout = log_file_widget.layout()

        # Override file_selected signal to check if path is set
        def on_file_selected_wrapper():
            if log_file_widget.on_confirm():
                pass

        log_file_widget.file_selected.connect(self._show_dashboard)
        self.setCentralWidget(log_file_widget)

        # Add confirm button
        confirm_btn = QPushButton("확인")
        confirm_btn.setMinimumHeight(45)
        confirm_btn.setStyleSheet(
            "QPushButton { background-color: #D97706; color: white; border: none; "
            "border-radius: 6px; font-size: 14px; font-weight: bold; } "
            "QPushButton:hover { background-color: #B45309; } "
            "QPushButton:pressed { background-color: #92400E; }"
        )

        def on_confirm_clicked():
            if log_file_widget.on_confirm():
                pass

        confirm_btn.clicked.connect(on_confirm_clicked)
        old_layout.insertWidget(old_layout.count() - 1, confirm_btn)

    def _show_dashboard(self, log_file: str):
        dashboard = DashboardWidget(log_file)
        dashboard.logout_requested.connect(self._show_file_selection)
        self.setCentralWidget(dashboard)

    def closeEvent(self, event):
        """Minimize to tray instead of closing."""
        if hasattr(self, "tray_icon") and self.tray_icon is not None:
            self.hide()
            event.ignore()
        else:
            event.accept()
