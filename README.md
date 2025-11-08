# Chemical Equipment Parameter Visualizer

A hybrid web and desktop application for visualizing and analyzing chemical equipment data from CSV files.

Website link: https://frontend-project-pi-ten.vercel.app/

## Project Structure

```
Intern Screening Project/
├── backend/                 # Django backend API
│   ├── chemical_equipment_project/
│   ├── equipment/
│   ├── manage.py
│   └── requirements.txt
├── frontend_web/            # React web frontend
│   ├── public/
│   ├── src/
│   └── package.json
├── frontend_desktop/        # PyQt5 desktop frontend
│   ├── main.py
│   └── requirements.txt
├── sample_data/             # Sample CSV files
│   └── __sample_equipment_data.csv
└── README.md
```

## Features

- **CSV Upload**: Upload CSV files containing chemical equipment data
- **Data Analysis**: Automatic calculation of summary statistics (averages, totals, type distribution)
- **Visualizations**: Interactive charts using Chart.js (Web) and Matplotlib (Desktop)
- **History Management**: Stores and displays last 5 uploaded datasets
- **PDF Report Generation**: Generate detailed PDF reports for any dataset
- **JWT Authentication**: REST API with JWT-based authentication (register, login, logout, token refresh)

## Tech Stack

### Backend
- Django 4.2.7
- Django REST Framework
- Django REST Framework Simple JWT (authentication)
- Pandas (data processing)
- ReportLab (PDF generation)
- SQLite (database)

### Web Frontend
- React 18.2.0
- Chart.js 4.4.0
- Axios (HTTP client)

### Desktop Frontend
- PyQt5 5.15.10
- Matplotlib 3.8.2
- Requests (HTTP client)

## Setup Instructions

### Prerequisites
- Python 3.8 or higher
- Node.js 14 or higher
- pip (Python package manager)
- npm (Node package manager)

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
```

3. Activate the virtual environment:
   - Windows:
   ```bash
   venv\Scripts\activate
   ```
   - Linux/Mac:
   ```bash
   source venv/bin/activate
   ```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Run migrations:
```bash
python manage.py migrate
```

6. Create a superuser (optional, for admin access):
```bash
python manage.py createsuperuser
```

7. Start the Django server:
```bash
python manage.py runserver
```

The backend API will be available at `http://localhost:8000`

### Web Frontend Setup

1. Navigate to the frontend_web directory:
```bash
cd frontend_web
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

The web application will be available at `http://localhost:3000`

### Desktop Frontend Setup

1. Navigate to the frontend_desktop directory:
```bash
cd frontend_desktop
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
```

3. Activate the virtual environment:
   - Windows:
   ```bash
   venv\Scripts\activate
   ```
   - Linux/Mac:
   ```bash
   source venv/bin/activate
   ```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Run the desktop application:
```bash
python main.py
```

**Note**: Make sure the Django backend is running before starting the desktop application.

## Usage

### Web Application

1. Open your browser and navigate to `http://localhost:3000`
2. Click "Choose CSV File" to select a CSV file
3. Click "Upload File" to upload and process the data
4. View the data table, summary statistics, and charts
5. Access upload history and generate PDF reports

### Desktop Application

1. Start the desktop application
2. Go to the "Upload" tab
3. Click "Select CSV File" to choose a CSV file
4. Click "Upload File" to upload and process the data
5. Navigate through tabs to view data, charts, and history
6. Generate PDF reports from the Charts tab

### CSV File Format

The CSV file should have the following columns:
- Equipment Name
- Type
- Flowrate
- Pressure
- Temperature

Example:
```csv
Equipment Name,Type,Flowrate,Pressure,Temperature
Pump-1,Pump,120,5.2,110
Compressor-1,Compressor,95,8.4,95
```

## API Endpoints

The API uses JWT (JSON Web Token) authentication. Most endpoints require authentication via the `Authorization: Bearer <access_token>` header.

### Authentication Endpoints

#### Register User
- **Endpoint**: `POST /api/auth/register/`
- **Authentication**: Not required
- **Request Body**:
  ```json
  {
    "username": "string",
    "email": "string",
    "password": "string",
    "password2": "string"
  }
  ```
- **Response** (201 Created):
  ```json
  {
    "message": "User registered successfully",
    "user": {
      "id": 1,
      "username": "string",
      "email": "string"
    },
    "tokens": {
      "refresh": "string",
      "access": "string"
    }
  }
  ```
- **Validation**: 
  - Username and email must be unique
  - Password must be at least 8 characters
  - Passwords must match

#### Login
- **Endpoint**: `POST /api/auth/login/`
- **Authentication**: Not required
- **Request Body**:
  ```json
  {
    "username": "string",
    "password": "string"
  }
  ```
- **Response** (200 OK):
  ```json
  {
    "message": "Login successful",
    "user": {
      "id": 1,
      "username": "string",
      "email": "string"
    },
    "tokens": {
      "refresh": "string",
      "access": "string"
    }
  }
  ```

#### Logout
- **Endpoint**: `POST /api/auth/logout/`
- **Authentication**: Required
- **Request Body**:
  ```json
  {
    "refresh": "string"
  }
  ```
- **Response** (200 OK):
  ```json
  {
    "message": "Logout successful"
  }
  ```

#### Refresh Token
- **Endpoint**: `POST /api/auth/refresh/`
- **Authentication**: Not required
- **Request Body**:
  ```json
  {
    "refresh": "string"
  }
  ```
- **Response** (200 OK):
  ```json
  {
    "access": "string"
  }
  ```

#### Get User Profile
- **Endpoint**: `GET /api/auth/profile/`
- **Authentication**: Required
- **Response** (200 OK):
  ```json
  {
    "id": 1,
    "username": "string",
    "email": "string",
    "is_active": true,
    "date_joined": "2024-01-01T00:00:00Z"
  }
  ```

### Equipment Endpoints

All equipment endpoints require authentication. Include the access token in the request header:
```
Authorization: Bearer <access_token>
```

#### Upload CSV File
- **Endpoint**: `POST /api/upload/`
- **Authentication**: Required
- **Content-Type**: `multipart/form-data`
- **Request**: Form data with `file` field containing CSV file
- **Response** (201 Created):
  ```json
  {
    "id": 1,
    "filename": "equipment_data.csv",
    "uploaded_at": "2024-01-01T00:00:00Z",
    "summary": {
      "total_count": 10,
      "avg_flowrate": 105.5,
      "avg_pressure": 6.8,
      "avg_temperature": 102.5,
      "type_distribution": {
        "Pump": 5,
        "Compressor": 5
      }
    },
    "data": [
      {
        "Equipment Name": "Pump-1",
        "Type": "Pump",
        "Flowrate": 120,
        "Pressure": 5.2,
        "Temperature": 110
      }
    ]
  }
  ```
- **Error Responses**:
  - 400: Invalid file type, missing columns, or processing error
  - 401: Authentication required

#### Get Summary Statistics
- **Endpoint**: `GET /api/summary/<dataset_id>/`
- **Authentication**: Required
- **Response** (200 OK):
  ```json
  {
    "id": 1,
    "filename": "equipment_data.csv",
    "uploaded_at": "2024-01-01T00:00:00Z",
    "total_count": 10,
    "avg_flowrate": 105.5,
    "avg_pressure": 6.8,
    "avg_temperature": 102.5,
    "type_distribution": {
      "Pump": 5,
      "Compressor": 5
    }
  }
  ```
- **Error Responses**:
  - 404: Dataset not found or access denied
  - 401: Authentication required

#### Get Upload History
- **Endpoint**: `GET /api/history/`
- **Authentication**: Required
- **Response** (200 OK): Array of dataset objects (last 5)
  ```json
  [
    {
      "id": 1,
      "filename": "equipment_data.csv",
      "uploaded_at": "2024-01-01T00:00:00Z",
      "total_count": 10,
      "avg_flowrate": 105.5,
      "avg_pressure": 6.8,
      "avg_temperature": 102.5,
      "type_distribution": {
        "Pump": 5,
        "Compressor": 5
      }
    }
  ]
  ```
- **Note**: Returns only datasets belonging to the authenticated user

#### Get Dataset Data
- **Endpoint**: `GET /api/dataset/<dataset_id>/`
- **Authentication**: Required
- **Response** (200 OK):
  ```json
  {
    "id": 1,
    "filename": "equipment_data.csv",
    "uploaded_at": "2024-01-01T00:00:00Z",
    "summary": {
      "total_count": 10,
      "avg_flowrate": 105.5,
      "avg_pressure": 6.8,
      "avg_temperature": 102.5,
      "type_distribution": {
        "Pump": 5,
        "Compressor": 5
      }
    },
    "data": [
      {
        "Equipment Name": "Pump-1",
        "Type": "Pump",
        "Flowrate": 120,
        "Pressure": 5.2,
        "Temperature": 110
      }
    ]
  }
  ```
- **Error Responses**:
  - 404: Dataset not found or access denied
  - 401: Authentication required

#### Generate PDF Report
- **Endpoint**: `GET /api/report/<dataset_id>/`
- **Authentication**: Required
- **Response** (200 OK): PDF file download
  - Content-Type: `application/pdf`
  - Filename: `equipment_report_<dataset_id>.pdf`
- **Error Responses**:
  - 404: Dataset not found or access denied
  - 401: Authentication required

## Sample Data

A sample CSV file is provided in the `sample_data/` directory: `__sample_equipment_data.csv`

## Development

### Backend Development
- Django admin panel: `http://localhost:8000/admin/`
- API root: `http://localhost:8000/api/`

### Frontend Development
- Web app runs on port 3000
- Hot reload enabled for React development

## Troubleshooting

### Backend Issues
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check if port 8000 is available
- Verify database migrations: `python manage.py migrate`

### Web Frontend Issues
- Clear node_modules and reinstall: `rm -rf node_modules && npm install`
- Check if port 3000 is available
- Ensure backend is running on port 8000

### Desktop Frontend Issues
- Ensure PyQt5 is properly installed
- Verify backend is running and accessible
- Check Python version compatibility (Python 3.8+)

## License

This project is created for intern screening purposes.

## Author

Developed as part of the Intern Screening Project

