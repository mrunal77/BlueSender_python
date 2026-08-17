from PyQt6.QtGui import QColor, QPalette, QFont

COLORS = {
    "primary": "#2196F3",
    "secondary": "#1976D2",
    "accent": "#03A9F4",
    "background": "#F5F5F5",
    "surface": "#FFFFFF",
    "text_primary": "#212121",
    "text_secondary": "#757575",
    "success": "#4CAF50",
    "error": "#F44336",
    "warning": "#FF9800",
}

FONTS = {
    "title": QFont("sans-serif", 18, QFont.Weight.Bold),
    "header": QFont("sans-serif", 14, QFont.Weight.DemiBold),
    "body": QFont("sans-serif", 12, QFont.Weight.Normal),
    "small": QFont("sans-serif", 10, QFont.Weight.Normal),
}

SPACING = {
    "xs": 4,
    "sm": 8,
    "md": 12,
    "lg": 16,
    "xl": 24,
}


def get_stylesheet():
    return f"""
    QMainWindow {{
        background-color: {COLORS["background"]};
    }}
    
    QWidget {{
        font-family: sans-serif;
        font-size: 12px;
    }}
    
    QPushButton {{
        background-color: {COLORS["primary"]};
        color: white;
        border: none;
        border-radius: 4px;
        padding: 8px 16px;
        font-size: 12px;
        min-width: 80px;
    }}
    
    QPushButton:hover {{
        background-color: {COLORS["accent"]};
    }}
    
    QPushButton:pressed {{
        background-color: {COLORS["secondary"]};
    }}
    
    QPushButton:disabled {{
        background-color: #BDBDBD;
        color: #757575;
    }}
    
    QPushButton#SecondaryButton {{
        background-color: {COLORS["surface"]};
        color: {COLORS["primary"]};
        border: 1px solid {COLORS["primary"]};
    }}
    
    QPushButton#SecondaryButton:hover {{
        background-color: #E3F2FD;
    }}
    
    QTextEdit, QLineEdit {{
        background-color: {COLORS["surface"]};
        border: 1px solid #E0E0E0;
        border-radius: 4px;
        padding: 8px;
        font-size: 12px;
    }}
    
    QTextEdit:focus, QLineEdit:focus {{
        border: 2px solid {COLORS["primary"]};
    }}
    
    QComboBox {{
        background-color: {COLORS["surface"]};
        border: 1px solid #E0E0E0;
        border-radius: 4px;
        padding: 8px;
        min-height: 25px;
    }}
    
    QComboBox:focus {{
        border: 2px solid {COLORS["primary"]};
    }}
    
    QComboBox::drop-down {{
        border: none;
        width: 25px;
    }}
    
    QTabWidget::pane {{
        border: 1px solid #E0E0E0;
        background-color: {COLORS["surface"]};
        border-radius: 4px;
    }}
    
    QTabBar::tab {{
        background-color: {COLORS["background"]};
        color: {COLORS["text_secondary"]};
        padding: 10px 20px;
        border: 1px solid #E0E0E0;
        border-bottom: none;
        border-top-left-radius: 4px;
        border-top-right-radius: 4px;
    }}
    
    QTabBar::tab:selected {{
        background-color: {COLORS["surface"]};
        color: {COLORS["primary"]};
        font-weight: bold;
    }}
    
    QTabBar::tab:hover:!selected {{
        background-color: #E3F2FD;
    }}
    
    QListWidget {{
        background-color: {COLORS["surface"]};
        border: 1px solid #E0E0E0;
        border-radius: 4px;
        padding: 4px;
    }}
    
    QListWidget::item {{
        padding: 8px;
        border-bottom: 1px solid #EEEEEE;
    }}
    
    QListWidget::item:selected {{
        background-color: #E3F2FD;
        color: {COLORS["primary"]};
    }}
    
    QCheckBox {{
        spacing: 8px;
    }}
    
    QCheckBox::indicator {{
        width: 18px;
        height: 18px;
        border-radius: 3px;
        border: 2px solid #BDBDBD;
    }}
    
    QCheckBox::indicator:checked {{
        background-color: {COLORS["primary"]};
        border-color: {COLORS["primary"]};
    }}
    
    QProgressBar {{
        border: none;
        border-radius: 4px;
        background-color: #E0E0E0;
        height: 8px;
    }}
    
    QProgressBar::chunk {{
        background-color: {COLORS["primary"]};
        border-radius: 4px;
    }}
    
    QStatusBar {{
        background-color: {COLORS["surface"]};
        border-top: 1px solid #E0E0E0;
        color: {COLORS["text_secondary"]};
    }}
    
    QLabel#TitleLabel {{
        font-size: 18px;
        font-weight: bold;
        color: {COLORS["primary"]};
    }}
    
    QLabel#HeaderLabel {{
        font-size: 14px;
        font-weight: bold;
        color: {COLORS["text_primary"]};
    }}
    
    QLabel#StatusLabel {{
        font-size: 10px;
        color: {COLORS["text_secondary"]};
    }}
    
    QLabel#SuccessLabel {{
        color: {COLORS["success"]};
    }}
    
    QLabel#ErrorLabel {{
        color: {COLORS["error"]};
    }}
    """
