import sys
import os
import requests
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QFileDialog, 
                             QTableWidget, QTableWidgetItem, QMessageBox, 
                             QTabWidget, QTextEdit, QGroupBox, QGridLayout,
                             QDialog, QLineEdit, QDialogButtonBox, QScrollArea,
                             QFrame)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QSettings
from PyQt5.QtGui import QFont
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import json
from datetime import datetime

API_BASE_URL = os.environ.get('API_BASE_URL', 'https://backend-project-anvh.onrender.com/api')


class LoginDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Login')
        self.setModal(True)
        self.setFixedSize(400, 250)
        
        layout = QVBoxLayout()
        
        title = QLabel('Chemical Equipment Visualizer')
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        subtitle = QLabel('Please login to continue')
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText('Username')
        layout.addWidget(QLabel('Username:'))
        layout.addWidget(self.username_input)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('Password')
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(QLabel('Password:'))
        layout.addWidget(self.password_input)
        
        self.error_label = QLabel('')
        self.error_label.setStyleSheet('color: red;')
        self.error_label.setWordWrap(True)
        layout.addWidget(self.error_label)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.setLayout(layout)
    
    def get_credentials(self):
        return self.username_input.text(), self.password_input.text()
    
    def set_error(self, message):
        self.error_label.setText(message)


class RegisterDialog(QDialog):
    """Registration dialog for new users"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Register')
        self.setModal(True)
        self.setFixedSize(400, 350)
        
        layout = QVBoxLayout()
        
        title = QLabel('Create New Account')
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText('Username')
        layout.addWidget(QLabel('Username:'))
        layout.addWidget(self.username_input)
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText('Email')
        layout.addWidget(QLabel('Email:'))
        layout.addWidget(self.email_input)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('Password (min 8 characters)')
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(QLabel('Password:'))
        layout.addWidget(self.password_input)
        
        self.password2_input = QLineEdit()
        self.password2_input.setPlaceholderText('Confirm Password')
        self.password2_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(QLabel('Confirm Password:'))
        layout.addWidget(self.password2_input)
        
        self.error_label = QLabel('')
        self.error_label.setStyleSheet('color: red;')
        self.error_label.setWordWrap(True)
        layout.addWidget(self.error_label)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.setLayout(layout)
    
    def get_data(self):
        return {
            'username': self.username_input.text(),
            'email': self.email_input.text(),
            'password': self.password_input.text(),
            'password2': self.password2_input.text(),
        }
    
    def set_error(self, message):
        self.error_label.setText(message)

class UploadThread(QThread):
    """Thread for handling file upload to avoid blocking UI"""
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, file_path, access_token):
        super().__init__()
        self.file_path = file_path
        self.access_token = access_token

    def run(self):
        try:
            headers = {}
            if self.access_token:
                headers['Authorization'] = f'Bearer {self.access_token}'
            
            with open(self.file_path, 'rb') as f:
                files = {'file': (os.path.basename(self.file_path), f, 'text/csv')}
                response = requests.post(
                    f'{API_BASE_URL}/upload/', 
                    files=files, 
                    headers=headers,
                    timeout=30  # Longer timeout for file uploads
                )
                
                if response.status_code == 201:
                    self.finished.emit(response.json())
                elif response.status_code == 401:
                    self.error.emit('Authentication expired. Please login again.')
                else:
                    try:
                        error_msg = response.json().get('error', f'Upload failed (Status: {response.status_code})')
                    except:
                        error_msg = f'Upload failed (Status: {response.status_code})'
                    self.error.emit(error_msg)
        except requests.exceptions.Timeout:
            self.error.emit('Upload timeout. Please check your internet connection and try again.')
        except requests.exceptions.ConnectionError:
            self.error.emit('Cannot connect to server. Please check your internet connection.')
        except Exception as e:
            self.error.emit(f'Upload error: {str(e)}')


class ChartWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.figure = Figure(figsize=(10, 6))
        self.canvas = FigureCanvas(self.figure)
        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        self.setLayout(layout)

    def plot_flowrate(self, data):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        
        equipment_names = [item['Equipment Name'] for item in data]
        flowrates = [item['Flowrate'] for item in data]
        
        ax.bar(range(len(equipment_names)), flowrates, color='#667eea')
        ax.set_xlabel('Equipment')
        ax.set_ylabel('Flowrate (L/min)')
        ax.set_title('Equipment Flowrate Analysis')
        ax.set_xticks(range(len(equipment_names)))
        ax.set_xticklabels(equipment_names, rotation=45, ha='right')
        self.figure.tight_layout()
        self.canvas.draw()

    def plot_pressure_temperature(self, data):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        
        equipment_names = [item['Equipment Name'] for item in data]
        pressures = [item['Pressure'] for item in data]
        temperatures = [item['Temperature'] for item in data]
        
        ax2 = ax.twinx()
        
        line1 = ax.plot(range(len(equipment_names)), pressures, 'r-o', label='Pressure (bar)', linewidth=2)
        line2 = ax2.plot(range(len(equipment_names)), temperatures, 'b-s', label='Temperature (°C)', linewidth=2)
        
        ax.set_xlabel('Equipment')
        ax.set_ylabel('Pressure (bar)', color='r')
        ax2.set_ylabel('Temperature (°C)', color='b')
        ax.set_title('Pressure and Temperature Trends')
        ax.set_xticks(range(len(equipment_names)))
        ax.set_xticklabels(equipment_names, rotation=45, ha='right')
        ax.tick_params(axis='y', labelcolor='r')
        ax2.tick_params(axis='y', labelcolor='b')
        
        # Combine legends
        lines = line1 + line2
        labels = [l.get_label() for l in lines]
        ax.legend(lines, labels, loc='upper left')
        
        self.figure.tight_layout()
        self.canvas.draw()

    def plot_type_distribution(self, type_distribution):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        
        types = list(type_distribution.keys())
        counts = list(type_distribution.values())
        colors_list = ['#ff6384', '#36a2eb', '#ffce56', '#4bc0c0', '#9966ff', '#ff9f40']
        
        ax.pie(counts, labels=types, autopct='%1.1f%%', startangle=90, colors=colors_list[:len(types)])
        ax.set_title('Equipment Type Distribution')
        self.figure.tight_layout()
        self.canvas.draw()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_data = None
        self.history = []
        self.access_token = None
        self.refresh_token = None
        self.user = None
        self.settings = QSettings('ChemicalEquipment', 'Visualizer')
        self.init_ui()
        
        # Try to load saved tokens
        self.load_tokens()
        
        # Update user display after loading tokens
        self.update_user_display()
        
        # Show login if not authenticated
        if not self.access_token:
            self.show_login()
        else:
            self.load_history()
    
    def init_ui(self):
        self.setWindowTitle('Chemical Equipment Parameter Visualizer - Desktop App')
        self.setGeometry(100, 100, 1200, 800)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # Header
        header = QLabel('Chemical Equipment Parameter Visualizer')
        header_font = QFont()
        header_font.setPointSize(16)
        header_font.setBold(True)
        header.setFont(header_font)
        header.setAlignment(Qt.AlignCenter)
        header.setStyleSheet("padding: 10px; background-color: #667eea; color: white;")
        main_layout.addWidget(header)

        # User info bar with logout button
        user_bar = QWidget()
        user_bar.setStyleSheet("padding: 8px; background-color: #f0f0f0; border-bottom: 1px solid #ddd;")
        user_bar_layout = QHBoxLayout()
        user_bar_layout.setContentsMargins(10, 5, 10, 5)
        
        self.user_label = QLabel('Not logged in')
        self.user_label.setStyleSheet("font-weight: bold; color: #333;")
        logout_btn = QPushButton('Logout')
        logout_btn.setStyleSheet("padding: 5px 15px; background-color: #dc3545; color: white; border: none; border-radius: 3px;")
        logout_btn.clicked.connect(self.handle_logout)
        
        user_bar_layout.addWidget(QLabel('Current User:'))
        user_bar_layout.addWidget(self.user_label)
        user_bar_layout.addStretch()
        user_bar_layout.addWidget(logout_btn)
        user_bar.setLayout(user_bar_layout)
        main_layout.addWidget(user_bar)
        
        # Update user label
        self.update_user_display()

        # Tab widget
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        # Upload Tab
        upload_tab = QWidget()
        upload_layout = QVBoxLayout()
        upload_tab.setLayout(upload_layout)

        # File selection
        file_group = QGroupBox("Upload CSV File")
        file_layout = QVBoxLayout()
        
        self.file_label = QLabel('No file selected')
        file_layout.addWidget(self.file_label)
        
        file_buttons = QHBoxLayout()
        self.select_file_btn = QPushButton('Select CSV File')
        self.select_file_btn.clicked.connect(self.select_file)
        self.upload_btn = QPushButton('Upload File')
        self.upload_btn.clicked.connect(self.upload_file)
        self.upload_btn.setEnabled(False)
        file_buttons.addWidget(self.select_file_btn)
        file_buttons.addWidget(self.upload_btn)
        file_layout.addLayout(file_buttons)
        
        file_group.setLayout(file_layout)
        upload_layout.addWidget(file_group)

        # Status
        self.status_label = QLabel('Ready')
        self.status_label.setStyleSheet("padding: 5px; background-color: #f0f0f0;")
        upload_layout.addWidget(self.status_label)

        self.tabs.addTab(upload_tab, "Upload")

        # Data View Tab
        data_tab = QWidget()
        data_layout = QVBoxLayout()
        data_tab.setLayout(data_layout)

        # Summary
        summary_group = QGroupBox("Summary Statistics")
        summary_layout = QGridLayout()
        self.summary_labels = {
            'total': QLabel('Total: -'),
            'avg_flowrate': QLabel('Avg Flowrate: -'),
            'avg_pressure': QLabel('Avg Pressure: -'),
            'avg_temperature': QLabel('Avg Temperature: -')
        }
        summary_layout.addWidget(self.summary_labels['total'], 0, 0)
        summary_layout.addWidget(self.summary_labels['avg_flowrate'], 0, 1)
        summary_layout.addWidget(self.summary_labels['avg_pressure'], 1, 0)
        summary_layout.addWidget(self.summary_labels['avg_temperature'], 1, 1)
        summary_group.setLayout(summary_layout)
        data_layout.addWidget(summary_group)

        # Table
        self.table = QTableWidget()
        data_layout.addWidget(self.table)

        self.tabs.addTab(data_tab, "Data")

        # Charts Tab
        charts_tab = QWidget()
        charts_layout = QVBoxLayout()
        charts_tab.setLayout(charts_layout)

        chart_buttons = QHBoxLayout()
        self.flowrate_chart_btn = QPushButton('Show Flowrate Chart')
        self.flowrate_chart_btn.clicked.connect(self.show_flowrate_chart)
        self.pressure_temp_chart_btn = QPushButton('Show Pressure/Temperature Chart')
        self.pressure_temp_chart_btn.clicked.connect(self.show_pressure_temp_chart)
        self.type_chart_btn = QPushButton('Show Type Distribution')
        self.type_chart_btn.clicked.connect(self.show_type_chart)
        
        chart_buttons.addWidget(self.flowrate_chart_btn)
        chart_buttons.addWidget(self.pressure_temp_chart_btn)
        chart_buttons.addWidget(self.type_chart_btn)
        charts_layout.addLayout(chart_buttons)

        self.chart_widget = ChartWidget()
        charts_layout.addWidget(self.chart_widget)

        self.tabs.addTab(charts_tab, "Charts")

        # History Tab
        history_tab = QWidget()
        history_layout = QVBoxLayout()
        history_tab.setLayout(history_layout)

        # Title
        history_title = QLabel("Upload History (Last 5 Datasets)")
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setBold(True)
        history_title.setFont(title_font)
        history_layout.addWidget(history_title)

        # Scroll area for history items
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: 1px solid #ddd; background-color: #f9f9f9; }")
        
        self.history_container = QWidget()
        self.history_container_layout = QVBoxLayout()
        self.history_container_layout.setContentsMargins(10, 10, 10, 10)
        self.history_container_layout.setSpacing(10)
        self.history_container.setLayout(self.history_container_layout)
        
        scroll_area.setWidget(self.history_container)
        history_layout.addWidget(scroll_area)

        # Refresh button
        refresh_btn = QPushButton('Refresh History')
        refresh_btn.setStyleSheet("padding: 8px; background-color: #667eea; color: white; border: none; border-radius: 4px;")
        refresh_btn.clicked.connect(self.load_history)
        history_layout.addWidget(refresh_btn)

        self.tabs.addTab(history_tab, "History")

        self.selected_file = None    

    def load_tokens(self):
        """Load saved tokens from settings"""
        self.access_token = self.settings.value('access_token', None)
        self.refresh_token = self.settings.value('refresh_token', None)
        user_str = self.settings.value('user', None)
        if user_str:
            try:
                self.user = json.loads(user_str)
            except:
                self.user = None
        # Update user display after loading tokens
        if hasattr(self, 'user_label'):
            self.update_user_display()

    def save_tokens(self):
        """Save tokens to settings"""
        self.settings.setValue('access_token', self.access_token)
        self.settings.setValue('refresh_token', self.refresh_token)
        if self.user:
            self.settings.setValue('user', json.dumps(self.user))

    def get_auth_headers(self):
        """Get authentication headers for API requests"""
        headers = {'Content-Type': 'application/json'}
        if self.access_token:
            headers['Authorization'] = f'Bearer {self.access_token}'
        return headers

    def refresh_access_token(self):
        """Refresh the access token using refresh token"""
        if not self.refresh_token:
            return False
        
        try:
            response = requests.post(
                f'{API_BASE_URL}/auth/refresh/',
                json={'refresh': self.refresh_token},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                self.access_token = data['access']
                self.save_tokens()
                return True
        except requests.exceptions.RequestException as e:
            print(f"Token refresh error: {e}")
        return False

    def show_login(self):
        """Show login dialog"""
        dialog = LoginDialog(self)
        register_btn = QPushButton('Register')
        register_btn.clicked.connect(lambda: (dialog.reject(), self.show_register()))
        dialog.layout().insertWidget(-1, register_btn)
        
        if dialog.exec_() == QDialog.Accepted:
            username, password = dialog.get_credentials()
            if username and password:
                self.authenticate(username, password, dialog)
        else:
            # User cancelled, close app or show message
            QMessageBox.information(self, 'Login Required', 'You must login to use this application.')
            sys.exit(0)

    def show_register(self):
        """Show registration dialog"""
        dialog = RegisterDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            if all([data['username'], data['email'], data['password'], data['password2']]):
                if data['password'] != data['password2']:
                    dialog.set_error('Passwords do not match')
                    self.show_register()
                    return
                if len(data['password']) < 8:
                    dialog.set_error('Password must be at least 8 characters')
                    self.show_register()
                    return
                
                try:
                    response = requests.post(
                        f'{API_BASE_URL}/auth/register/',
                        json=data,
                        timeout=10
                    )
                    if response.status_code == 201:
                        result = response.json()
                        # Don't auto-login after registration
                        # Just show success message and ask user to login
                        QMessageBox.information(
                            self, 
                            'Registration Successful', 
                            f'Account created successfully!\n\nUsername: {result["user"]["username"]}\n\nPlease login to continue.'
                        )
                        # Close registration dialog and show login
                        dialog.close()
                        self.show_login()
                    else:
                        try:
                            error = response.json().get('error', 'Registration failed')
                        except:
                            error = f'Registration failed (Status: {response.status_code})'
                        dialog.set_error(error)
                        self.show_register()
                except requests.exceptions.Timeout:
                    dialog.set_error('Connection timeout. Please check your internet connection.')
                    self.show_register()
                except requests.exceptions.ConnectionError:
                    dialog.set_error('Cannot connect to server. Please check your internet connection and try again.')
                    self.show_register()
                except Exception as e:
                    dialog.set_error(f'Error: {str(e)}')
                    self.show_register()
            else:
                dialog.set_error('Please fill in all fields')
                self.show_register()


    def authenticate(self, username, password, dialog=None):
        try:
            response = requests.post(
                f'{API_BASE_URL}/auth/login/',
                json={'username': username, 'password': password},
                timeout=10
            )
            if response.status_code == 200:
                result = response.json()
                self.access_token = result['tokens']['access']
                self.refresh_token = result['tokens']['refresh']
                self.user = result['user']
                self.save_tokens()
                self.update_user_display()  # Update user display after login
                self.load_history()
                if dialog:
                    dialog.accept()  # Close login dialog
            else:
                try:
                    error = response.json().get('error', 'Login failed')
                except:
                    error = f'Login failed (Status: {response.status_code})'
                if dialog:
                    dialog.set_error(error)
                else:
                    QMessageBox.warning(self, 'Login Failed', error)
                    self.show_login()
        except requests.exceptions.Timeout:
            error_msg = 'Connection timeout. Please check your internet connection.'
            if dialog:
                dialog.set_error(error_msg)
            else:
                QMessageBox.warning(self, 'Error', error_msg)
                self.show_login()
        except requests.exceptions.ConnectionError:
            error_msg = 'Cannot connect to server. Please check your internet connection and try again.'
            if dialog:
                dialog.set_error(error_msg)
            else:
                QMessageBox.warning(self, 'Error', error_msg)
                self.show_login()
        except Exception as e:
            error_msg = f'Error: {str(e)}'
            if dialog:
                dialog.set_error(error_msg)
            else:
                QMessageBox.warning(self, 'Error', error_msg)
                self.show_login()

    def update_user_display(self):
        if self.user:
            username = self.user.get('username', 'Unknown')
            email = self.user.get('email', '')
            if email:
                self.user_label.setText(f'{username} ({email})')
            else:
                self.user_label.setText(username)
        else:
            self.user_label.setText('Not logged in')

    def handle_logout(self):
        reply = QMessageBox.question(
            self, 'Logout', 'Are you sure you want to logout?',
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            try:
                if self.refresh_token:
                    requests.post(
                        f'{API_BASE_URL}/auth/logout/',
                        json={'refresh': self.refresh_token},
                        headers=self.get_auth_headers(),
                        timeout=5
                    )
            except:
                pass
            finally:
                self.access_token = None
                self.refresh_token = None
                self.user = None
                self.settings.remove('access_token')
                self.settings.remove('refresh_token')
                self.settings.remove('user')
                self.current_data = None
                self.history = []
                self.update_user_display()  # Update user display after logout
                self.show_login()


    def select_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, 'Select CSV File', '', 'CSV Files (*.csv)'
        )
        if file_path:
            self.selected_file = file_path
            self.file_label.setText(f'Selected: {os.path.basename(file_path)}')
            self.upload_btn.setEnabled(True)

    def upload_file(self):
        if not self.selected_file:
            QMessageBox.warning(self, 'Warning', 'Please select a file first')
            return
        
        if not self.access_token:
            QMessageBox.warning(self, 'Authentication Required', 'Please login first')
            self.show_login()
            return

        self.status_label.setText('Uploading...')
        self.upload_btn.setEnabled(False)
        self.select_file_btn.setEnabled(False)

        self.upload_thread = UploadThread(self.selected_file, self.access_token)
        self.upload_thread.finished.connect(self.on_upload_success)
        self.upload_thread.error.connect(self.on_upload_error)
        self.upload_thread.start()

    def on_upload_success(self, data):
        self.current_data = data
        self.status_label.setText(f'Successfully uploaded: {data["filename"]}')
        self.upload_btn.setEnabled(True)
        self.select_file_btn.setEnabled(True)
        self.file_label.setText('No file selected')
        self.selected_file = None
        
        # Update UI with new data
        self.update_data_view()
        self.load_history()

    def on_upload_error(self, error_msg):
        self.status_label.setText(f'Error: {error_msg}')
        self.upload_btn.setEnabled(True)
        self.select_file_btn.setEnabled(True)
        QMessageBox.critical(self, 'Upload Error', error_msg)

    def update_data_view(self):
        if not self.current_data:
            return

        data = self.current_data.get('data', [])
        summary = self.current_data.get('summary', {})

        # Update summary
        self.summary_labels['total'].setText(f'Total: {summary.get("total_count", 0)}')
        self.summary_labels['avg_flowrate'].setText(f'Avg Flowrate: {summary.get("avg_flowrate", 0)} L/min')
        self.summary_labels['avg_pressure'].setText(f'Avg Pressure: {summary.get("avg_pressure", 0)} bar')
        self.summary_labels['avg_temperature'].setText(f'Avg Temperature: {summary.get("avg_temperature", 0)} °C')

        # Update table
        if data:
            self.table.setRowCount(len(data))
            self.table.setColumnCount(5)
            self.table.setHorizontalHeaderLabels(['Equipment Name', 'Type', 'Flowrate', 'Pressure', 'Temperature'])

            for row, item in enumerate(data):
                self.table.setItem(row, 0, QTableWidgetItem(str(item.get('Equipment Name', ''))))
                self.table.setItem(row, 1, QTableWidgetItem(str(item.get('Type', ''))))
                self.table.setItem(row, 2, QTableWidgetItem(str(item.get('Flowrate', ''))))
                self.table.setItem(row, 3, QTableWidgetItem(str(item.get('Pressure', ''))))
                self.table.setItem(row, 4, QTableWidgetItem(str(item.get('Temperature', ''))))

            self.table.resizeColumnsToContents()

    def show_flowrate_chart(self):
        if not self.current_data or not self.current_data.get('data'):
            QMessageBox.warning(self, 'Warning', 'No data available. Please upload a file first.')
            return
        self.chart_widget.plot_flowrate(self.current_data['data'])

    def show_pressure_temp_chart(self):
        if not self.current_data or not self.current_data.get('data'):
            QMessageBox.warning(self, 'Warning', 'No data available. Please upload a file first.')
            return
        self.chart_widget.plot_pressure_temperature(self.current_data['data'])

    def show_type_chart(self):
        if not self.current_data or not self.current_data.get('summary'):
            QMessageBox.warning(self, 'Warning', 'No data available. Please upload a file first.')
            return
        type_dist = self.current_data['summary'].get('type_distribution', {})
        if not type_dist:
            QMessageBox.warning(self, 'Warning', 'No type distribution data available.')
            return
        self.chart_widget.plot_type_distribution(type_dist)

    def generate_pdf_report(self, dataset_id=None):
        # If dataset_id is provided, use it; otherwise use current_data
        if dataset_id is None:
            if not self.current_data:
                QMessageBox.warning(self, 'Warning', 'No data available. Please upload a file first.')
                return
            dataset_id = self.current_data.get('id')
            if not dataset_id:
                QMessageBox.warning(self, 'Warning', 'Dataset ID not found.')
                return

        if not self.access_token:
            QMessageBox.warning(self, 'Authentication Required', 'Please login first')
            self.show_login()
            return

        try:
            headers = self.get_auth_headers()
            url = f'{API_BASE_URL}/report/{dataset_id}/'
            response = requests.get(url, headers=headers, timeout=30)
            
            if response.status_code == 401:
                if self.refresh_access_token():
                    headers = self.get_auth_headers()
                    response = requests.get(url, headers=headers, timeout=30)
                else:
                    QMessageBox.warning(self, 'Session Expired', 'Please login again')
                    self.show_login()
                    return
            
            if response.status_code == 200:
                # Save PDF file
                save_path, _ = QFileDialog.getSaveFileName(
                    self, 'Save PDF Report', f'equipment_report_{dataset_id}.pdf', 'PDF Files (*.pdf)'
                )
                if save_path:
                    with open(save_path, 'wb') as f:
                        f.write(response.content)
                    QMessageBox.information(self, 'Success', f'PDF report saved to:\n{save_path}')
            else:
                QMessageBox.critical(self, 'Error', 'Failed to generate PDF report')
        except requests.exceptions.Timeout:
            QMessageBox.critical(self, 'Error', 'Request timeout. Please check your internet connection.')
        except requests.exceptions.ConnectionError:
            QMessageBox.critical(self, 'Error', 'Cannot connect to server. Please check your internet connection.')
        except Exception as e:
            QMessageBox.critical(self, 'Error', f'Error generating PDF: {str(e)}')

    def generate_pdf_report_from_history(self, dataset_id):
        self.generate_pdf_report(dataset_id)

    def create_history_item(self, dataset):
        item_frame = QFrame()
        item_frame.setFrameShape(QFrame.StyledPanel)
        item_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 10px;
            }
            QFrame:hover {
                background-color: #f7fafc;
                border-color: #667eea;
            }
        """)
        
        layout = QHBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Info section
        info_layout = QVBoxLayout()
        info_layout.setSpacing(5)
        
        filename_label = QLabel(f"<b>{dataset['filename']}</b>")
        filename_label.setStyleSheet("font-size: 12pt; color: #2d3748;")
        info_layout.addWidget(filename_label)
        
        uploaded_at = datetime.fromisoformat(dataset['uploaded_at'].replace('Z', '+00:00'))
        date_label = QLabel(f"Uploaded: {uploaded_at.strftime('%Y-%m-%d %H:%M:%S')}")
        date_label.setStyleSheet("color: #718096; font-size: 9pt;")
        info_layout.addWidget(date_label)
        
        stats_label = QLabel(
            f"Total Equipment: {dataset['total_count']} | "
            f"Avg Flowrate: {dataset['avg_flowrate']:.2f} L/min | "
            f"Avg Pressure: {dataset['avg_pressure']:.2f} bar | "
            f"Avg Temperature: {dataset['avg_temperature']:.2f} °C"
        )
        stats_label.setStyleSheet("color: #4a5568; font-size: 9pt;")
        info_layout.addWidget(stats_label)
        
        layout.addLayout(info_layout)
        layout.addStretch()
        
        # Action buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        view_btn = QPushButton('View')
        view_btn.setStyleSheet("""
            QPushButton {
                padding: 6px 15px;
                background-color: #667eea;
                color: white;
                border: none;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5568d3;
            }
        """)
        view_btn.clicked.connect(lambda checked, ds_id=dataset['id']: self.load_dataset(ds_id))
        button_layout.addWidget(view_btn)
        
        pdf_btn = QPushButton('PDF Report')
        pdf_btn.setStyleSheet("""
            QPushButton {
                padding: 6px 15px;
                background-color: #48bb78;
                color: white;
                border: none;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #38a169;
            }
        """)
        pdf_btn.clicked.connect(lambda checked, ds_id=dataset['id']: self.generate_pdf_report_from_history(ds_id))
        button_layout.addWidget(pdf_btn)
        
        layout.addLayout(button_layout)
        item_frame.setLayout(layout)
        
        return item_frame
    
    def load_history(self):
        if not self.access_token:
            return
        
        try:
            headers = self.get_auth_headers()
            response = requests.get(f'{API_BASE_URL}/history/', headers=headers, timeout=10)
            
            if response.status_code == 401:
                # Token expired, try to refresh
                if self.refresh_access_token():
                    headers = self.get_auth_headers()
                    response = requests.get(f'{API_BASE_URL}/history/', headers=headers, timeout=10)
                else:
                    # Clear history container and show error
                    self.clear_history_display()
                    error_label = QLabel("Session expired. Please login again.")
                    error_label.setStyleSheet("color: red; padding: 10px;")
                    self.history_container_layout.addWidget(error_label)
                    self.show_login()
                    return
            
            if response.status_code == 200:
                self.history = response.json()
                self.clear_history_display()
                
                if not self.history:
                    no_data_label = QLabel("No upload history available.")
                    no_data_label.setStyleSheet("color: #718096; padding: 20px; font-size: 11pt;")
                    no_data_label.setAlignment(Qt.AlignCenter)
                    self.history_container_layout.addWidget(no_data_label)
                else:
                    for dataset in self.history:
                        history_item = self.create_history_item(dataset)
                        self.history_container_layout.addWidget(history_item)
                
                # Add stretch at the end
                self.history_container_layout.addStretch()
            else:
                self.clear_history_display()
                error_label = QLabel("Failed to load history")
                error_label.setStyleSheet("color: red; padding: 10px;")
                self.history_container_layout.addWidget(error_label)
        except requests.exceptions.Timeout:
            self.clear_history_display()
            error_label = QLabel("Request timeout. Please check your internet connection.")
            error_label.setStyleSheet("color: red; padding: 10px;")
            self.history_container_layout.addWidget(error_label)
        except requests.exceptions.ConnectionError:
            self.clear_history_display()
            error_label = QLabel("Cannot connect to server. Please check your internet connection.")
            error_label.setStyleSheet("color: red; padding: 10px;")
            self.history_container_layout.addWidget(error_label)
        except Exception as e:
            self.clear_history_display()
            error_label = QLabel(f"Error loading history: {str(e)}")
            error_label.setStyleSheet("color: red; padding: 10px;")
            self.history_container_layout.addWidget(error_label)

    def clear_history_display(self):
        while self.history_container_layout.count():
            child = self.history_container_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

    def load_dataset(self, dataset_id):
        if not self.access_token:
            QMessageBox.warning(self, 'Authentication Required', 'Please login first')
            self.show_login()
            return
        
        try:
            headers = self.get_auth_headers()
            response = requests.get(f'{API_BASE_URL}/dataset/{dataset_id}/', headers=headers, timeout=10)
            
            if response.status_code == 401:
                if self.refresh_access_token():
                    headers = self.get_auth_headers()
                    response = requests.get(f'{API_BASE_URL}/dataset/{dataset_id}/', headers=headers, timeout=10)
                else:
                    QMessageBox.warning(self, 'Session Expired', 'Please login again')
                    self.show_login()
                    return
            
            if response.status_code == 200:
                self.current_data = response.json()
                self.update_data_view()
                # Switch to Data tab to show the loaded data
                if hasattr(self, 'tabs'):
                    self.tabs.setCurrentIndex(1)  # Data tab is index 1
                QMessageBox.information(self, 'Success', 'Dataset loaded successfully!')
            else:
                QMessageBox.critical(self, 'Error', 'Failed to load dataset')
        except requests.exceptions.Timeout:
            QMessageBox.critical(self, 'Error', 'Request timeout. Please check your internet connection.')
        except requests.exceptions.ConnectionError:
            QMessageBox.critical(self, 'Error', 'Cannot connect to server. Please check your internet connection.')
        except Exception as e:
            QMessageBox.critical(self, 'Error', f'Error loading dataset: {str(e)}')

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()