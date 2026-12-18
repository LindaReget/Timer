import sys, ctypes, json, os
from PyQt6.QtWidgets import QApplication,QWidget,QVBoxLayout,QLineEdit,QPushButton,QSystemTrayIcon,QMenu,QWidgetAction,QHBoxLayout,QLabel, QCheckBox, QFileDialog, QToolButton
from PyQt6.QtCore import QTimer, Qt, QElapsedTimer, QRegularExpression, QObject, QPoint, QRect, QPropertyAnimation, QEasingCurve, QRectF, pyqtProperty, QUrl, QStandardPaths
from PyQt6.QtGui import QIcon, QPixmap, QRegularExpressionValidator, QPainter, QColor, QFont, QPolygon, QFontDatabase, QPainterPath, QPen,QGuiApplication, QFontMetrics
from PyQt6.QtMultimedia import QSoundEffect

def MKsettings():
    if sys.platform == "win32":
        base_dir = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~\\AppData\\Roaming")), "Timer")
    elif sys.platform == "darwin":
        base_dir = os.path.join(os.path.expanduser("~/Library/Application Support"), "Timer")
    else:
        base_dir = os.path.join(os.path.expanduser("~/.config"), "Timer")
    os.makedirs(base_dir, exist_ok=True)
    settings_path = os.path.join(base_dir, "settings.json")
    default_settings = {
        "time": "00.20.00",
        "theme": False,
        "repeat": True,
        "font": 0,
        "ori": "tr",
        "sound": None,
        "volume": True,
        "color": None,
        "tcolor": None,
        "cistemp": True,
        "init": None,
        "duration": 10,
        "string": "Time's Up"
    }
    if not os.path.exists(settings_path):
        with open(settings_path, "w", encoding="utf-8") as f:
            json.dump(default_settings, f, indent=4)
            f.flush()
            os.fsync(f.fileno())
    try:
        with open(settings_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        with open(settings_path, "w", encoding="utf-8") as f:
            json.dump(default_settings, f, indent=4)
            f.flush()
            os.fsync(f.fileno())
        return default_settings

def path(relative_path):
    if hasattr(sys, "_MEIPASS"):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class Resize():
    NONE = 0
    LEFT = 1
    RIGHT = 2
    TOP = 3
    BOTTOM = 4
    TOPLEFT = 5
    TOPRIGHT = 6
    BOTTOMLEFT = 7
    BOTTOMRIGHT = 8
    CENTER = 9

class ResizeFilter(QObject):
    def __init__(self, win):
        super().__init__(win)
        self.win = win
    def eventFilter(self, obj, e):
        if e.type() == e.Type.MouseButtonPress:
            if obj is not self.win:
                self.win.mousePressEvent(e)
        elif e.type() == e.Type.MouseMove:
            if self.win.drag != Resize.NONE:
                self.win.mouseMoveEvent(e)
        elif e.type() == e.Type.MouseButtonRelease:
            if self.win.drag != Resize.NONE:
                self.win.mouseReleaseEvent(e)
                return True
        return False
    
class Toggle(QCheckBox):
    def __init__(self,parnet,color):
        super().__init__(parnet)
        self.parnet = parnet
        self.color = color
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setChecked(self.parnet.parnet.repeat if color else self.parnet.parnet.theme)
        self.stateChanged.connect(self.set)
        self.stateChanged.connect(self.repeat if color else self.theme)
        self.set()
    def set(self):
        c = self.isChecked()
        self.setFixedSize(14,14)
        if self.color == False:
            self.setStyleSheet(f"""
                QCheckBox {{
                    spacing: 6px;
                }}
                QCheckBox::indicator {{
                    width: 12px;
                    height: 12px;
                    border-radius: 2px;
                    background: {"#ffffff" if c else "#303030"};
                }}
                QCheckBox::indicator:hover {{
                    background: {"#939393" if c else "#232323"};
                }}
                """)
        else:
            self.setStyleSheet(f"""
                QCheckBox {{
                    spacing: 6px;
                }}
                QCheckBox::indicator {{
                    width: 12px;
                    height: 12px;
                    border-radius: 2px;
                    background: {"#56804d" if c else ("#ffffff" if self.parnet.parnet.theme else "#303030")};
                }}
                QCheckBox::indicator:hover {{
                    background: {"#344d2e" if c else ("#939393" if self.parnet.parnet.theme else "#232323")};
                }}
                """)
    def theme(self):
        self.parnet.parnet.theme = self.isChecked()
        self.parnet.parnet.button.set()
        self.parnet.parnet.line.set()
        self.parnet.parnet.update()
        self.parnet.parnet.color = None
        self.parnet.parnet.tcolor = None
        self.parnet.parnet.cistemp = True
        self.parnet.parnet.refreshMenu()
    def repeat(self):
        self.parnet.parnet.repeat = self.isChecked()

class Toggle2(QCheckBox):
    def __init__(self,parnet):
        super().__init__(parnet)
        self.parnet = parnet
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.stateChanged.connect(self.set)
        self.stateChanged.connect(self.vol)
        self.setChecked(self.parnet.parnet.volume)
        self.set()
    def set(self):
        self.setFixedSize(14,14)
        c = self.isChecked()
        self.setStyleSheet(f"""
            QCheckBox {{
                spacing: 6px;
            }}
            QCheckBox::indicator {{
                width: 12px;
                height: 12px;
                border-radius: 2px;
                background: {"#56804d" if c else ("#ffffff" if self.parnet.parnet.theme else "#303030")};
            }}
            QCheckBox::indicator:hover {{
            background: {"#344d2e" if c else ("#939393" if self.parnet.parnet.theme else "#232323")};
            }}
            """)
    def vol(self):
        self.parnet.parnet.vol = self.isChecked()
        self.parnet.parnet.note.setVolume(self.isChecked())

class Button(QPushButton):
    def __init__(self,parnet):
        super().__init__(parnet)
        self.parnet = parnet
        self.hovered = False
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground,True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.set()
    def set(self):
        self.setStyleSheet("""
            height: 14px;
            width: 14px;
            border: none;
            background: transparent;
            """)
        self.update()
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        painter.setBrush((QColor(200,200,200) if self.hovered else QColor(240,240,240)) if self.parnet.parnet.theme else (QColor(70,70,70) if self.hovered else QColor(100,100,100)))
        painter.setPen(Qt.PenStyle.NoPen)

        w = self.width()
        h = self.height()
        triangle = QPolygon([
            QPoint(int(w/4), int(2)),
            QPoint(int(w/4), int(h - 2)),
            QPoint(int(w/1.5),   int(h/2)),
        ])

        painter.drawPolygon(triangle)
    def enterEvent(self, event):
        self.hovered = True
        self.update()
    def leaveEvent(self, a0):
        self.hovered = False
        self.update()

class Color(QPushButton):
    def __init__(self,parnet,subtype):
        super().__init__(parnet)
        self.parnet = parnet
        self.subtype = subtype
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground,True)
        self.set()
    def set(self):
        self.setStyleSheet("""
            height: 14px;
            width: 14px;
            border: none;
            background: transparent;
            """)
        self.update()
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QColor(self.parnet.parnet.color if not self.parnet.parnet.color == None else("#434343" if self.parnet.parnet.theme else "#121212"))) if self.subtype else painter.setBrush(QColor(self.parnet.parnet.tcolor if not self.parnet.parnet.tcolor == None else("#434343" if self.parnet.parnet.theme else "#121212"))) # Set the else to secondary color
        r, g, b, a = QColor(self.parnet.parnet.color if not self.parnet.parnet.color == None else "#ffffff").getRgbF() if self.subtype else QColor(self.parnet.parnet.tcolor if not self.parnet.parnet.tcolor == None else "#ffffff").getRgbF()
        lum =  0.2126 * r + 0.7152 * g + 0.0722 * b
        painter.setPen(QPen(QColor(100,100,100),1.25) if (not self.parnet.parnet.color == None) and lum < 0.1 else Qt.PenStyle.NoPen)

        painter.drawEllipse(QPoint(7,7),5,5)

class ColorIn(QLineEdit):
    def __init__(self,parnet,subtype):
        super().__init__(parnet)
        self.parnet = parnet
        self.subtype = subtype
        self.editingFinished.connect(self.finish)
        self.setValidator(QRegularExpressionValidator(QRegularExpression(r"^#?[0-9a-fA-F]{6}$")))
        self.set()
        self.hide()
    def set(self):
        self.setGeometry(55,self.parnet.height() // 2 - 8,55,16)
        self.setStyleSheet(f"""
            QLineEdit {{
                border: 1px solid #434343;
                background: {"#303030" if self.parnet.parnet.theme else "#121212"};
                border-radius: 3px;
                font-size: 8pt;
                color: #dcdcdc;
                selection-background-color: #4287f5;
                selection-color: "#ffffff";
            }}
            """)
    def showEvent(self, a0):
        super().showEvent(a0)
        self.set()
    def finish(self):
        text = self.text()
        self.clear()
        self.hide()

        if self.subtype:
            if QRegularExpression(r"^#[0-9a-fA-F]{6}$").match(text).hasMatch():
                self.parnet.parnet.color = text
            elif QRegularExpression(r"^[0-9a-fA-F]{6}$").match(text).hasMatch():
                self.parnet.parnet.color = "#" + text
            else:
                self.parnet.parnet.color = None

            if self.parnet.parnet.cistemp:
                (h,s,v,a) = QColor(self.parnet.parnet.color).getHsvF() if not self.parnet.parnet.color == None else (0,0,0,0)
                self.parnet.parnet.tcolor = (QColor.fromHsvF(h,max(0,s - 0.2),max(0,v - 0.3),a).name() if v > 0.5 else QColor.fromHsvF(h,min(1.0,s + 0.2),min(1.0,v + 0.3),a).name()) if not self.parnet.parnet.color == None else None
                self.parnet.cistemp = True
        else:
            if QRegularExpression(r"^#[0-9a-fA-F]{6}$").match(text).hasMatch():
                self.parnet.parnet.tcolor = text
                self.parnet.parnet.cistemp = False
            elif QRegularExpression(r"^[0-9a-fA-F]{6}$").match(text).hasMatch():
                self.parnet.parnet.tcolor = "#" + text
                self.parnet.parnet.cistemp = False
            else:
                (h,s,v,a) = QColor(self.parnet.parnet.color).getHsvF() if not self.parnet.parnet.color == None else (0,0,0,0)
                self.parnet.parnet.tcolor = (QColor.fromHsvF(h,max(0,s - 0.2),max(0,v - 0.3),a).name() if v > 0.5 else QColor.fromHsvF(h,min(1.0,s + 0.2),min(1.0,v + 0.3),a).name()) if not self.parnet.parnet.color == None else None
                self.parnet.parnet.cistemp = True
        
        (h,s,v,a) = QColor(self.parnet.parnet.color).getHsvF() if not self.parnet.parnet.color == None else (0,0,1 if self.parnet.parnet.theme else 0,0)
        self.parnet.parnet.theme = v > 0.5
        self.parnet.parnet.update()
        self.parnet.parnet.refreshMenu()
        self.parnet.parnet.button.set()
        self.parnet.parnet.line.set()
        self.parnet.sec.set()
    def keyPressEvent(self, e):
        if e.key() == Qt.Key.Key_Enter or e.key() == Qt.Key.Key_Return:
            self.finish()
        else: super().keyPressEvent(e)
    def focusOutEvent(self, a0):
        self.finish()
        super().focusOutEvent(a0)

class Show(QLabel):
    def __init__(self,parnet,subtype):
        super().__init__(parnet)
        self.parnet = parnet
        self.subtype = subtype
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.set()
    def set(self):
        self.setFixedSize(20,14)
        self.setStyleSheet(f"""
            QLabel {{
                border: none;
                background: transparent;
                font-size: 8pt;
                color: #dcdcdc;
            }}
            """)
        if self.subtype:
            if self.parnet.parnet.init == None:
                self.setText(self.getT(self.parnet.parnet.convert(self.parnet.parnet.dur)))
            else:
                self.setText(self.getT(self.parnet.parnet.init))
        else:
            self.setText(str(self.parnet.parnet.duration) + "s")
    def getT(self,text):
        if not int(text[:2]) == 0:
            return text[:2] + "h" if int(text[:2]) >= 10 else text[1:2] + 'h'
        elif not int(text[3:5]) == 0:
            return text[3:5] + "m" if int(text[3:5]) >= 10 else text[4:5] + "m" 
        else:
            return text[6:8] + "s" if int(text[6:8]) >= 10 else text[7:8] + "s"
        
class Clocker(QLineEdit):
    def __init__(self,parnet,subtype):
        super().__init__(parnet)
        self.parnet = parnet
        self.subtype = subtype
        self.editingFinished.connect(self.finish)
        self.setValidator(QRegularExpressionValidator(QRegularExpression(r"^\d+(?:\.\d+){0,2}$") if self.subtype else QRegularExpression(r"^\d?\d[sS]?$"))) 
        self.set()
        self.hide()
    def set(self):
        self.setGeometry(55 if self.subtype else 75,self.parnet.height() // 2 - 8,55 if self.subtype else 35,16)
        self.setStyleSheet(f"""
            QLineEdit {{
                border: 1px solid #434343;
                background: {"#303030" if self.parnet.parnet.theme else "#121212"};
                border-radius: 3px;
                font-size: 8pt;
                color: #dcdcdc;
                selection-background-color: #4287f5;
                selection-color: "#ffffff";
            }}
            """)
        self.setText((self.parnet.parnet.convert(self.parnet.parnet.dur) if self.parnet.parnet.init == None else self.parnet.parnet.init) if self.subtype else str(self.parnet.parnet.duration))
    def showEvent(self, a0):
        super().showEvent(a0)
        self.set()
    def finish(self):
        text = self.text()
        self.hide()
        if self.subtype:
            if QRegularExpression(r"^\d+(?:\.\d+){0,2}$").match(text).hasMatch():
                self.parnet.parnet.init = self.getT(text)
            else:
                self.parnet.parnet.init = None
        else:
            if QRegularExpression(r"^\d?\d[sS]?$").match(text).hasMatch():
                self.parnet.parnet.duration = num = int(text[:-1]) if not text[-1:].isdigit() else int(text)
            else:
                self.parnet.parnet.duration = 10
            self.parnet.parnet.note.setDuration(self.parnet.parnet.duration)
        self.parnet.sec.set()
    def getT(self,str):
        text = self.text()

        # Check
        arr = text.split(".")
        for i,letter in enumerate(arr):
            if len(letter) < 3 or len(arr) == 3:
                continue
            let = letter[:-2]
            arr.pop(i)
            arr.insert(i,letter[-2:])
            while len(arr) < 3 and not let == "":
                if int(let) == 0:
                    break
                elif len(let) < 2:
                    print("added")
                    arr.insert(i,"0" + let[-1:])
                    let = let[:-1]
                    break
                else:
                    arr.insert(i,let[-2:])
                    let = let[:-2]
        for i in range(3 - len(arr)):
            arr.insert(0,"00")
        for i,letter in enumerate(arr):
            if len(letter) < 2:
                arr.pop(i)
                arr.insert(i,"0" + letter)

        # Shorten
        for i in range(0,len(arr)):
            temp = arr[i]
            arr.pop(i)
            arr.insert(i,temp[-2:])
        
        # Round
        i = 2
        if int(arr[i]) >= 60:
            temp = arr[i]
            arr.pop(i)
            arr.insert(i,str(int(temp) - 60) if int(temp) >= 70 else "0" + str(int(temp) - 60))
            temp = arr[i - 1]
            arr.pop(i - 1)
            arr.insert(i - 1,str(int(temp) + 1) if int(temp) >= 9 else "0" + str(int(temp) + 1))
        i = 1
        if int(arr[i]) >= 60:
            temp = arr[i]
            arr.pop(i)
            arr.insert(i,str(int(temp) - 60) if int(temp) >= 70 else "0" + str(int(temp) - 60))
            temp = arr[i - 1]
            arr.pop(i - 1)
            arr.insert(i - 1,(str(int(temp) + 1) if int(temp) >= 9 else "0" + str(int(temp) + 1)) if int(temp) < 99 else temp)

        return ".".join(arr)
    def keyPressEvent(self, e):
        if e.key() == Qt.Key.Key_Enter or e.key() == Qt.Key.Key_Return:
            self.finish()
        else: super().keyPressEvent(e)
    def focusOutEvent(self, a0):
        self.finish()
        super().focusOutEvent(a0)

class TextSet(QLineEdit):
    def __init__(self,parnet):
        super().__init__(parnet)
        self.parnet = parnet
        self.editingFinished.connect(self.finish)
        self.set()
        self.hide()
    def set(self):
        self.setGeometry(55,self.parnet.height() // 2 - 8,55,16)
        self.setStyleSheet(f"""
            QLineEdit {{
                border: 1px solid #434343;
                background: {"#303030" if self.parnet.parnet.theme else "#121212"};
                border-radius: 3px;
                font-size: 8pt;
                color: #dcdcdc;
                selection-background-color: #4287f5;
                selection-color: "#ffffff";
            }}
            """)
        self.setText(self.parnet.parnet.string)
    def showEvent(self, a0):
        super().showEvent(a0)
        self.set()
    def finish(self):
        text = self.text()
        self.clear()
        self.hide()
        self.parnet.parnet.string = text
        self.parnet.parnet.note.setText(self.parnet.parnet.string)
    def keyPressEvent(self, e):
        if e.key() == Qt.Key.Key_Enter or e.key() == Qt.Key.Key_Return:
            self.finish()
        else: super().keyPressEvent(e)
    def focusOutEvent(self, a0):
        self.finish()
        super().focusOutEvent(a0)

class Blank(QWidget):
    def __init__(self,parnet):
        super().__init__(parnet)
        self.parnet = parnet
    def set(self):
        pass

class SubAct(QWidget):
    def __init__(self,parnet,font,str,i):
        super().__init__(parnet)
        self.parnet = parnet
        self.selected = False
        self.ft = font
        self.i = i
        
        lay = QHBoxLayout()
        lay.setContentsMargins(15,5,15,5)
        self.setLayout(lay)

        self.label = QLabel(str)
        self.label.setFont(QFont(font,9))
        self.label.setStyleSheet(f"color: {"#56804d" if self.selected else "#dcdcdc"};")
        lay.addWidget(self.label)
    def set(self):
        self.label.setStyleSheet(f"color: {"#56804d" if self.selected else "#dcdcdc"};")
    def enterEvent(self, event):
        self.label.setStyleSheet(f"color: {"#344d2e" if self.selected else "#bfbfbf"};")
    def leaveEvent(self, a0):
        self.label.setStyleSheet(f"color: {"#56804d" if self.selected else "#dcdcdc"};")
    def mouseReleaseEvent(self, a0):
        self.parnet.parnet.line.setFont(QFont(self.ft))
        self.parnet.parnet.button.setFont(QFont(self.ft))
        self.parnet.parnet.ft = self.ft
        for c in self.parnet.subm.actions():
            c.defaultWidget().selected = False
            c.defaultWidget().set()
        self.selected = True
        self.set()

class SubAct2(QWidget):
    def __init__(self,parnet,ori):
        super().__init__(parnet)
        self.parnet = parnet
        self.selected = False
        self.ori = ori
        if ori == "tl":
            str = "Top Left"
        elif ori == "tr":
            str = "Top Right"
        elif ori == "bl":
            str = "Bottom Left"
        elif ori == "br":
            str = "Bottom Right"
        
        lay = QHBoxLayout()
        lay.setContentsMargins(15,5,15,5)
        self.setLayout(lay)

        self.label = QLabel(str)
        self.label.setStyleSheet(f"color: {"#56804d" if self.selected else "#dcdcdc"};")
        lay.addWidget(self.label)
    def set(self):
        self.label.setStyleSheet(f"color: {"#56804d" if self.selected else "#dcdcdc"};")
    def enterEvent(self, event):
        self.label.setStyleSheet(f"color: {"#344d2e" if self.selected else "#bfbfbf"};")
    def leaveEvent(self, a0):
        self.label.setStyleSheet(f"color: {"#56804d" if self.selected else "#dcdcdc"};")
    def mouseReleaseEvent(self, a0):
        self.parnet.parnet.note.setPos(self.ori)
        self.parnet.parnet.ori = self.ori
        for c in self.parnet.subm.actions():
            c.defaultWidget().selected = False
            c.defaultWidget().set()
        self.selected = True
        self.set()

class Control(QToolButton):
    def __init__(self, parnet):
        super().__init__(parnet)
        self.parnet = parnet
        self.setMouseTracking(True)
        self.clicked.connect(self.parnet.close)
        self.setAutoRaise(True)
        self.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        self.set()
    def set(self):
        size = QApplication.style().pixelMetric(QApplication.style().PixelMetric.PM_TitleBarButtonSize) + 16
        self.setGeometry(self.parnet.rect().width() - (size + (self.parnet.m - 1) * 2),self.parnet.m - 1,size,size)
        self.update()
    def paintEvent(self, a0):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        (h,s,v,a) = QColor(self.parnet.color).getHsvF() if not self.parnet.color == None else (0,0,0,0)
        m = 7
        r = self.rect().adjusted(m,m,-m,-m)
        
        painter.setPen(QPen((QColor.fromHsvF(h,max(0,s - 0.2),max(0,v - 0.4),a) if v > 0.5 else QColor.fromHsvF(h,min(1.0,s + 0.2),min(1.0,v + 0.1),a)) if not self.parnet.color == None else QColor("#000000" if self.parnet.theme else "#ffffff"),1.5))
        painter.drawLine(r.topLeft(),r.bottomRight())
        painter.drawLine(r.topRight(),r.bottomLeft())

class MenuFilter(QObject):
    def __init__(self,menu):
        super().__init__()
        self.menu = menu
    def eventFilter(self, obj, e):
        if e.type() == e.Type.ContextMenu:
            self.menu.exec(e.globalPos().toPointF().toPoint())
            return True
        return False

class Act(QWidget): 
    def __init__(self, parent,str,type,subtype):
        super().__init__(parent)
        self.parnet = parent
        self.type = type
        self.subtype = subtype

        lay = QHBoxLayout()
        lay.setContentsMargins(15,5,15,5)
        lay.setSpacing(30)
        self.setLayout(lay)

        self.label = QLabel(str)
        lay.addWidget(self.label)
        lay.addStretch(1)

        if type == "t":
            self.sec = Toggle(self,subtype)
        elif type == "v":
            self.sec = Toggle2(self)
        elif type == "d":
            self.subm = QMenu()
            self.subm.setWindowFlags(Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint | Qt.WindowType.NoDropShadowWindowHint)
            self.subm.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
            self.subm.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self.subm.setStyleSheet(f"""
                QMenu {{
                    background: {"#434343" if self.parnet.theme else "#121212"};
                    border-radius: 5px;
                    border-top-left-radius: 0px;
                    border: none;
                    margin: 0;
                }}
                QMenu::item {{
                    padding: 4px 15px;
                    color: #ffffff;
                }}
            """)
            self.action1 = QWidgetAction(self)
            self.action1.setDefaultWidget(SubAct(self,QApplication.font().family(),"Default",0))
            self.subm.addAction(self.action1)

            self.action2 = QWidgetAction(self)
            self.action2.setDefaultWidget(SubAct(self,"Google Sans Flex 24pt","Sans Flex",1))
            self.subm.addAction(self.action2)

            self.action3 = QWidgetAction(self)
            self.action3.setDefaultWidget(SubAct(self,"Montserrat Medium","Montserrat",2))
            self.subm.addAction(self.action3)

            self.action4 = QWidgetAction(self)
            self.action4.setDefaultWidget(SubAct(self,"Roboto Condensed Medium","Roboto",3))
            self.subm.addAction(self.action4)

            self.action5 = QWidgetAction(self)
            self.action5.setDefaultWidget(SubAct(self,"PT Sans","Sans PT",4))
            self.subm.addAction(self.action5)

            for i,c in enumerate(self.subm.actions()):
                if i == self.parnet.settings.get("font"):
                    c.defaultWidget().selected = True
                    c.defaultWidget().set()

            self.sec = Button(self)
            self.sec.clicked.connect(lambda: self.subm.exec(self.mapToGlobal(QPoint(self.rect().right(),0))))
        elif type == "o":
            self.subm = QMenu()
            self.subm.setWindowFlags(Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint | Qt.WindowType.NoDropShadowWindowHint)
            self.subm.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
            self.subm.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self.subm.setStyleSheet(f"""
                QMenu {{
                    background: {"#434343" if self.parnet.theme else "#121212"};
                    border-radius: 5px;
                    border-top-left-radius: 0px;
                    border: none;
                    margin: 0;
                }}
                QMenu::item {{
                    padding: 4px 15px;
                    color: #ffffff;
                }}
            """)
            self.action1 = QWidgetAction(self)
            self.action1.setDefaultWidget(SubAct2(self,"tr"))
            self.subm.addAction(self.action1)

            self.action2 = QWidgetAction(self)
            self.action2.setDefaultWidget(SubAct2(self,"tl"))
            self.subm.addAction(self.action2)

            self.action3 = QWidgetAction(self)
            self.action3.setDefaultWidget(SubAct2(self,"br"))
            self.subm.addAction(self.action3)

            self.action4 = QWidgetAction(self)
            self.action4.setDefaultWidget(SubAct2(self,"bl"))
            self.subm.addAction(self.action4)

            if self.parnet.ori == "tr":
                self.action1.defaultWidget().selected = True
                self.action1.defaultWidget().set()
            elif self.parnet.ori == "tl":
                self.action2.defaultWidget().selected = True
                self.action2.defaultWidget().set()
            elif self.parnet.ori == "bl":
                self.action3.defaultWidget().selected = True
                self.action3.defaultWidget().set()
            elif self.parnet.ori == "br":
                self.action4.defaultWidget().selected = True
                self.action4.defaultWidget().set()

            self.sec = Button(self)
            self.sec.clicked.connect(lambda: self.subm.exec(self.mapToGlobal(QPoint(self.rect().right(),0))))
        elif type == "s":
            self.sec = Blank(self)
        elif type == "c":
            self.sec = Color(self,subtype)
            self.line = ColorIn(self,subtype)
        elif type == "i":
            self.sec = Show(self,subtype)
            self.line = Clocker(self,subtype)
        elif type == "x":
            self.sec = Blank(self)
            self.line = TextSet(self)
        elif type[:1] == "l":
            self.sec = Blank(self)
        lay.addWidget(self.sec)

        self.set()

    def set(self):
        self.label.setStyleSheet("font-size: 9pt; color: #dcdcdc;")
        if self.type[:1] == "l":
            self.label.setStyleSheet(f"font-size: 9pt; color: {"#000000" if self.subtype else "#dcdcdc"};")
    def mouseReleaseEvent(self, e):
        if self.type == "t":
            self.sec.setChecked(not self.sec.isChecked())
            self.sec.repeat() if self.subtype else self.sec.theme()
        elif self.type == "v":
            self.sec.setChecked(not self.sec.isChecked())
            self.sec.vol()
        elif self.type == "d":
            self.subm.exec(self.mapToGlobal(QPoint(self.rect().right(),0)))
        elif self.type == "o":
            self.subm.exec(self.mapToGlobal(QPoint(self.rect().right(),0)))
        elif self.type == "s":
            path, _ = QFileDialog.getOpenFileName(None,"Select WAV file",QStandardPaths.writableLocation(QStandardPaths.StandardLocation.MusicLocation) if os.path.exists(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.MusicLocation)) else QStandardPaths.writableLocation(QStandardPaths.StandardLocation.HomeLocation),"WAV Files (*.wav)")
            self.parnet.sound = path
            self.parnet.note.setSound(path,True)
        elif self.type == "c":
            if not self.line.isVisible():
                self.line.show()
                self.line.setFocus(Qt.FocusReason.MouseFocusReason)
            else: self.line.finish()
        elif self.type == "i":
            if not self.line.isVisible():
                self.line.show()
                self.line.setFocus(Qt.FocusReason.MouseFocusReason)
            else: self.line.finish()
        elif self.type == "x":
            if not self.line.isVisible():
                self.line.show()
                self.line.setFocus(Qt.FocusReason.MouseFocusReason)
            else: self.line.finish()
        elif self.type == "lo":
            self.parnet.showNormal()
            self.parnet.setVisible(True)
            self.parnet.raise_()
            self.parnet.activateWindow()
        elif self.type == "lc":
            self.parnet.state = False
            self.parnet.close()
    def enterEvent(self, event):
        self.label.setStyleSheet("font-size: 9pt; color: #bfbfbf;")
        if self.type[:1] == "l":
            self.label.setStyleSheet(f"font-size: 9pt; color: {"#222222" if self.subtype else "#bfbfbf"};")
    def leaveEvent(self, event):
        self.label.setStyleSheet("font-size: 9pt; color: #dcdcdc;")
        if self.type[:1] == "l":
            self.label.setStyleSheet(f"font-size: 9pt; color: {"#000000" if self.subtype else "#dcdcdc"};")
    def closeEvent(self, a0):
        if self.type == "c":
            self.line.finish()
        return super().closeEvent(a0)

class Edit(QLineEdit):
    def __init__(self,str,parnet):
        super().__init__(str,parnet)
        self.parnet = parnet
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        self.setValidator(QRegularExpressionValidator(QRegularExpression(r"^\d+(?:\.\d+){0,2}$")))
        self.setMouseTracking(True)
        self.set()
    def set(self):
        self.setFixedSize(int(self.parnet.width() * 0.65),int(self.parnet.height() * 0.5))
        self.setStyleSheet(f"""
            QLineEdit {{
                border: none;
                background: transparent;
                border-radius: 0px;
                font-size: {int(min(self.parnet.height(), self.width() * 0.7) * 0.3)}px;
                selection-background-color: #4287f5;
                selection-color: {"#000000" if self.parnet.theme else "#ffffff"};
                color: {("#000000" if self.parnet.theme else "#ffffff") if self.parnet.tcolor == None else self.parnet.tcolor};
            }}
            """)
    def focusInEvent(self, e):
        super().focusInEvent(e)
        self.parnet.tick.stop()
        self.parnet.snap = self.text()
    def focusOutEvent(self, a0):
        super().focusOutEvent(a0)
        if self.parnet.state:
            self.parnet.tick.start()

class Button1(QPushButton):
    def __init__(self,parnet,text):
        super().__init__(parnet)
        self.parnet = parnet
        self.setText(text)
        self.setMouseTracking(True)
        self.setCheckable(True)
        self.setFont(QFont(self.parnet.ft))
        self.clicked.connect(self.parnet.click)
        self.hovered = False
        self.set()
    def set(self):
        self.setFixedHeight(int(self.parnet.height() * 0.4))
        self.setStyleSheet(f"""
            QPushButton {{
                border: none;
                background: transparent;
                font-size: {int(min(self.parnet.height(), self.parnet.width() * 0.7) / 6)}px;
                color: {("#000000" if self.parnet.theme else "#ffffff") if self.parnet.tcolor == None else self.parnet.tcolor};
                border-radius: 0px;
            }}
            """)
    def paintEvent(self,e):
        super().paintEvent(e)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self.hovered:
            r = self.rect().adjusted(0,0,-1,0)
            path = QPainterPath()
            path.moveTo(r.left(),r.top())
            path.lineTo(r.left(),r.bottom() - 5)
            path.quadTo(r.left(),r.bottom(),r.left() + 5,r.bottom())
            path.lineTo(r.right() - 5,r.bottom())
            path.quadTo(r.right(),r.bottom(),r.right(),r.bottom() - 5)
            path.lineTo(r.right(),r.top())
            path.closeSubpath()
            painter.fillPath(path,QColor(255,255,255,10) if not self.parnet.theme else QColor(0,0,0,25))
    def enterEvent(self, event):
        self.hovered = True
        self.update()
        super().enterEvent(event)
    def leaveEvent(self, a0):
        self.hovered = False
        self.update()
        return super().leaveEvent(a0)
            
class Notification(QWidget):
    def __init__(self,parnet):
        super().__init__(flags=Qt.WindowType.FramelessWindowHint | Qt.WindowType.ToolTip)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground,True)
        self.setCursor(Qt.CursorShape.ArrowCursor)
        self.setMouseTracking(True)
        self.parnet = parnet
        self.inner = InnerNote(self)
        
        screen = QApplication.primaryScreen().availableGeometry()
        self.r = QRect(screen.width() - 263, 7, 256, 81)
        self.setGeometry(self.r)
        self.hide()
    def setPos(self,ori):
        screen = QApplication.primaryScreen().availableGeometry()
        if ori == "tr":
            self.r = QRect(screen.width() - 263, 7, 256, 81)
        elif ori == "tl":
            self.r = QRect(7, 7, 256, 81)
        elif ori == "br":
            self.r = QRect(screen.width() - 263, screen.height() - 88, 256, 81)
        elif ori == "bl":
            self.r = QRect(7, screen.height() - 88, 256, 81)
        self.setGeometry(self.r)
        self.inner.setPos(ori[1:] == "r")
    def setSound(self,path: str,sound: bool):
        self.inner.setSound(path,sound)
    def setVolume(self,vol: bool):
        self.inner.setVolume(vol)
    def setDuration(self,time):
        self.inner.setDuration(time)
    def setText(self,text: str):
        self.inner.setText(text)

    def showNote(self):
        self.show()
        self.inner.showNote()

class InnerNote(QWidget):
    def __init__(self,parnet):
        super().__init__(parnet)
        self.setCursor(Qt.CursorShape.ArrowCursor)
        self.setMouseTracking(True)
        self.parnet = parnet
        self.moving = False
        self.ori = True
        self.preclose = False
        self.presound = False

        layout = QHBoxLayout(self)
        layout.setContentsMargins(30,10,30,10)
        layout.setSpacing(25)
        self.icon = QLabel()
        self.text = QLabel("Time's Up")
        layout.addWidget(self.icon)
        layout.addWidget(self.text)
        layout.addStretch(1)
        self.set()

        self.start = QRect(256, 3, 0, 75)
        self.end = QRect(3, 3, 250, 75)
        self.setGeometry(self.start)

        # Sound
        self.sound = QSoundEffect(self)
        self.sound.setSource(QUrl.fromLocalFile(path("ding.wav")))
        self.sound.setVolume(2.0)
        self.sound.setLoopCount(1)
        self.sound.playingChanged.connect(self.presoundOff)

        # Timer
        self.timer = QTimer()
        self.timer.setSingleShot(True)
        self.timer.setInterval(10000)
        self.timer.timeout.connect(self.hideNote)
        self.tickout = QTimer()
        self.tickout.setInterval(10000)
        self.tickout.setSingleShot(True)
        self.tickout.timeout.connect(self.ultifade)

        # Animation
        self.anim = QPropertyAnimation(self, b"geometry")
        self.anim.finished.connect(self.resetClick)
        self.anim.finished.connect(self.movingOff)
        self.anim.finished.connect(self.play)

        self.anim2 = QPropertyAnimation(self, b"geometry")
        self.anim2.setEasingCurve(QEasingCurve.Type.OutQuad)
        self.clicked = self.geometry().adjusted(-3,-3,3,3)

        self.anim3 = QPropertyAnimation(self, b"color")
        self.anim3.setDuration(100)

        self.anim4 = QPropertyAnimation(self, b"geometry")
        self.anim4.setEasingCurve(QEasingCurve.Type.OutQuad)
        self.anim4.finished.connect(self.hideNote)
        self.unclicked = self.geometry().adjusted(3,3,-3,-3)

        self.anim5 = QPropertyAnimation(self, b"geometry")
        self.anim5.finished.connect(self.hide)
        self.anim5.finished.connect(self.movingOff)
        self.anim5.finished.connect(self.parnet.hide)
        self.anim5.finished.connect(self.preC)

        self.anim6 = QPropertyAnimation(self,b"volume")
        self.anim6.setDuration(300)

    def set(self):
        self.theme = QApplication.palette().color(QApplication.palette().ColorRole.Window).lightness() > 180
        self.text.setStyleSheet(f"""
             QLabel {{
                color: {"#000000" if self.theme else "#dcdcdc"};
                font-size: 15pt;
            }}
            """)
        self.icon.setPixmap(QPixmap(path("note.png")).scaled(40,40,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation) if self.theme else QPixmap(path("note2.png")).scaled(40,40,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
        self.hovered = QApplication.palette().color(QApplication.palette().ColorRole.Window).darker(120)
        self.update()
    def paintEvent(self, e):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QApplication.palette().color(QApplication.palette().ColorRole.Window).lighter(200) if QApplication.palette().color(QApplication.palette().ColorRole.Window).lightness() < 180 else QApplication.palette().color(QApplication.palette().ColorRole.Window).darker(200))
        painter.drawRoundedRect(self.rect(),8.0,8.0)

        painter.setBrush(QApplication.palette().color(QApplication.palette().ColorRole.Window).darker(120))
        painter.drawRoundedRect(self.rect().adjusted(1,1,-1,-1),8.0,8.0)

        r = QRectF(self.rect().adjusted(1,1,-1,-1))
        path = QPainterPath()
        if self.ori:
            path.moveTo(r.right() - 25 , r.top())
            path.lineTo(r.right() - 8, r.top())
            path.quadTo(r.right(), r.top(), r.right(), r.top() + 8)
            path.lineTo(r.right(), r.bottom() - 8)
            path.quadTo(r.right(), r.bottom(), r.right() - 8, r.bottom())
            path.lineTo(r.right() - 25, r.bottom())
            path.closeSubpath()
            rect = QRectF(r.right() - 17.5,r.top() + r.height() / 2 - 5,10,10)
        else:
            path.moveTo(r.left() + 25 , r.top())
            path.lineTo(r.left() + 8, r.top())
            path.quadTo(r.left(), r.top(), r.left(), r.top() + 8)
            path.lineTo(r.left(), r.bottom() - 8)
            path.quadTo(r.left(), r.bottom(), r.left() + 8, r.bottom())
            path.lineTo(r.left() + 25, r.bottom())
            path.closeSubpath()
            rect = QRectF(r.left() + 7.5,r.top() + r.height() / 2 - 5,10,10)

        painter.fillPath(path,self.hovered)
        painter.setPen(QPen(QApplication.palette().color(QApplication.palette().ColorRole.Window).darker(120),2.0))
        painter.drawLine(rect.topLeft(), rect.bottomRight())
        painter.drawLine(rect.topRight(), rect.bottomLeft())

    def showNote(self):
        self.moving = True
        self.parnet.parnet.showing = True
        self.show()
        self.raise_()
        self.set()
        self.anim.stop()
        self.anim.setStartValue(self.start)
        self.anim.setEndValue(self.end)
        self.anim.setDuration(450)
        self.anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.anim.start()
        self.timer.start()
    def hideNote(self):
        self.moving = True
        self.parnet.parnet.showing = False
        self.timer.stop()
        self.anim5.stop()
        self.fade()
        self.anim5.setStartValue(self.geometry())
        self.anim5.setEndValue(self.start)
        self.anim5.setEasingCurve(QEasingCurve.Type.InCubic)
        self.anim5.setDuration(750)
        self.anim5.start()

    def getColor(self):
        return self.hovered
    def setColor(self,v):
        self.hovered = v
        self.update()
    color = pyqtProperty(QColor,getColor,setColor)

    def getVol(self):
        return self.sound.volume()
    def setVol(self,v):
        self.sound.setVolume(v)
    volume = pyqtProperty(float,getVol,setVol)

    def mouseReleaseEvent(self, e):
        if self.moving: return
        self.moving = True
        self.raise_()
        r = self.rect()
        if not (QRect(r.right() - 25,r.top(),25,r.height()).contains(e.pos()) if self.ori else QRect(r.left(),r.top(),25,r.height()).contains(e.pos())):
            self.parnet.parnet.showNormal()
            self.parnet.parnet.setVisible(True)
            self.parnet.parnet.raise_()
            self.parnet.parnet.activateWindow()
        self.resetClick()
        self.anim4.setStartValue(self.geometry())
        self.anim4.setEndValue(self.unclicked)
        self.anim4.setDuration(int(125 * ((self.height() - self.unclicked.height()) / 10)))
        self.anim4.start()
    def mousePressEvent(self, e):
        if self.moving: return
        self.anim2.stop()
        self.anim2.setStartValue(self.geometry())
        self.anim2.setEndValue(self.clicked)
        self.anim2.setDuration(100)
        self.anim2.start()
    def enterEvent(self, event):
        self.anim3.setStartValue(self.hovered)
        self.anim3.setEndValue(QColor(150, 48, 27))
        self.anim3.start()
    def leaveEvent(self, a0):
        self.anim3.setStartValue(self.hovered)
        self.anim3.setEndValue(QApplication.palette().color(QApplication.palette().ColorRole.Window).darker(120))
        self.anim3.start()
    def mouseMoveEvent(self, e):
        r = self.rect()
        if (QRect(r.right() - 25,r.top(),25,r.height()).contains(e.pos()) if self.ori else QRect(r.left(),r.top(),25,r.height()).contains(e.pos())):
            self.setCursor(Qt.CursorShape.PointingHandCursor)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)
    def changeEvent(self, e):
        if e.type() == e.Type.PaletteChange:
            self.set()
        super().changeEvent(e)

    def setPos(self,ori):
        self.ori = ori
        lay = self.layout()
        QWidget().setLayout(lay)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(30,10,30,10)
        layout.setSpacing(25)
        if ori == True:
            self.start = QRect(256, 3, 0, 75)
            self.end = QRect(3, 3, 250, 75)
            self.icon = QLabel()
            self.text = QLabel("Time's Up")
            layout.addWidget(self.icon)
            layout.addWidget(self.text)
            layout.addStretch(1)
        elif ori == False:
            self.start = QRect(3, 3, 0, 75)
            self.end = QRect(3, 3, 250, 75)
            self.icon = QLabel()
            self.text = QLabel("Time's Up")
            layout.addStretch(1)
            layout.addWidget(self.text)
            layout.addWidget(self.icon)
        if self.moving: self.setGeometry(self.start)
        self.set()
    def setSound(self,pat,sound):
        try:
            if not isinstance(pat,str): raise
            if not os.path.exists(pat): raise
            if not os.path.splitext(pat)[1] == ".wav": raise
            self.presound = sound
            self.sound.stop()
            self.sound.setSource(QUrl.fromLocalFile(pat))
            self.sound.setVolume(1.0)
            if sound: 
                self.sound.play()
                self.tickout.start()
        except Exception as e:
            self.parnet.parnet.sound = path("ding.wav")
            self.sound.stop()
            self.sound.setSource(QUrl.fromLocalFile(path("ding.wav")))
            self.sound.setVolume(2.0)
    def setVolume(self,vol):
        self.sound.setMuted(not vol)
    def setDuration(self,time):
        self.timer.setInterval(time * 1000)
    def setText(self,text):
        try:
            if not isinstance(text,str): raise
            if text == "": raise
            self.text.setText(text)
        except Exception as e:
            self.parnet.parnet.string = "Time's Up"
            self.text.setText("Time's Up")

    def resetClick(self):
        self.clicked = self.geometry().adjusted(-3,-3,3,3)
        self.unclicked = self.geometry().adjusted(3,3,-3,-3)
    def movingOff(self):
        self.moving = False
    def fade(self):
        if not self.presound:
            self.anim6.stop()
            self.anim6.setStartValue(self.sound.volume())
            self.anim6.setEndValue(0.0)
            self.anim6.start()
    def preC(self):
        if self.preclose:
            self.parnet.parnet.close()
    def play(self):
        self.sound.stop()
        self.sound.setVolume(2.0) if self.sound.source().fileName() == path("ding.wav") else self.sound.setVolume(1.0)
        self.sound.play()
    def presoundOff(self):
        if not self.sound.isPlaying(): self.presound = False
    def ultifade(self):
        if self.presound:
            self.anim6.stop()
            self.anim6.setStartValue(self.sound.volume())
            self.anim6.setEndValue(0.0)
            self.anim6.start()

class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Timer")
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground,True)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground,True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        app.setWindowIcon(QIcon(path("note.png")) if QApplication.palette().color(QApplication.palette().ColorRole.Window).lightness() > 180 else QIcon(path("note2.png")))
        self.setMouseTracking(True)
        self.setMinimumSize(200,100)
        self.resize(400, 200)
        self.settings: dict = MKsettings()
        QGuiApplication.styleHints().colorSchemeChanged.connect(self.themeChange)

        self.theme = self.settings.get("theme")
        self.repeat = self.settings.get("repeat")
        self.dur = self.convert(self.settings.get("time"))
        self.ft = [QApplication.font().family(),"Google Sans Flex 24pt","Montserrat Medium","Roboto Condensed Medium","PT Sans"][int(self.settings.get("font"))]
        self.ori = self.settings.get("ori")
        self.sound = self.settings.get("sound")
        self.volume = self.settings.get("volume")
        self.color = self.settings.get("color")
        self.cistemp = self.settings.get("cistemp")
        self.tcolor = self.settings.get("tcolor")
        self.init = self.settings.get("init")
        self.duration = self.settings.get("duration")
        self.string = self.settings.get("string")

        self.showing = False
        self.state = False
        self.snap = ""
        self.m = 3
        self.drag = Resize.NONE
        self.prep = None
        self.preg = None
        self.int = QWidgetAction(self)
        self.int.setDefaultWidget(Act(self,"Initial","i",True))
        
        self.themec = None

        # Timer
        self.timer = QElapsedTimer()
        self.timer.start()
        self.tick = QTimer(self)
        self.tick.setInterval(50)
        self.tick.timeout.connect(self.timeout)

        # Tray
        self.tray = QSystemTrayIcon(self)
        self.tray.setIcon(QIcon(path("tray.png")) if QApplication.palette().color(QApplication.palette().ColorRole.Window).lightness() > 180 else QIcon(path("tray2.png")))
        self.tray.setToolTip("Timer")
        self.tray.activated.connect(self.trayClicked)
        self.tray.show()

        # Control
        self.cl = Control(self)

        # Note
        self.note = Notification(self)
        self.note.setPos(self.ori)
        self.note.setSound(self.sound,False)
        self.note.setVolume(self.volume)
        self.note.setDuration(self.duration)
        self.note.setText(self.string)

        # Layout
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignBottom)
        layout.setSpacing(0)
        layout.setContentsMargins(self.m + 1,int(self.height() * 0.05),self.m + 1,self.m)
        self.setLayout(layout)

        # Clock
        self.line = Edit(None,self)
        self.line.setText(self.settings.get("time") if self.init == None else self.init)
        self.line.setFont(QFont(self.ft))
        self.line.editingFinished.connect(self.textChange)
        self.textChange()
        layout.addWidget(self.line,alignment=Qt.AlignmentFlag.AlignHCenter)

        # Start
        self.button = Button1(self,"Start")
        layout.addWidget(self.button)

        # Menu
        self.men = QMenu()
        self.men.setWindowFlags(Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint | Qt.WindowType.NoDropShadowWindowHint)
        self.men.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.men.setStyleSheet(f"""
            QMenu {{
                background: {"#434343" if self.theme else "#121212"};
                border-radius: 5px;
                border: none;
                margin: 0;
            }}
            QMenu::item:disabled {{
                color: {"#8c8c8c" if self.theme else "#787878"};
            }}
            QMenu::separator {{
                height: 1px;
                margin: 0.5px 7px;
                background: {"#252525" if not self.theme else "#B5B5B5"};
            }}
            """)
        self.the = QWidgetAction(self)
        self.the.setDefaultWidget(Act(self,"Theme","t",False))
        self.men.addAction(self.the)
        self.re = QWidgetAction(self)
        self.re.setDefaultWidget(Act(self,"Repeat","t",True))
        self.men.addAction(self.re)
        self.vo = QWidgetAction(self)
        self.vo.setDefaultWidget(Act(self,"Volume","v",None))
        self.men.addAction(self.vo)
        
        self.fon = QWidgetAction(self)
        self.fon.setDefaultWidget(Act(self,"Font","d",None))
        self.men.addAction(self.fon)
        self.po = QWidgetAction(self)
        self.po.setDefaultWidget(Act(self,"Position","o",None))
        self.men.addAction(self.po)

        self.son = QWidgetAction(self)
        self.son.setDefaultWidget(Act(self,"Sound","s",None))
        self.men.addAction(self.son)
        self.txt = QWidgetAction(self)
        self.txt.setDefaultWidget(Act(self,"Text","x",None))
        self.men.addAction(self.txt)

        self.col = QWidgetAction(self)
        self.col.setDefaultWidget(Act(self,"Color","c",True))
        self.men.addAction(self.col)
        self.pai = QWidgetAction(self)
        self.pai.setDefaultWidget(Act(self,"Paint","c",False))
        self.men.addAction(self.pai)

        self.int = QWidgetAction(self)
        self.int.setDefaultWidget(Act(self,"Initial","i",True))
        self.men.addAction(self.int)
        self.du = QWidgetAction(self)
        self.du.setDefaultWidget(Act(self,"Duration","i",False))
        self.men.addAction(self.du)

        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(lambda e: self.men.exec(self.mapToGlobal(e)))
        for child in self.children():
            child.installEventFilter(MenuFilter(self.men))
            child.installEventFilter(ResizeFilter(self))

    def textChange(self):
        text = self.line.text()

        # Check
        arr = text.split(".")
        for i,letter in enumerate(arr):
            if len(letter) < 3 or len(arr) == 3:
                continue
            let = letter[:-2]
            arr.pop(i)
            arr.insert(i,letter[-2:])
            while len(arr) < 3 and not let == "":
                if int(let) == 0:
                    break
                elif len(let) < 2:
                    arr.insert(i,"0" + let[-1:])
                    let = let[:-1]
                    break
                else:
                    arr.insert(i,let[-2:])
                    let = let[:-2]
        for i in range(3 - len(arr)):
            arr.insert(0,"00")
        for i,letter in enumerate(arr):
            if len(letter) < 2:
                arr.pop(i)
                arr.insert(i,"0" + letter)

        # Shorten
        for i in range(0,len(arr)):
            temp = arr[i]
            arr.pop(i)
            arr.insert(i,temp[-2:])
        
        # Round
        i = 2
        if int(arr[i]) >= 60:
            temp = arr[i]
            arr.pop(i)
            arr.insert(i,str(int(temp) - 60) if int(temp) >= 70 else "0" + str(int(temp) - 60))
            temp = arr[i - 1]
            arr.pop(i - 1)
            arr.insert(i - 1,str(int(temp) + 1) if int(temp) >= 9 else "0" + str(int(temp) + 1))
        i = 1
        if int(arr[i]) >= 60:
            temp = arr[i]
            arr.pop(i)
            arr.insert(i,str(int(temp) - 60) if int(temp) >= 70 else "0" + str(int(temp) - 60))
            temp = arr[i - 1]
            arr.pop(i - 1)
            arr.insert(i - 1,(str(int(temp) + 1) if int(temp) >= 9 else "0" + str(int(temp) + 1)) if int(temp) < 99 else temp)

        self.line.setText(".".join(arr))
        self.int.defaultWidget().sec.set()
        if self.state and not self.snap == self.line.text():
            self.dur = self.convert(".".join(arr))
            self.timer.start()
            self.tick.start()
        elif not self.state:
            self.dur = self.convert(self.line.text())
        self.line.clearFocus()
    def click(self,e):
        if e:
            self.button.setText("Stop")
            self.tick.start()
            self.timer.start()
            self.state = True
        else:
            self.button.setText("Start")
            self.tick.stop()
            self.dur -= self.timer.elapsed()
            self.state = False
    
    def refreshMenu(self):
        self.men.setStyleSheet(f"""
            QMenu {{
                background: {"#434343" if self.theme else "#121212"};
                border-radius: 5px;
                border: none;
                margin: 0;
            }}
            QMenu::item:selected {{
                color: #999999;
            }}
            QMenu::item:disabled {{
                color: {"#8c8c8c" if self.theme else "#787878"};
            }}
            QMenu::separator {{
                height: 1px;
                margin: 0.5px 7px;
                background: {"#252525" if not self.theme else "#B5B5B5"};
            }}
            """)
        
        max_width = 0
        for action in self.men.actions():
            w = action.defaultWidget()
            max_width = max(max_width, w.sizeHint().width())
            w.sec.set()
        for action in self.men.actions():
            action.defaultWidget().setFixedWidth(max_width)
        self.men.hide()
        self.men.adjustSize()
        self.men.show()
    def trayClicked(self, r):
        if r == QSystemTrayIcon.ActivationReason.Trigger:
            self.showNormal()
            self.setVisible(True)
            self.raise_()
            self.activateWindow()
        elif r == QSystemTrayIcon.ActivationReason.Context:
            self.traymen = QMenu()
            self.traymen.setWindowFlags(Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint | Qt.WindowType.NoDropShadowWindowHint)
            self.traymen.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
            self.traymen.setStyleSheet(f"""
                QMenu {{
                    background: {QApplication.palette().color(QApplication.palette().ColorRole.Window).name()};
                    border-radius: 5px;
                    border: none;
                    margin: 0;
                }}
                QMenu::separator {{
                    height: 1px;
                    margin: 0.5px 7px;
                    background: {"#252525" if not self.theme else "#B5B5B5"};
                }}
                """)
            action1 = QWidgetAction(self)
            action1.setDefaultWidget(Act(self,"Open","lo",QApplication.palette().color(QApplication.palette().ColorRole.Window).lightness() > 180))
            self.traymen.addAction(action1)

            action2 = QWidgetAction(self)
            action2.setDefaultWidget(Act(self,"Close","lc",QApplication.palette().color(QApplication.palette().ColorRole.Window).lightness() > 180))
            self.traymen.addAction(action2)

            for act in self.traymen.actions():
                act.setEnabled(False)
            QApplication.instance().installEventFilter(self)
            rect = self.tray.geometry()
            self.traymen.setActiveAction(None)
            self.traymen.clearFocus()
            self.traymen.popup(QPoint(rect.left(),rect.top() - self.traymen.sizeHint().height()))
    def timeout(self):
        self.line.setText(self.convert(max(0,self.dur - self.timer.elapsed())))
        if (self.dur - self.timer.elapsed()) // 1000 <= 0:
            if not self.showing:
                self.note.showNote()
            if self.repeat:
                self.tick.start()
                self.timer.start()
                self.state = True
            else:
                self.tick.stop()
                self.state = False
                self.button.setText("Start")
                self.button.setChecked(False)
                self.line.setText(self.convert(self.dur))
    def themeChange(self):
        self.the.defaultWidget().sec.setChecked(QApplication.palette().color(QApplication.palette().ColorRole.Window).lightness() < 180)
        self.the.defaultWidget().sec.theme()
        self.tray.setIcon(QIcon(path("tray.png")) if QApplication.palette().color(QApplication.palette().ColorRole.Window).lightness() < 180 else QIcon(path("tray2.png")))
        app.setWindowIcon(QIcon(path("note.png")) if QApplication.palette().color(QApplication.palette().ColorRole.Window).lightness() < 180 else QIcon(path("note2.png")))
    def paintEvent(self, e):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(QColor(("#000000" if self.theme else "#ffffff") if self.tcolor == None else self.tcolor),(0.4 if self.theme else 0.1) if self.tcolor == None else 0.25))
        painter.setBrush(QColor(("#f0f0f0" if self.theme else "#1e1e1e") if self.color == None else self.color))
        painter.drawRoundedRect(self.rect().adjusted(self.m - 1,self.m - 1,-self.m - 1,-self.m - 1),5.0,5.0)

    def convert(self,value):
        if isinstance(value,str):
            sub = 2
            h = int(value[:sub])
            m = int(value[sub + 1:sub + 3])
            s = int(value[sub + 4:sub + 6])
            return (h * 3600 + m * 60 + s) * 1000
        elif isinstance(value,int):
            v = value // 1000
            h = v // 3600
            m = (v - h * 3600) // 60
            s = v - (h * 3600 + m * 60)
            return f"{h if h >= 10 else "0" + str(h)}.{m if m >= 10 else "0" + str(m)}.{s if s >= 10 else "0" + str(s)}"
    
    def resizeEvent(self, a0):
        super().resizeEvent(a0)
        self.line.set()
        layout = self.layout()
        layout.setContentsMargins(self.m,int(self.height() * 0.05),self.m,self.m)
        self.button.set()
        self.cl.set()
    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() == e.Type.ActivationChange:
            if self.isActiveWindow():
                self.line.clearFocus()
            else:
                self.line.clearFocus()
    def closeEvent(self, e):
        if self.state:
            self.hide()
            e.ignore()
        elif self.showing:
            self.hide()
            e.ignore()
            self.note.inner.preclose = True
            self.note.inner.hideNote()
        else:
            if sys.platform == "win32":
                base_dir = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~\\AppData\\Roaming")), "Timer")
            elif sys.platform == "darwin":
                base_dir = os.path.join(os.path.expanduser("~/Library/Application Support"), "Timer")
            else:
                base_dir = os.path.join(os.path.expanduser("~/.config"), "Timer")
            os.makedirs(base_dir, exist_ok=True)
            settings_path = os.path.join(base_dir, "settings.json")
            new_settings = {
                "time": self.convert(self.dur),
                "theme": self.theme,
                "repeat": self.repeat,
                "font": [self,QApplication.font().family(),"Google Sans Flex 24pt","Montserrat Medium","Roboto Condensed Medium","PT Sans"].index(self.ft) - 1,
                "ori": self.ori,
                "sound": self.sound,
                "volume": self.volume,
                "color": self.color,
                "tcolor": self.tcolor,
                "cistemp": self.cistemp,
                "init": self.init,
                "duration": self.duration,
                "string": self.string
            }
            with open(settings_path, "w", encoding="utf-8") as f:
                json.dump(new_settings, f, indent=4)
                f.flush()
                os.fsync(f.fileno())
            e.accept()
            app.quit()
    def eventFilter(self, obj, e):
        if e.type() == e.Type.MouseButtonRelease:
            for act in self.traymen.actions():
                act.setEnabled(True)
            QApplication.instance().removeEventFilter(self)
            return True
        elif e.type() == e.Type.MouseMove:
            for act in self.traymen.actions():
                act.setEnabled(True)
            QApplication.instance().removeEventFilter(self)
        return False
    def mouseMoveEvent(self, e):
        if self.drag == Resize.NONE:
            m = self.m * 3
            if e.pos().x() < m and e.pos().y() < m:
                self.setCursor(Qt.CursorShape.SizeFDiagCursor)
            elif e.pos().x() > self.width() - m and e.pos().y() < m:
                self.setCursor(Qt.CursorShape.SizeBDiagCursor)
            elif e.pos().x() < m and e.pos().y() > self.height() - m:
                self.setCursor(Qt.CursorShape.SizeBDiagCursor)
            elif e.pos().x() > self.width() - m and e.pos().y() > self.height() - m:
                self.setCursor(Qt.CursorShape.SizeFDiagCursor)
            elif e.pos().x() < m or e.pos().x() > self.width() - m:
                self.setCursor(Qt.CursorShape.SizeHorCursor)
            elif e.pos().y() < m or e.pos().y() > self.height() - m:
                self.setCursor(Qt.CursorShape.SizeVerCursor)
            elif self.button.geometry().contains(e.pos()):
                self.setCursor(Qt.CursorShape.ArrowCursor)
            elif self.cl.geometry().contains(e.pos()):
                self.setCursor(Qt.CursorShape.PointingHandCursor)
            else:
                self.setCursor(Qt.CursorShape.ArrowCursor)
        else:
            screenobj = QGuiApplication.screenAt(e.globalPosition().toPoint())
            if screenobj: screen = screenobj.availableGeometry()
            else: screen = QGuiApplication.primaryScreen().availableGeometry()
            x = e.globalPosition().toPoint().x()
            y = e.globalPosition().toPoint().y()
            geo = QRect(self.preg)
            if self.drag == Resize.CENTER:
                geo.moveTo(
                    min(max(screen.left(), self.preg.x() + (x - self.prep.x())),screen.right() - self.preg.width() + self.m),
                    min(max(screen.top(), self.preg.y() + (y - self.prep.y())),screen.bottom() - self.preg.height() + self.m)
                )
            if self.drag in (Resize.LEFT, Resize.TOPLEFT, Resize.BOTTOMLEFT):
                geo.setLeft(min(x, geo.right() - 200))
            if self.drag in (Resize.RIGHT, Resize.TOPRIGHT, Resize.BOTTOMRIGHT):
                geo.setRight(max(x - self.rm, geo.left() + 200))
            if self.drag in (Resize.TOP, Resize.TOPLEFT, Resize.TOPRIGHT):
                geo.setTop(min(y,geo.bottom() - 100))
            if self.drag in (Resize.BOTTOM, Resize.BOTTOMLEFT, Resize.BOTTOMRIGHT):
                geo.setBottom(max(y - self.bm, geo.top() + 100))
            if geo != self.geometry():
                self.setGeometry(geo)
                
        super().mouseMoveEvent(e)
    def mouseReleaseEvent(self, e):
        self.drag = Resize.NONE
        QApplication.restoreOverrideCursor()
        super().mouseReleaseEvent(e)
    def mousePressEvent(self, event):
        pos = self.window().mapFromGlobal(event.globalPosition().toPoint())
        m = self.m * 3
        x, y = pos.x(), pos.y()
        w, h = self.window().width(), self.window().height()
        if x < m and y < m:
            self.drag = Resize.TOPLEFT
        elif x > w - m and y < m:
            self.drag = Resize.TOPRIGHT
        elif x < m and y > h - m:
            self.drag = Resize.BOTTOMLEFT
        elif x > w - m and y > h - m:
            self.drag = Resize.BOTTOMRIGHT
        elif x < m:
            self.drag = Resize.LEFT
        elif x > w - m:
            self.drag = Resize.RIGHT
        elif y < m:
            self.drag = Resize.TOP
        elif y > h - m:
            self.drag = Resize.BOTTOM
        elif self.cl.rect().contains(event.position().toPoint()):
            super().mousePressEvent(event)
        elif y < int(self.height() * 0.05) * 2:
            self.drag = Resize.CENTER
        else:
            self.drag = Resize.NONE
        if self.drag == Resize.NONE:
            super().mousePressEvent(event)
        else:
            self.prep = event.globalPosition().toPoint()
            self.preg = QRect(self.geometry())
            self.rm  = self.frameGeometry().right()   - self.geometry().right()
            self.bm = self.frameGeometry().bottom()  - self.geometry().bottom()
            
ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Entercrypt")
app = QApplication(sys.argv)
app.setApplicationName("Timer")
app.setOrganizationName("Entercrypt")
app.setStyle("Fusion")
QFontDatabase.addApplicationFont(path("flex.ttf"))
QFontDatabase.addApplicationFont(path("mont.ttf"))
QFontDatabase.addApplicationFont(path("robo.ttf"))
QFontDatabase.addApplicationFont(path("pt.ttf"))
window = Window()
window.show()
app.exec()