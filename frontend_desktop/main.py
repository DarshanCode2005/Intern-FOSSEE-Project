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