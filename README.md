# 📚 Library Management System

A comprehensive library management system built with Python and MySQL for managing books, borrowers, and library operations efficiently.

## 📑 Table of Contents

- [Project Description](#-project-description)
- [Project Details](#-project-details)
- [Tech Stack](#-tech-stack)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Database Setup](#database-setup)
  - [Frontend Setup](#frontend-setup)
  - [Running the Application](#running-the-application)
- [Project Structure](#-project-structure)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [Contact](#-contact)
- [License](#-license)

---

## 📖 Project Description

The Library Management System is a desktop application designed to streamline library operations. It provides an intuitive Tkinter-based graphical interface for managing books, tracking borrowers, and handling book lending/return processes. Built with Python and a robust MySQL backend, the system ensures reliable data management and real-time status updates for all library resources.

## 📋 Project Details

### ✨ Key Features

- **Book Management**: Add, update, delete, and search books with comprehensive metadata
- **Borrower Management**: Track borrowers and their borrowed books efficiently
- **Borrow/Return System**: Manage book lending and returns with automated date tracking
- **Real-time Status**: Monitor book availability and borrowing status in real-time
- **Database Integration**: Robust MySQL backend for reliable and secure data storage
- **User-friendly Interface**: Intuitive Tkinter-based windowed application for easy navigation
- **Search Functionality**: Quick search and filter options for books and borrowers
- **Data Persistence**: All library data is safely stored and retrievable

### 🎯 Use Cases

- **Public Libraries**: Manage large book collections and multiple borrowers
- **School Libraries**: Track student borrowing and book availability
- **Personal Collections**: Organize private book libraries
- **Small Institutions**: Efficient library management without complex systems

## 🛠️ Tech Stack

### Backend
- **Language**: Python 3.7+
- **Database**: MySQL 8.0+
- **Database Connector**: mysql-connector-python

### Frontend
- **GUI Framework**: Tkinter (Python's standard GUI library)
- **Interface**: Desktop application with windowed interface
- **Configuration**: Python scripts for database setup and management

### Tools & Technologies
- **Version Control**: Git
- **Database Management**: MySQL Server
- **Package Manager**: pip

## 🚀 Getting Started

### Prerequisites

Before you begin, ensure you have the following installed:

- **Operating System**: Windows 7 or later
- **MySQL Server**: Version 8.0 or later
- **Python**: Version 3.7 or higher (for running setup scripts)
- **Visual C++ Redistributable**: Will be prompted if needed

### Database Setup

1. **Install MySQL Server**
   
   If not already installed:
   - Download MySQL Server from: https://dev.mysql.com/downloads/mysql/
   - Follow the installation wizard
   - **Important**: Note down the root password you set during installation

2. **Create the Database**
   
   Open MySQL Command Line Client or MySQL Workbench:
   ```sql
   -- Log in with your root password
   mysql -u root -p
   
   -- Create the library database
   CREATE DATABASE library_db;
   ```

3. **Initialize Database Schema**
   
   The database schema will be automatically initialized when you run the setup script.

### Frontend Setup

> **Note:** The Tkinter GUI application source code is available in [frontend/main.py](frontend/main.py). You can run it directly or use the compiled executable in the `lib app/` folder.

1. **Install Python Dependencies**
   
   Navigate to the project directory and install required packages:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Database Connection**
   
   Open [frontend/database_config.py](frontend/database_config.py) and update the database credentials:
   ```python
   DB_CONFIG = {
       'user': 'root',           # Your MySQL username
       'password': 'your_password',  # Your MySQL password
       'port': 3306,            # MySQL port (default: 3306)
       'database': 'library_db' # Database name
   }
   ```

3. **Initialize Database Tables**
   
   Run the SQL initialization script:
   ```bash
   cd frontend
   python run_sql.py
   ```
   
   This will:
   - Create necessary tables (books, borrowers, etc.)
   - Insert sample data for testing
   - Set up the database schema

### Running the Application

**Option 1: Run from Compiled Executable**

1. Navigate to the lib app folder and double-click `library_management_v2.exe` or run from command line:
   ```bash
   cd "lib app"
   library_management_v2.exe
   ```

**Option 2: Run from Source Code**

1. Navigate to the frontend folder and run the Python script:
   ```bash
   cd frontend
   python main.py
   ```

2. **First-Time Setup**
   
   On first launch, the application will:
   - Connect to the MySQL database
   - Verify the schema
   - Load existing data (if any)

3. **Start Managing Your Library**
   
   You're all set! Start adding books and managing your library.

## 📁 Project Structure

```
Library-Management-Distribution/
├── frontend/               # Frontend & Configuration scripts
│   ├── main.py            # Main Tkinter GUI application (source code)
│   ├── database_config.py # Database connection settings
│   └── run_sql.py         # Database initialization script
├── lib app/               # Application executable
│   └── library_management_v2.exe # Compiled application with Tkinter interface
├── initialize_database.sql # Database schema and sample data
├── requirements.txt       # Python dependencies
├── .gitattributes        # Git LFS configuration
└── README.md             # Project documentation
```

## 🔧 Troubleshooting

### Common Issues and Solutions

#### MySQL Connection Failed
- **Check MySQL Service**: Ensure MySQL Server is running
  ```bash
  # Windows: Check service status
  net start MySQL80
  ```
- **Verify Credentials**: Check database credentials in [frontend/database_config.py](frontend/database_config.py)
- **Database Exists**: Verify database 'library_db' exists
  ```sql
  SHOW DATABASES;
  ```

#### Permission Errors
- Ensure you have necessary permissions in MySQL
- Try running the application as administrator
- Grant proper privileges to your MySQL user:
  ```sql
  GRANT ALL PRIVILEGES ON library_db.* TO 'root'@'localhost';
  FLUSH PRIVILEGES;
  ```

#### Missing Dependencies
- Install required packages: `pip install -r requirements.txt`
- Ensure Visual C++ Redistributable is installed
- Update pip to the latest version: `pip install --upgrade pip`

#### Database Not Found
- Run the initialization script: `python frontend/run_sql.py`
- Check if the database exists in MySQL
- Review the SQL file: [initialize_database.sql](initialize_database.sql)

#### Application Won't Start
- Check [library_app.log](library_app.log) for error messages
- Ensure all prerequisites are installed
- Try running the executable as administrator

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

### How to Contribute

1. **Fork the Repository**
   ```bash
   git clone https://github.com/Abinesh2418/Library-Management-System.git
   ```

2. **Create a Feature Branch**
   ```bash
   git checkout -b feature/YourFeatureName
   ```

3. **Make Your Changes**
   - Write clean, documented code
   - Follow existing code style and conventions
   - Test your changes thoroughly

4. **Commit Your Changes**
   ```bash
   git add .
   git commit -m "Add: Your detailed commit message"
   ```

5. **Push to Your Fork**
   ```bash
   git push origin feature/YourFeatureName
   ```

6. **Open a Pull Request**
   - Provide a clear description of changes
   - Reference any related issues
   - Wait for review and feedback

### Contribution Guidelines

- **Code Quality**: Write clean, readable, and maintainable code
- **Documentation**: Update README and code comments as needed
- **Testing**: Test your changes before submitting
- **Commit Messages**: Use clear and descriptive commit messages
- **Issue First**: For major changes, open an issue first to discuss

### Areas for Contribution

- 🐛 Bug fixes and error handling
- ✨ New features and enhancements
- 📝 Documentation improvements
- 🎨 UI/UX improvements
- 🧪 Test coverage
- 🌐 Internationalization support

1. **MySQL Connection Failed**
   - Ensure MySQL Server is running
   - Check database credentials in `database_config.py`
   - Verify database 'library_db' exists

2. **Permission Errors**
   - Make sure you have necessary permissions in MySQL
   - Run the application as administrator if needed

3. **Missing Dependencies**
   - Install required packages: `pip install -r requirements.txt`
   - Ensure Visual C++ Redistributable is installed

4. **Database Not Found**
   - Run `python run_sql.py` to initialize the database
   - Check if the database exists: `SHOW DATABASES;` in MySQL

## 🛠️ Technologies Used

- **Backend**: Python, MySQL
- **Database**: MySQL 8.0+
- **Database Connector**: mysql-connector-python

## 📬 Contact

For any queries or suggestions, feel free to reach out:

- 📧 **Email:** abineshbalasubramaniyam@gmail.com
- 💼 **LinkedIn:** [linkedin.com/in/abinesh-b-1b14a1290/](https://linkedin.com/in/abinesh-b-1b14a1290/)
- 🐙 **GitHub:** [github.com/Abinesh2418](https://github.com/Abinesh2418)

## 📄 License

This project is open source and available for educational purposes.