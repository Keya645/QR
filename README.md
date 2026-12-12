# QR Attendance Management System

\<p align="center">

**A Smart, Web-Based Attendance Management System**

Built with Python, Flask, SQLite, HTML, CSS and JavaScript.

\</p>

---

## Overview

**QR Attendance Management System** is a web-based application designed to simplify classroom attendance management using QR code-based check-ins.

The application provides an administrative dashboard where classes can be managed, attendance sessions can be organized, student check-ins can be tracked, and attendance records can be searched, filtered and exported.
Students can scan QR codes to mark attendance and view their personal attendance history

so,Both administrators and students have dedicated interfaces, enabling administrators to manage classes and attendance while students can independently scan QR codes and track their attendance records.

The goal is to make attendance management more organized, accessible and efficient through a simple web interface.

## Features

### 1. Admin Dashboard

- Centralized attendance management interface.
- Organized navigation between application modules.
- Easy access to class and attendance operations.

### 2. Class Management

- Create new classes.
- Edit existing class names.
- Activate or deactivate classes.
- Delete classes.
- View sessions associated with individual classes.

### 3. QR Code Attendance

- QR code-based attendance check-in.
- Dedicated QR scanning interface.
- Record attendance with timestamps.

### 4. Attendance Management

- View student attendance records.
- Filter attendance by class.
- Select attendance dates.
- Search for individual students.
- Reset search and filter criteria.
- Export attendance records in CSV format.

### 5. Attendance History

- Access previously recorded attendance information.
- View attendance history through a dedicated interface.

### 6. Database Integration

- SQLite database for persistent data storage.
- Organized storage of attendance-related records.
- Database-backed application operations.

## Screenshots
### Application Preview

<p align="center">
  <img src="./685860aa-9576-4f24-a2cf-cefab12944e8.jpg" width="85%" alt="QR Attendance Screenshot 1"/>
</p>

<p align="center">
  <img src="./7b024f73-215c-4b87-9958-130ae515d5f9.jpg" width="85%" alt="QR Attendance Screenshot 2"/>
</p>

<p align="center">
  <img src="./f322204e-1b96-4bff-8f66-70b2b6a8ae8a.jpg" width="85%" alt="QR Attendance Screenshot 3"/>
</p>

# QR Attendance System

A web-based QR Attendance System built using Flask.

##  Live Demo

[![Live Demo](https://img.shields.io/badge/Live-Demo-brightgreen?style=for-the-badge)](https://qr-attendance-gnns.onrender.com/)

**Live Website:** https://qr-attendance-gnns.onrender.com/


### Attendance Management

Search student records, filter attendance by class and date, and export attendance data.



### Class Management

Create, edit, activate, deactivate and manage classes and their sessions.


## Technology Stack

| Technology | Purpose                   |
| ---------- | ------------------------- |
| Python     | Backend programming       |
| Flask      | Web application framework |
| SQLite     | Database management       |
| HTML5      | Frontend structure        |
| CSS3       | Interface styling         |
| JavaScript | Frontend interactions     |
| QR Code    | Attendance check-in       |
| CSV        | Attendance data export    |

## Project Structure

```text
QRR/
│
├── app.py
├── requirements.txt
├── test_app.py
├── README.md
├── .gitignore
│
├── instance/
│   └── attendance.db
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
└── templates/
    ├── registration.html
    ├── scan.html
    └── sessions.html
```

## Getting Started

Follow these steps to run the project locally.

### Prerequisites

- Python 3.10 or later
- pip package manager
- Git

### 1. Clone the Repository

```bash
git clone [https://github.com/Keya645/QR.git]
```

### 2. Navigate to the Project Directory

```bash
cd QRR
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
python app.py
```

### 7. Open the Application

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## Future Improvements

- Student-specific login and authentication.
- Role-based access control.
- Attendance analytics and visual dashboards.
- PDF report generation.
- Enhanced QR code validation and security.
- Cloud-based database integration.
- Automated attendance notifications.

## Concepts Demonstrated

- Full-stack web application development.
- Python Flask backend development.
- Database integration and CRUD operations.
- QR code-based workflows.
- Search and filtering functionality.
- CSV data export.
- Application testing.

## Author

**Keya Sen**

B.Tech Computer Science and Engineering (AI & ML)

GitHub: [@Keya645](https://github.com/Keya645)

---

\<p align="center">
&#x20; If you find this project interesting, consider giving the repository a ⭐.
\</p>

git clone https://github.com/Keya645/QR.git
cd QR
