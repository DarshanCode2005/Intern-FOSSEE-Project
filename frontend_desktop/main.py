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