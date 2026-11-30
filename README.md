# What's in My Fridge? (WIMF)

## Project Overview

What's in My Fridge (WIMF) is a Python-based grocery inventory management application developed for CISS 4321 - Advanced Programming at Our Lady of the Lake University.

The application allows users to manage household grocery inventory, track quantities, identify low-stock items, and generate shopping lists and inventory reports.

WIMF provides two user interfaces:

- Command-Line Interface (CLI) - Original terminal-based application.
- Graphical User Interface (GUI) - Desktop application with interactive inventory management and reporting.

Both interfaces use the same MySQL database and shared inventory management functionality.


## Features

- Add grocery items
- View grocery inventory
- Edit existing grocery items
- Delete grocery items
- Track grocery quantities
- Generate location-based inventory reports
- Generate low-stock reports
- Generate shopping lists
- Store grocery information in a MySQL database
- Barcode lookup using the Open Food Facts API
- Interactive graphical inventory dashboard
- Automatic low-stock highlighting
- Real-time inventory statistics
- CSV export for inventory and reports
- Shopping list cost calculations
- Windows launchers for both CLI and GUI applications
- Input validation and confirmation dialogs

## Technologies Used

- Python
- MySQL
- SQLModel
- SQLAlchemy
- PyMySQL
- Pydantic
- FastAPI
- Requests
- Git and GitHub
- Tkinter (Graphical User Interface)
- Open Food Facts API

## Prerequisites

Before running the application, install the following:

- Python 3.14.7 (development environment version)
- MySQL Community Server
- MySQL Workbench (recommended)
- Git
- PyCharm or another Python IDE (optional)

## Installation and Setup

### 1. Clone the Repository

Open PowerShell or a terminal and run:

```powershell
git clone https://github.com/MayaGaylor-creator/WIMF_Project.git
cd WIMF_Project
git checkout gui-development
```

### 2. Create a Virtual Environment

```powershell
python -m venv .venv
```

### 3. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

For Windows Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

### 4. Install Required Dependencies

```powershell
python -m pip install -r requirements.txt
```

Verify that the dependencies are installed correctly:

```powershell
python -m pip check
```

Expected output:

```text
No broken requirements found.
```

## MySQL Database Setup

### 1. Connect to MySQL

Open MySQL Workbench and connect to your local MySQL server using your MySQL credentials.

The application uses the following default connection settings:

| Setting | Value |
|---------|-------|
| Host | localhost |
| Port | 3306 |
| Database | WIMF |
| Default username | root |

### 2. Create the Database

Execute the following SQL statement:

```sql
CREATE DATABASE IF NOT EXISTS WIMF;
```

Select the database:

```sql
USE WIMF;
```

### 3. Create the GroceryItem Table

Execute the following SQL statement:

```sql
CREATE TABLE IF NOT EXISTS GroceryItem (
    GroceryItem_id INT AUTO_INCREMENT PRIMARY KEY,
    GroceryItem_name VARCHAR(75) NOT NULL,
    GroceryItem_desc VARCHAR(125),
    GroceryItem_price DECIMAL(10,2) NOT NULL,
    GroceryItem_quantity INT NOT NULL,
    GroceryItem_warning INT NOT NULL,
    GroceryItem_max INT NOT NULL,
    GroceryItem_location VARCHAR(10) NOT NULL,
    GroceryItem_stores VARCHAR(255),
    GroceryItem_size VARCHAR(50)
);
```

### 4. Verify the Table

```sql
DESCRIBE WIMF.GroceryItem;
```

Confirm that the GroceryItem table exists and that GroceryItem_name has a maximum length of 75 characters.

### Existing Database Upgrade

If upgrading from an earlier version of WIMF that used a 25-character grocery item name, execute:

```sql
ALTER TABLE WIMF.GroceryItem
MODIFY COLUMN GroceryItem_name VARCHAR(75) NOT NULL;
```

## Running the Application

WIMF can be launched using either the original terminal interface or the graphical desktop interface.

| Interface | Windows Launcher | Terminal Command |
|-----------|------------------|------------------|
| Command-Line Interface | WIMF.bat | `python main.py` |
| Graphical User Interface | WIMF_GUI.bat | `python -m wimf.gui` |

Both Windows launchers automatically use the project's Python virtual environment.

### Graphical User Interface (GUI)

To launch the graphical application, double-click `WIMF_GUI.bat` in Windows File Explorer.

Alternatively, run the following command from the project directory with the virtual environment activated:

```powershell
python -m wimf.gui
```

Enter your MySQL username and password in the login window and select **Connect to Database**.

The graphical dashboard provides:

- Total number of grocery products
- Number of low-stock items
- Total inventory value
- Interactive inventory table
- Add, edit, and delete grocery items
- Barcode lookup
- Inventory refresh and CSV export
- Location-based inventory reports
- Low-stock reports
- Shopping list creation and cost estimation

Items at or below their low-stock warning threshold are highlighted in red.

### Barcode Lookup

The application uses the Open Food Facts API to retrieve available grocery product information from a numeric barcode.

An internet connection is required for barcode lookup. If product information is unavailable or incomplete, users can enter the remaining information manually.

### Shopping List

The graphical shopping list allows users to select grocery products, enter planned purchase quantities, and calculate estimated purchase costs.

The application prevents duplicate entries and warns users when a planned purchase would exceed the maximum inventory quantity.

Creating a shopping list does not modify existing inventory quantities in the MySQL database.

Shopping lists are temporary until exported to CSV.

### Generated Reports

| Report | Output File |
|--------|-------------|
| Complete Inventory | inventory.csv |
| Refrigerator Inventory | Reports/InventoryFridge.csv |
| Freezer Inventory | Reports/InventoryFreezer.csv |
| Pantry Inventory | Reports/InventoryPantry.csv |
| Low-Stock Report | Reports/LowStock.csv |
| Shopping List | Reports/ShoppingList.csv |

The graphical application allows users to view reports on screen and export them to CSV files.

Exporting a report replaces the previous CSV file with the same name.

### Command-Line Interface (CLI)

Ensure that the MySQL server is running and the Python virtual environment is activated.

From the project directory, execute:

```powershell
python main.py
```

When prompted, enter your MySQL username and password.

```text
--- WIMF Database Setup ---
MySQL username [root]:
MySQL password:
```

Press Enter to accept root as the default username or enter another authorized MySQL username.

The password will not be displayed while typing.

Database credentials are entered at runtime and should not be stored in the source code or committed to GitHub.

## Main Menu

```text
====================================
       WHAT'S IN MY FRIDGE?
====================================

--- MAIN MENU ---

1. Add grocery item
2. View grocery items
3. Edit grocery item
4. Delete grocery item
5. Generate reports
0. Exit
```

Enter the number corresponding to the desired operation.

## Reports Menu

```text
====================================
          REPORTS MENU
====================================

1. Generate location inventory reports
2. Generate low-stock report
3. Generate shopping list
0. Return to main menu
```

## Project Structure

```text
WIMF_Project/
|
|-- wimf/
|   |-- __init__.py
|   |-- api.py
|   |-- config.py
|   |-- database.py
|   |-- fetch.py
|   |-- functions.py
|   |-- gui.py
|   |-- menu.py
|   |-- models.py
|   |-- reports.py
|   |-- schemas.py
|   |-- storage.py
|   |-- validate.py
|
|-- .gitignore
|-- main.py
|-- README.md
|-- requirements.txt
|-- WIMF.bat
|-- WIMF_GUI.bat
```

## Troubleshooting

### Missing Python Dependencies

If a ModuleNotFoundError occurs, activate the virtual environment and reinstall the required dependencies:

```powershell
python -m pip install -r requirements.txt
```

### MySQL Connection Error

Verify that:

- The MySQL server is running.
- The username and password are correct.
- MySQL is listening on port 3306.
- The WIMF database exists.
- The MySQL user has the necessary database permissions.

### Missing GroceryItem Table

Complete the MySQL database setup instructions and verify that the GroceryItem table exists.

### PowerShell Virtual Environment Activation Error

If PowerShell prevents the activation script from running, execute:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

Then activate the virtual environment again.

This change applies only to the current PowerShell session.

## Version Control

The following local and generated files are excluded from Git tracking:

- Python virtual environments
- Python cache files
- PyCharm configuration files
- Environment and credential files
- Windows system files
- Log files
- Generated inventory CSV file (inventory.csv)
- Generated reports directory (Reports/)

Each user should create their own virtual environment and configure their local MySQL database.

## Project Contributors

- Maya Gaylor
- Jose Hernandez

## Academic Information

- University: Our Lady of the Lake University
- Course: CISS 4321 - Advanced Programming
- Semester: Fall 2026
- Project: What's in My Fridge? (WIMF)
