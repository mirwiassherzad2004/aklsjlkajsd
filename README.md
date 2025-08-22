# Modular Penetration Testing Automation Platform

This is a web-based platform to automate and orchestrate penetration testing tools. It provides a modern GUI to manage and view security scans.

## Prerequisites

Before you begin, ensure you have the following installed on your system (designed for Parrot OS, but should work on other Debian-based systems):

- **Python 3**: The backend is written in Python.
  ```bash
  sudo apt-get update
  sudo apt-get install python3 python3-pip
  ```
- **pip**: The Python package installer.
- **sqlmap**: The SQL injection tool.
  ```bash
  sudo apt-get install sqlmap
  ```
- **git**: For cloning the repository.
  ```bash
  sudo apt-get install git
  ```

## Setup and Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd <repository-directory>
    ```

2.  **Install Python dependencies:**
    It's recommended to use a virtual environment.
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    ```

## Running the Application

To run the application, you need to start three separate services in three separate terminals:

1.  **Start the Redis Server:**
    Celery uses Redis as a message broker. Make sure your Redis server is running.
    ```bash
    redis-server
    ```

2.  **Start the Celery Worker:**
    The Celery worker will listen for tasks (like running `sqlmap`) and execute them in the background.
    ```bash
    celery -A tasks.celery_app worker --loglevel=info
    ```

3.  **Start the Flask Server:**
    ```bash
    python3 app.py
    ```

4.  **Access the web interface:**
    Open your web browser and navigate to `http://127.0.0.1:5000`.

## How to Use

1.  Enter a target URL in the input field.
2.  Select the "SQL Injection" checkbox.
3.  Click the "Start Scan" button.
4.  You will be redirected to the results page where you can view the output of the `sqlmap` scan.

## Notes

- This tool is for authorized security testing only.
- The `sqlmap` command is run with `--batch` and `--crawl=1`. The output is saved to the `results/` directory.
- Currently, only the SQL Injection scan is implemented. Other scan types are placeholders.
