import sys
import requests
import json
import webbrowser
from datetime import datetime, timedelta

try:
    from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                                 QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                                 QMessageBox, QHeaderView, QAbstractItemView)
    from PyQt5.QtCore import Qt, QThread, pyqtSignal
    from PyQt5.QtGui import QFont
except ImportError as e:
    print(f"PyQt5 import error: {e}")
    print("Please install PyQt5: pip install PyQt5")
    sys.exit(1)

# NEIS API 설정
API_KEY = "3aeace82f952472ab2151a44cf0e736b"
NEIS_BASE_URL = "https://open.neis.go.kr/hub"

class SchoolInfoThread(QThread):
    """학교 정보를 조회하는 스레드"""
    finished = pyqtSignal(str, str)  # (school_name, office_code)
    error = pyqtSignal(str)
    
    def __init__(self, school_code):
        super().__init__()
        self.school_code = school_code
    
    def run(self):
        try:
            school_name, office_code = self.get_school_info(self.school_code)
            self.finished.emit(school_name, office_code)
        except Exception as e:
            self.error.emit(str(e))
    
    def get_school_info(self, school_code):
        """NEIS API에서 학교 정보 조회"""
        params = {
            'KEY': API_KEY,
            'Type': 'json',
            'SD_SCHUL_CODE': school_code
        }
        
        response = requests.get(f"{NEIS_BASE_URL}/schoolInfo", params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if 'schoolInfo' in data and len(data['schoolInfo']) > 1:
            school_list = data['schoolInfo'][1]
            if 'row' in school_list and len(school_list['row']) > 0:
                school = school_list['row'][0]
                school_name = school.get('SCHUL_NM', '')
                office_code = school.get('ATPT_OFCDC_SC_CODE', '')
                return school_name, office_code
        
        raise Exception("학교 정보를 찾을 수 없습니다.")

class MealSearchThread(QThread):
    """급식 정보를 조회하는 스레드"""
    finished = pyqtSignal(list)
    error = pyqtSignal(str)
    
    def __init__(self, school_code, office_code, start_date, end_date):
        super().__init__()
        self.school_code = school_code
        self.office_code = office_code
        self.start_date = start_date
        self.end_date = end_date
    
    def run(self):
        try:
            meals = self.get_meals(self.school_code, self.office_code, self.start_date, self.end_date)
            self.finished.emit(meals)
        except Exception as e:
            self.error.emit(str(e))
    
    def get_meals(self, school_code, office_code, start_date, end_date):
        """NEIS API에서 급식 정보 조회"""
        params = {
            'KEY': API_KEY,
            'Type': 'json',
            'MLSV_FROM_YMD': start_date.replace('-', ''),
            'MLSV_TO_YMD': end_date.replace('-', ''),
            'SD_SCHUL_CODE': school_code,
            'ATPT_OFCDC_SC_CODE': office_code
        }
        
        response = requests.get(f"{NEIS_BASE_URL}/mealServiceDietInfo", params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        meals = []
        
        if 'mealServiceDietInfo' in data and len(data['mealServiceDietInfo']) > 1:
            meal_list = data['mealServiceDietInfo'][1]
            if 'row' in meal_list:
                for meal in meal_list['row']:
                    meals.append({
                        'date': meal.get('MLSV_YMD', ''),
                        'menu': meal.get('DDISH_NM', '급식정보 없음'),
                    })
        
        return meals

class MealViewerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.meals_data = []
        self.office_code = None
        self.init_ui()
        self.meal_thread = None
        self.school_thread = None
    
    def init_ui(self):
        """UI 초기화"""
        self.setWindowTitle('학교 급식 조회 프로그램')
        self.setGeometry(100, 100, 1200, 750)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QLabel {
                color: #333333;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 5px 12px;
                border-radius: 3px;
                font-weight: bold;
                font-size: 10pt;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QLineEdit, QComboBox {
                padding: 6px;
                border: 1px solid #cccccc;
                border-radius: 3px;
                background-color: white;
                font-size: 10pt;
            }
            QTableWidget {
                background-color: white;
                border: 1px solid #cccccc;
                gridline-color: #e0e0e0;
            }
            QHeaderView::section {
                background-color: #c8e6c9;
                color: #333333;
                padding: 5px;
                border: 1px solid #b3d9b3;
                font-weight: bold;
            }
            QTableWidgetItem {
                padding: 5px;
            }
        """)
        
        # 중앙 위젯
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 메인 레이아웃
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        # === 학교 코드 입력 섹션 ===
        school_layout = QHBoxLayout()
        school_label = QLabel('학교 선택:')
        school_label.setFont(QFont('Arial', 9, QFont.Bold))
        school_label.setFixedWidth(70)
        self.school_input = QLineEdit()
        self.school_input.setPlaceholderText('학교 코드를 입력하세요')
        self.school_input.returnPressed.connect(self.load_meals)
        
        self.search_btn = QPushButton('조회')
        self.search_btn.setFixedWidth(60)
        self.search_btn.clicked.connect(self.load_meals)
        
        self.code_lookup_btn = QPushButton('학교코드 조회')
        self.code_lookup_btn.setFixedWidth(100)
        self.code_lookup_btn.clicked.connect(self.open_school_code_lookup)
        
        school_layout.addWidget(school_label)
        school_layout.addWidget(self.school_input)
        school_layout.addWidget(self.search_btn)
        school_layout.addWidget(self.code_lookup_btn)
        school_layout.addStretch()
        main_layout.addLayout(school_layout)
        
        # === 급식 정보 테이블 ===
        table_label = QLabel('날짜별 급식 메뉴')
        table_label.setFont(QFont('Arial', 10, QFont.Bold))
        main_layout.addWidget(table_label)
        
        self.meal_table = QTableWidget()
        self.meal_table.setColumnCount(2)
        self.meal_table.setHorizontalHeaderLabels(['날짜', '급식 메뉴'])
        self.meal_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.meal_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.meal_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.meal_table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.meal_table.setAlternatingRowColors(True)
        self.meal_table.setRowHeight(0, 40)
        main_layout.addWidget(self.meal_table)
        
        main_layout.addStretch()
    
    def open_school_code_lookup(self):
        """학교 코드 조회 링크 열기"""
        url = "https://open.neis.go.kr/portal/data/service/selectServicePage.do?page=1&rows=10&sortColumn=&sortDirection=&infId=OPEN17020190531110010104913&infSeq=1"
        webbrowser.open(url)
    
    def load_meals(self):
        """이번 주 급식 정보 로드"""
        school_code = self.school_input.text().strip()
        if not school_code:
            QMessageBox.warning(self, '경고', '학교 코드를 입력해주세요.')
            return
        
        # 조회 중 버튼 비활성화
        self.search_btn.setEnabled(False)
        self.search_btn.setText('조회 중...')
        
        # 학교 정보 조회 스레드 시작
        self.school_thread = SchoolInfoThread(school_code)
        self.school_thread.finished.connect(self.on_school_info_loaded)
        self.school_thread.error.connect(self.on_error)
        self.school_thread.start()
    
    def on_meals_loaded(self, meals):
        """급식 정보 로드 완료"""
        self.search_btn.setEnabled(True)
        self.search_btn.setText('조회')
        
        self.meals_data = meals
        
        # 테이블 업데이트
        self.meal_table.setRowCount(0)
        
        if not meals:
            QMessageBox.information(self, '조회 결과', '해당 학교의 급식 정보가 없습니다.')
            return
        
        for meal in meals:
            row = self.meal_table.rowCount()
            self.meal_table.insertRow(row)
            
            # 날짜 칼럼
            date_str = meal['date']
            if date_str:
                # YYYYMMDD 형식을 YYYY-MM-DD로 변환
                date_obj = datetime.strptime(date_str, '%Y%m%d')
                date_display = date_obj.strftime('%Y-%m-%d')
                day_name = ['월', '화', '수', '목', '금', '토', '일'][date_obj.weekday()]
                date_cell = QTableWidgetItem(f"{date_display}({day_name})")
            else:
                date_cell = QTableWidgetItem('')
            
            date_cell.setFont(QFont('Arial', 9))
            self.meal_table.setItem(row, 0, date_cell)
            
            # 메뉴 칼럼
            menu_text = meal['menu'].replace('<br/>', '\n')
            menu_cell = QTableWidgetItem(menu_text)
            menu_cell.setFont(QFont('Arial', 9))
            self.meal_table.setItem(row, 1, menu_cell)
            
            self.meal_table.setRowHeight(row, 50)
    
    def on_school_info_loaded(self, school_name, office_code):
        """학교 정보 로드 완료"""
        self.office_code = office_code
        
        # 이번 주 월요일부터 일요일까지
        today = datetime.now()
        start_of_week = today - timedelta(days=today.weekday())
        end_of_week = start_of_week + timedelta(days=6)
        
        start_date = start_of_week.strftime('%Y-%m-%d')
        end_date = end_of_week.strftime('%Y-%m-%d')
        
        school_code = self.school_input.text().strip()
        
        # 급식 정보 조회 스레드 시작
        self.meal_thread = MealSearchThread(school_code, office_code, start_date, end_date)
        self.meal_thread.finished.connect(self.on_meals_loaded)
        self.meal_thread.error.connect(self.on_error)
        self.meal_thread.start()
    
    def on_error(self, error_msg):
        """에러 처리"""
        self.search_btn.setEnabled(True)
        self.search_btn.setText('조회')
        
        QMessageBox.warning(self, '조회 실패', f'조회 중 오류가 발생했습니다:\n{error_msg}')
        
        # 테이블 초기화
        self.meal_table.setRowCount(0)
    
    def on_meal_error(self, error_msg):
        """급식 로드 에러"""
        self.search_btn.setEnabled(True)
        self.search_btn.setText('조회')
        
        QMessageBox.warning(self, '조회 실패', f'급식 정보를 불러올 수 없습니다:\n{error_msg}')
        
        # 테이블 초기화
        self.meal_table.setRowCount(0)

def main():
    app = QApplication(sys.argv)
    window = MealViewerApp()
    window.show()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
