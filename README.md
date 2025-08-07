# meix

**meix** is a Python-based desktop application that provides an easy-to-use graphical interface for connecting to remote servers over SSH, executing shell commands, and transferring files via SFTP.  
It is designed for developers, sysadmins, and anyone who regularly manages Linux/Unix servers.

---

## Features

- **SSH Connection:** Securely connect to remote servers using SSH.
- **Interactive Terminal:** Run shell commands and view output directly in the GUI.
- **File Transfer:** Upload and download files between your computer and remote servers with a simple UI.
- **Multi-threaded UI:** The interface stays responsive, even during long-running tasks.
- **User-friendly:** Clean, modern interface built with Tkinter.

---

## Screenshots

*Coming soon!*

---

## Requirements

- Python 3.7+
- [paramiko](https://pypi.org/project/paramiko/)
- [pillow](https://pypi.org/project/Pillow/)
- **Tkinter** (comes with Python on Windows/macOS, use `sudo apt install python3-tk` on Linux)

---

## Installation

1. **Clone the repository:**
    ```bash
    git clone https://github.com/yourusername/meix.git
    cd meix
    ```

2. **Create and activate a virtual environment (recommended):**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3. **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4. **(Linux only) Install Tkinter if you don’t have it:**
    ```bash
    sudo apt install python3-tk
    ```

---

## Usage

Run the application from the project root:

```bash
python -m meix.main
