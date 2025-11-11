"""
학교 급식 조회 프로그램 - 설정 및 유틸리티
"""

# NEIS API 설정
NEIS_CONFIG = {
    'api_key': '3aeace82f952472ab2151a44cf0e736b',
    'base_url': 'https://open.neis.go.kr/hub',
    'timeout': 10
}

# UI 설정
UI_CONFIG = {
    'window_title': '학교 급식 조회 프로그램',
    'window_width': 1000,
    'window_height': 700,
    'font_family': 'Arial',
    'font_size': 10
}

# 스타일시트
STYLESHEET = """
    QMainWindow {
        background-color: #f0f0f0;
    }
    QLabel {
        color: #333333;
    }
    QPushButton {
        background-color: #4CAF50;
        color: white;
        border: none;
        padding: 8px 15px;
        border-radius: 4px;
        font-weight: bold;
    }
    QPushButton:hover {
        background-color: #45a049;
    }
    QPushButton:pressed {
        background-color: #3d8b40;
    }
    QLineEdit, QComboBox, QDateEdit {
        padding: 8px;
        border: 1px solid #cccccc;
        border-radius: 4px;
        background-color: white;
    }
    QTableWidget {
        background-color: white;
        alternate-background-color: #f5f5f5;
        border: 1px solid #cccccc;
    }
    QHeaderView::section {
        background-color: #4CAF50;
        color: white;
        padding: 5px;
        border: none;
    }
"""
