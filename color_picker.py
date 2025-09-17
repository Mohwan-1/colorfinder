import sys
import os
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                               QHBoxLayout, QLabel, QPushButton, QFrame, QGraphicsDropShadowEffect,
                               QMessageBox)
from PySide6.QtCore import Qt, QTimer, Signal, QPoint, QPropertyAnimation, QEasingCurve, QRect
from PySide6.QtGui import (QPixmap, QScreen, QColor, QFont, QIcon, QPalette,
                          QCursor, QClipboard, QLinearGradient, QPainter, QPen)
from PIL import Image
import numpy as np


class ColorDisplay(QFrame):
    def __init__(self):
        super().__init__()
        self.setFixedSize(100, 100)
        self.setStyleSheet("""
            QFrame {
                border: 3px solid #333;
                border-radius: 10px;
                background-color: #ffffff;
            }
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 100))
        shadow.setOffset(0, 5)
        self.setGraphicsEffect(shadow)

    def set_color(self, color):
        self.setStyleSheet(f"""
            QFrame {{
                border: 3px solid #333;
                border-radius: 10px;
                background-color: {color};
            }}
        """)


class ColorPicker(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Color Picker")
        self.setFixedSize(700, 780)
        self.setWindowFlags(Qt.WindowStaysOnTopHint)

        self.current_color = "#ffffff"
        self.picking_mode = False

        self.setup_ui()
        self.setup_timer()

    def setup_ui(self):
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #667eea, stop:1 #764ba2);
            }
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(35, 35, 35, 35)

        # Title
        title = QLabel("색깔 추출기")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("맑은 고딕", 20, QFont.Bold))
        title.setStyleSheet("""
            QLabel {
                color: white;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
                margin-bottom: 10px;
            }
        """)
        main_layout.addWidget(title)

        # Color display and info container
        color_container = QFrame()
        color_container.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 0.95);
                border-radius: 20px;
                padding: 25px;
                border: 2px solid rgba(255, 255, 255, 0.3);
            }
        """)
        color_layout = QVBoxLayout(color_container)

        # Color display
        display_layout = QHBoxLayout()
        display_layout.addStretch()

        self.color_display = ColorDisplay()
        display_layout.addWidget(self.color_display)
        display_layout.addStretch()

        color_layout.addLayout(display_layout)

        # Color codes
        codes_layout = QVBoxLayout()
        codes_layout.setSpacing(15)

        self.hex_label = QLabel("HEX: #ffffff")
        self.rgb_label = QLabel("RGB: (255, 255, 255)")

        for label in [self.hex_label, self.rgb_label]:
            label.setAlignment(Qt.AlignCenter)
            label.setFont(QFont("Arial", 20, QFont.Bold))
            label.setFixedHeight(70)
            label.setFixedWidth(600)
            label.setStyleSheet("""
                QLabel {
                    color: #000000;
                    background-color: transparent;
                    padding: 15px;
                    font-weight: bold;
                    font-family: Arial;
                    font-size: 20px;
                }
            """)
            codes_layout.addWidget(label)

        color_layout.addLayout(codes_layout)
        main_layout.addWidget(color_container)

        # Success message label (initially hidden)
        self.success_label = QLabel("✅ 색상이 성공적으로 추출되어 복사되었습니다!")
        self.success_label.setAlignment(Qt.AlignCenter)
        self.success_label.setFont(QFont("맑은 고딕", 12, QFont.Bold))
        self.success_label.setStyleSheet("""
            QLabel {
                color: white;
                background-color: rgba(76, 175, 80, 0.9);
                padding: 10px;
                border-radius: 10px;
                border: 2px solid #4CAF50;
                margin: 5px;
            }
        """)
        self.success_label.hide()
        main_layout.addWidget(self.success_label)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)

        self.pick_button = QPushButton("🎯 색상 선택")
        self.copy_hex_button = QPushButton("📋 HEX 복사")
        self.copy_rgb_button = QPushButton("📋 RGB 복사")

        buttons = [self.pick_button, self.copy_hex_button, self.copy_rgb_button]

        for button in buttons:
            button.setFont(QFont("맑은 고딕", 12, QFont.Bold))
            button.setFixedHeight(50)
            button.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #4facfe, stop:1 #00f2fe);
                    color: white;
                    border: none;
                    border-radius: 12px;
                    padding: 10px 20px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #43a3f5, stop:1 #00e9fe);
                    transform: translateY(-2px);
                }
                QPushButton:pressed {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #3a9ae5, stop:1 #00d9ee);
                }
            """)

            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(10)
            shadow.setColor(QColor(0, 0, 0, 80))
            shadow.setOffset(0, 3)
            button.setGraphicsEffect(shadow)

            button_layout.addWidget(button)

        main_layout.addLayout(button_layout)

        # 단축키 설명칸
        shortcut_container = QFrame()
        shortcut_container.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 0.95);
                border-radius: 10px;
                padding: 15px;
                margin-top: 40px;
                border: 2px solid rgba(255, 255, 255, 0.3);
            }
        """)
        shortcut_layout = QVBoxLayout(shortcut_container)

        shortcut_text = QLabel()
        shortcut_text.setText("1. 스페이스바 : 색상선택\n2. Ctrl + C : HEX값 복사\n3. Ctrl + Shift + C : RGB값 복사")
        shortcut_text.setFont(QFont("Arial", 16, QFont.Bold))
        shortcut_text.setAlignment(Qt.AlignCenter)
        shortcut_text.setFixedHeight(180)
        shortcut_text.setFixedWidth(600)
        shortcut_text.setWordWrap(True)
        shortcut_text.setStyleSheet("""
            QLabel {
                color: #000000;
                padding: 30px 40px;
                background-color: #ffffff;
                border-radius: 12px;
                border: 3px solid #333333;
                line-height: 40px;
                font-family: Arial;
                font-size: 16px;
            }
        """)
        # 중앙 정렬을 위한 레이아웃
        shortcut_center_layout = QHBoxLayout()
        shortcut_center_layout.addStretch()
        shortcut_center_layout.addWidget(shortcut_text)
        shortcut_center_layout.addStretch()

        shortcut_layout.addLayout(shortcut_center_layout)

        main_layout.addWidget(shortcut_container)

        # Connect signals
        self.pick_button.clicked.connect(self.start_picking)
        self.copy_hex_button.clicked.connect(self.copy_hex)
        self.copy_rgb_button.clicked.connect(self.copy_rgb)

    def setup_timer(self):
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_color_under_cursor)

    def start_picking(self):
        if not self.picking_mode:
            self.picking_mode = True
            self.pick_button.setText("🔍 선택 중...")
            self.pick_button.setStyleSheet("""
                QPushButton {
                    background-color: #ff0000;
                    color: white;
                    border: none;
                    border-radius: 12px;
                    padding: 10px 20px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #dd0000;
                }
            """)
            self.timer.start(50)
            QApplication.setOverrideCursor(Qt.CrossCursor)
        else:
            self.stop_picking()

    def stop_picking(self):
        self.picking_mode = False
        self.pick_button.setText("🎯 색상 선택")
        self.pick_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #4facfe, stop:1 #00f2fe);
                color: white;
                border: none;
                border-radius: 12px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #43a3f5, stop:1 #00e9fe);
            }
        """)
        self.timer.stop()
        QApplication.restoreOverrideCursor()

    def update_color_under_cursor(self):
        cursor_pos = QCursor.pos()
        # 모든 화면에서 커서 위치의 화면을 찾기
        screen = QApplication.screenAt(cursor_pos)
        if screen is None:
            screen = QApplication.primaryScreen()

        # 화면의 기하학적 정보 가져오기
        screen_geometry = screen.geometry()
        # 상대적 좌표 계산
        relative_x = cursor_pos.x() - screen_geometry.x()
        relative_y = cursor_pos.y() - screen_geometry.y()

        pixmap = screen.grabWindow(0, relative_x, relative_y, 1, 1)

        if not pixmap.isNull():
            image = pixmap.toImage()
            color = QColor(image.pixel(0, 0))
            self.update_color_display(color)

    def update_color_display(self, color):
        hex_color = color.name()
        rgb_color = f"({color.red()}, {color.green()}, {color.blue()})"

        self.current_color = hex_color
        self.color_display.set_color(hex_color)
        self.hex_label.setText(f"HEX: {hex_color}")
        self.rgb_label.setText(f"RGB: {rgb_color}")

    def copy_hex(self):
        clipboard = QApplication.clipboard()
        clipboard.setText(self.current_color)
        self.show_notification("HEX 색상 코드가 복사되었습니다!")

    def copy_rgb(self):
        color = QColor(self.current_color)
        rgb_text = f"({color.red()}, {color.green()}, {color.blue()})"
        clipboard = QApplication.clipboard()
        clipboard.setText(rgb_text)
        self.show_notification("RGB 색상 코드가 복사되었습니다!")

    def show_notification(self, message):
        original_title = self.windowTitle()
        self.setWindowTitle(f"✅ {message}")
        QTimer.singleShot(2000, lambda: self.setWindowTitle(original_title))

    def show_success_message(self):
        self.success_label.show()

        # Create fade in animation
        self.fade_animation = QPropertyAnimation(self.success_label, b"windowOpacity")
        self.fade_animation.setDuration(300)
        self.fade_animation.setStartValue(0.0)
        self.fade_animation.setEndValue(1.0)
        self.fade_animation.setEasingCurve(QEasingCurve.InOutQuad)
        self.fade_animation.start()

        # Hide after 3 seconds with fade out
        QTimer.singleShot(3000, self.hide_success_message)

    def hide_success_message(self):
        self.fade_out_animation = QPropertyAnimation(self.success_label, b"windowOpacity")
        self.fade_out_animation.setDuration(300)
        self.fade_out_animation.setStartValue(1.0)
        self.fade_out_animation.setEndValue(0.0)
        self.fade_out_animation.setEasingCurve(QEasingCurve.InOutQuad)
        self.fade_out_animation.finished.connect(self.success_label.hide)
        self.fade_out_animation.start()

    def mousePressEvent(self, event):
        if self.picking_mode and event.button() == Qt.LeftButton:
            cursor_pos = QCursor.pos()
            # 모든 화면에서 커서 위치의 화면을 찾기
            screen = QApplication.screenAt(cursor_pos)
            if screen is None:
                screen = QApplication.primaryScreen()

            # 화면의 기하학적 정보 가져오기
            screen_geometry = screen.geometry()
            # 상대적 좌표 계산
            relative_x = cursor_pos.x() - screen_geometry.x()
            relative_y = cursor_pos.y() - screen_geometry.y()

            pixmap = screen.grabWindow(0, relative_x, relative_y, 1, 1)

            if not pixmap.isNull():
                image = pixmap.toImage()
                color = QColor(image.pixel(0, 0))
                self.update_color_display(color)
                self.show_notification("색상이 선택되었습니다!")
                self.stop_picking()

        super().mousePressEvent(event)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape and self.picking_mode:
            self.stop_picking()
        elif event.key() == Qt.Key_Space and self.picking_mode:
            # 스페이스바를 누르면 현재 색상을 복사
            self.copy_current_color()
        elif event.key() == Qt.Key_C and event.modifiers() == Qt.ControlModifier:
            # Ctrl+C: HEX 복사
            self.copy_hex()
        elif event.key() == Qt.Key_C and event.modifiers() == (Qt.ControlModifier | Qt.ShiftModifier):
            # Ctrl+Shift+C: RGB 복사
            self.copy_rgb()
        super().keyPressEvent(event)

    def copy_current_color(self):
        # 현재 마우스 위치의 색상을 즉시 가져와서 복사
        cursor_pos = QCursor.pos()
        # 모든 화면에서 커서 위치의 화면을 찾기
        screen = QApplication.screenAt(cursor_pos)
        if screen is None:
            screen = QApplication.primaryScreen()

        # 화면의 기하학적 정보 가져오기
        screen_geometry = screen.geometry()
        # 상대적 좌표 계산
        relative_x = cursor_pos.x() - screen_geometry.x()
        relative_y = cursor_pos.y() - screen_geometry.y()

        pixmap = screen.grabWindow(0, relative_x, relative_y, 1, 1)

        if not pixmap.isNull():
            image = pixmap.toImage()
            color = QColor(image.pixel(0, 0))
            hex_color = color.name()

            # HEX 값 복사
            clipboard = QApplication.clipboard()
            clipboard.setText(hex_color)

            # 알림 표시
            self.show_notification(f"HEX 값이 복사되었습니다: {hex_color}")

            # 화면에 표시된 값도 업데이트
            self.update_color_display(color)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Color Picker")

    window = ColorPicker()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())