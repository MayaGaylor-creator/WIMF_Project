from getpass import getpass

# MySQL connection settings
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_DB = "WIMF"

# Optional credentials supplied by the GUI
_gui_credentials = None


def set_database_credentials(username: str, password: str):
    """Store GUI database credentials for the current session."""

    global _gui_credentials
    _gui_credentials = (username, password)


def get_database_credentials():
    """Retrieve GUI credentials or prompt for terminal credentials."""

    if _gui_credentials is not None:
        return _gui_credentials

    print("\n--- WIMF Database Setup ---")

    username = input("MySQL username [root]: ").strip() or "root"
    password = getpass("MySQL password: ")

    return username, password