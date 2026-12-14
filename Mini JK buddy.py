import os
import sys
import math
import random
from PyQt6.QtWidgets import QApplication, QWidget
from PyQt6.QtGui import QPixmap, QPainter, QTransform
from PyQt6.QtCore import Qt, QTimer, QPoint

class MiniJKBuddy(QWidget):
    def __init__(self):
        super().__init__()

        # Frameless, transparent, always-on-top desktop pet window
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Automatically finds assets/character-no-bg.png relative to this script
        base_dir = os.path.dirname(os.path.abspath(__file__))
        image_path = os.path.join(base_dir, "assets", "character-no-bg.png")
        
        self.original_pixmap = QPixmap(image_path)
        if self.original_pixmap.isNull():
            print(f"Error: Could not find image at {image_path}")
            sys.exit(1)

        # Scale MiniJK to a cute size above the taskbar (change 125 if you want bigger/smaller)
        self.pet_size = 125
        self.pixmap = self.original_pixmap.scaled(
            self.pet_size, self.pet_size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        # Extra canvas padding so his jumping and tilting never get cut off
        self.canvas_w = self.pet_size + 40
        self.canvas_h = self.pet_size + 40
        self.resize(self.canvas_w, self.canvas_h)

        # Place him directly on top of the Windows taskbar
        screen = QApplication.primaryScreen().availableGeometry()
        self.screen_width = screen.width()
        self.ground_y = screen.height() - self.canvas_h + 15

        self.x_pos = self.screen_width // 2
        self.move(self.x_pos, self.ground_y)
        self.direction = 1  # 1 = walking right, -1 = walking left
        self.speed = 2

        # Cute behavior states: "walk" or "laugh"
        self.state = "walk"
        self.tick = 0
        self.state_timer = 0
        self.next_state_change = random.randint(90, 220)

        # Mouse drag support
        self.dragging = False
        self.drag_offset = QPoint()

        # Smooth 30 FPS animation timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_animation)
        self.timer.start(33)

    def update_animation(self):
        if self.dragging:
            return

        self.tick += 1
        self.state_timer += 1

        # Randomly switch between walking and stopping to laugh/be cute
        if self.state_timer >= self.next_state_change:
            self.state_timer = 0
            if self.state == "walk":
                self.state = "laugh"
                self.next_state_change = random.randint(45, 90)   # Laugh/hop for 1.5 - 3 secs
            else:
                self.state = "walk"
                self.next_state_change = random.randint(120, 280) # Walk for 4 - 9 secs
                if random.random() < 0.4:  # Occasionally turn around
                    self.direction *= -1

        if self.state == "walk":
            self.x_pos += self.speed * self.direction

            # Turn around when reaching the left or right edge of your screen
            if self.x_pos <= 0:
                self.x_pos = 0
                self.direction = 1
            elif self.x_pos >= self.screen_width - self.canvas_w:
                self.x_pos = self.screen_width - self.canvas_w
                self.direction = -1

            self.move(int(self.x_pos), int(self.ground_y))

        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        # Flip image depending on which way he is walking
        # (If he walks backwards, change self.direction == -1 to self.direction == 1)
        current_pix = self.pixmap
        if self.direction == -1:
            current_pix = current_pix.transformed(QTransform().scale(-1, 1))

        offset_y = 0
        angle = 0
        scale_x = 1.0
        scale_y = 1.0

        if self.state == "walk":
            # Cute side-to-side waddle and tiny footsteps
            angle = math.sin(self.tick * 0.35) * 6
            offset_y = -abs(math.sin(self.tick * 0.35)) * 6
        elif self.state == "laugh":
            # Happy laughing bounce with cute squash-and-stretch
            bounce = abs(math.sin(self.tick * 0.7))
            offset_y = -bounce * 15
            scale_x = 1.0 + (1.0 - bounce) * 0.08
            scale_y = 1.0 - (1.0 - bounce) * 0.08
            angle = math.sin(self.tick * 0.7) * 5

        # Anchor transformations at his feet so he stays planted on the taskbar
        painter.translate(self.canvas_w / 2, self.canvas_h - 15 + offset_y)
        painter.rotate(angle)
        painter.scale(scale_x, scale_y)

        draw_x = -current_pix.width() / 2
        draw_y = -current_pix.height()
        painter.drawPixmap(int(draw_x), int(draw_y), current_pix)

    # Interactive mouse controls
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = True
            self.drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if self.dragging:
            new_pos = event.globalPosition().toPoint() - self.drag_offset
            self.x_pos = new_pos.x()
            self.move(new_pos)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = False
            self.move(int(self.x_pos), int(self.ground_y))

    def mouseDoubleClickEvent(self, event):
        # Double-click him anytime to make him jump and laugh!
        self.state = "laugh"
        self.state_timer = 0
        self.next_state_change = 60

if __name__ == "__main__":
    app = QApplication(sys.argv)
    buddy = MiniJKBuddy()
    buddy.show()
    sys.exit(app.exec())