"""
UI Styles Module
Contains stylesheet definitions for pharmacy theme (light teal/white).
"""

# Pharmacy Theme Colors
# Primary: Teal #00A99D
# Secondary: Orange #F7941D
# Background: White #FFFFFF
# Light Gray: #F5F5F5
# Dark Text: #333333
# Light Text: #666666

DARK_THEME = """
/* Main Window */
QMainWindow {
    background-color: #F5F5F5;
}

/* Sidebar */
QFrame#sidebar {
    background-color: #00A99D;
    border-right: none;
}

QPushButton#sidebarButton {
    background-color: transparent;
    border: none;
    border-radius: 8px;
    padding: 12px 16px;
    text-align: left;
    color: #FFFFFF;
    font-size: 14px;
    font-weight: 500;
    margin: 4px 8px;
}

QPushButton#sidebarButton:hover {
    background-color: rgba(255, 255, 255, 0.2);
}

QPushButton#sidebarButton:pressed {
    background-color: rgba(255, 255, 255, 0.3);
}

QPushButton#sidebarButton[active="true"] {
    background-color: #FFFFFF;
    color: #00A99D;
    font-weight: 600;
}

/* Content Area */
QFrame#contentArea {
    background-color: #F5F5F5;
}

/* Cards */
QFrame.card {
    background-color: #FFFFFF;
    border-radius: 12px;
    border: 1px solid #E0E0E0;
    padding: 16px;
}

QLabel.cardTitle {
    color: #00A99D;
    font-size: 14px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1px;
}

QLabel.cardValue {
    color: #333333;
    font-size: 32px;
    font-weight: 700;
}

QLabel.cardSubtext {
    color: #666666;
    font-size: 12px;
}

/* Labels */
QLabel {
    color: #333333;
    font-size: 13px;
}

QLabel#titleLabel {
    color: #00A99D;
    font-size: 24px;
    font-weight: 700;
}

QLabel#subtitleLabel {
    color: #666666;
    font-size: 14px;
}

/* Input Fields */
QLineEdit {
    background-color: #FFFFFF;
    border: 2px solid #E0E0E0;
    border-radius: 8px;
    padding: 10px 12px;
    color: #333333;
    font-size: 13px;
    selection-background-color: #00A99D;
}

QLineEdit:focus {
    border-color: #00A99D;
}

QLineEdit:disabled {
    background-color: #F5F5F5;
    color: #999999;
}

/* ComboBox */
QComboBox {
    background-color: #FFFFFF;
    border: 2px solid #E0E0E0;
    border-radius: 8px;
    padding: 10px 12px;
    color: #333333;
    font-size: 13px;
}

QComboBox:hover {
    border-color: #00A99D;
}

QComboBox:focus {
    border-color: #00A99D;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
}

QComboBox::down-arrow {
    /* Use a real dropdown arrow icon instead of the fallback "dots" */
    image: url(assets/icons/dropdown_arrow.svg);
    width: 12px;
    height: 12px;
    margin-right: 10px;
}

QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    border: 2px solid #00A99D;
    border-radius: 8px;
    selection-background-color: #00A99D;
    selection-color: #FFFFFF;
    color: #333333;
    padding: 4px;
}

/* Buttons */
QPushButton {
    background-color: #00A99D;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    color: #FFFFFF;
    font-size: 13px;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #008F85;
}

QPushButton:pressed {
    background-color: #007A72;
}

QPushButton:disabled {
    background-color: #CCCCCC;
    color: #999999;
}

QPushButton#successButton {
    background-color: #00A99D;
}

QPushButton#successButton:hover {
    background-color: #008F85;
}

QPushButton#dangerButton {
    background-color: #E74C3C;
}

QPushButton#dangerButton:hover {
    background-color: #C0392B;
}

QPushButton#warningButton {
    background-color: #F7941D;
    color: #FFFFFF;
}

QPushButton#warningButton:hover {
    background-color: #E08515;
}

QPushButton#secondaryButton {
    background-color: transparent;
    border: 2px solid #00A99D;
    color: #00A99D;
}

QPushButton#secondaryButton:hover {
    background-color: #00A99D;
    color: #FFFFFF;
}

/* Tables */
QTableWidget {
    background-color: #FFFFFF;
    border: 1px solid #E0E0E0;
    border-radius: 8px;
    gridline-color: #E0E0E0;
    color: #333333;
    font-size: 13px;
    outline: none;
}

QTableWidget::item {
    padding: 8px;
    border: none;
    border-bottom: 1px solid #F0F0F0;
    color: #333333;
}

QTableWidget::item:selected {
    background-color: #00A99D;
    color: #FFFFFF;
}

QTableWidget::item:hover {
    background-color: #E8F8F7;
    color: #333333;
}

QTableWidget::item:selected:hover {
    background-color: #008F85;
    color: #FFFFFF;
}

QHeaderView::section {
    background-color: #00A99D;
    color: #FFFFFF;
    padding: 10px;
    border: none;
    border-right: 1px solid #008F85;
    border-bottom: none;
    font-weight: 600;
    font-size: 13px;
}

QHeaderView::section:hover {
    background-color: #008F85;
}

/* Table corner button (top-right corner where headers meet) */
QTableCornerButton::section {
    background-color: #00A99D;
    border: none;
}

/* Table corner button - matches header color */
QTableCornerButton::section {
    background-color: #00A99D;
    border: none;
}

/* Table scrollbars - simple clean design */
QTableWidget QScrollBar:vertical {
    border: none;
    background-color: #F0F0F0;
    width: 10px;
    margin: 0px;
    border-radius: 5px;
}

QTableWidget QScrollBar::handle:vertical {
    background-color: #CCCCCC;
    border-radius: 5px;
    min-height: 30px;
}

QTableWidget QScrollBar::handle:vertical:hover {
    background-color: #00A99D;
}

QTableWidget QScrollBar::add-line:vertical,
QTableWidget QScrollBar::sub-line:vertical {
    height: 0px;
    background: none;
}

QTableWidget QScrollBar::add-page:vertical,
QTableWidget QScrollBar::sub-page:vertical {
    background: #F0F0F0;
}

/* Horizontal scrollbar: keep normal behavior (only appears when needed) */
QTableWidget QScrollBar:horizontal {
    border: none;
    background-color: #F0F0F0;
    height: 10px;
    margin: 0px;
    border-radius: 5px;
}

QTableWidget QScrollBar::handle:horizontal {
    background-color: #CCCCCC;
    border-radius: 5px;
    min-width: 30px;
}

QTableWidget QScrollBar::handle:horizontal:hover {
    background-color: #00A99D;
}

QTableWidget QScrollBar::add-line:horizontal,
QTableWidget QScrollBar::sub-line:horizontal {
    width: 0px;
    background: none;
}

QTableWidget QScrollBar::add-page:horizontal,
QTableWidget QScrollBar::sub-page:horizontal {
    background: #F0F0F0;
}

/* ScrollBar */
QScrollBar:vertical {
    border: none;
    background-color: #E8E8E8;
    width: 10px;
    margin: 0px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background-color: #00A99D;
    border-radius: 5px;
    min-height: 30px;
    margin: 2px;
}

QScrollBar::handle:vertical:hover {
    background-color: #008F85;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
    border: none;
    background: none;
}

QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
}

QScrollBar:horizontal {
    border: none;
    background-color: #E8E8E8;
    height: 10px;
    margin: 0px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal {
    background-color: #00A99D;
    border-radius: 5px;
    min-width: 30px;
    margin: 2px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #008F85;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
    border: none;
    background: none;
}

QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
    background: none;
}

/* SpinBox / DoubleSpinBox */
QSpinBox, QDoubleSpinBox {
    background-color: #FFFFFF;
    border: 2px solid #E0E0E0;
    border-radius: 8px;
    padding: 10px 12px;
    color: #333333;
    font-size: 13px;
}

QSpinBox:focus, QDoubleSpinBox:focus {
    border-color: #00A99D;
}

QSpinBox::up-button, QDoubleSpinBox::up-button {
    background-color: #00A99D;
    border-radius: 4px;
    width: 20px;
}

QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover {
    background-color: #008F85;
}

QSpinBox::down-button, QDoubleSpinBox::down-button {
    background-color: #00A99D;
    border-radius: 4px;
    width: 20px;
}

QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {
    background-color: #008F85;
}

/* DateEdit */
QDateEdit {
    background-color: #FFFFFF;
    border: 2px solid #E0E0E0;
    border-radius: 8px;
    padding: 10px 12px;
    color: #333333;
    font-size: 13px;
}

QDateEdit:focus {
    border-color: #00A99D;
}

QDateEdit::drop-down {
    border: none;
    width: 30px;
}

QCalendarWidget {
    background-color: #FFFFFF;
}

QCalendarWidget QToolButton {
    background-color: #00A99D;
    color: #FFFFFF;
    border-radius: 4px;
}

QCalendarWidget QToolButton:hover {
    background-color: #008F85;
}

QCalendarWidget QMenu {
    background-color: #FFFFFF;
    color: #333333;
}

QCalendarWidget QSpinBox {
    background-color: #FFFFFF;
    color: #333333;
}

QCalendarWidget QAbstractItemView {
    background-color: #FFFFFF;
    selection-background-color: #00A99D;
    selection-color: #FFFFFF;
}

/* Message Box */
QMessageBox {
    background-color: #FFFFFF;
}

QMessageBox QLabel {
    color: #333333;
}

QMessageBox QPushButton {
    min-width: 80px;
}

/* Dialog */
QDialog {
    background-color: #FFFFFF;
}

/* GroupBox */
QGroupBox {
    border: 2px solid #E0E0E0;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 12px;
    color: #333333;
    font-weight: 600;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 8px;
    color: #00A99D;
}

/* Radio Button */
QRadioButton {
    color: #333333;
    spacing: 8px;
}

QRadioButton::indicator {
    width: 18px;
    height: 18px;
    border-radius: 9px;
    border: 2px solid #E0E0E0;
    background-color: #FFFFFF;
}

QRadioButton::indicator:hover {
    border-color: #00A99D;
}

QRadioButton::indicator:checked {
    border-color: #00A99D;
    background-color: #00A99D;
}

/* CheckBox */
QCheckBox {
    color: #333333;
    spacing: 8px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 2px solid #E0E0E0;
    background-color: #FFFFFF;
}

QCheckBox::indicator:hover {
    border-color: #00A99D;
}

QCheckBox::indicator:checked {
    border-color: #00A99D;
    background-color: #00A99D;
}

/* Frame - default white, but sidebar frames are transparent */
QFrame {
    background-color: #FFFFFF;
}

QFrame#sidebar QFrame {
    background-color: transparent;
}

QFrame#sidebar QLabel {
    background-color: transparent;
}

/* ScrollArea */
QScrollArea {
    background-color: #F5F5F5;
    border: none;
}

QScrollArea > QWidget > QWidget {
    background-color: #F5F5F5;
}
"""
