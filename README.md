Smart Visitor & Parking Management System
A full-stack web application designed to modernize and streamline visitor and parking management for residential communities. This system replaces traditional manual logbooks with a secure, efficient, and user-friendly digital platform for residents, guards, and visitors.

✨ Key Features
This project is packed with features to provide a seamless experience for all users:

👤 Dual User Dashboards:

Resident Dashboard: Allows residents to manage their personal and guest parking, add visitors/deliveries, approve pending requests, and view their complete history with advanced filtering.

Guard Dashboard: Provides security personnel with a comprehensive overview of all entries, real-time parking status, and a QR code scanner for quick and secure check-ins/checkouts.

🅿️ Automated Parking Management:

QR Code-Based Access: Secure and unique QR codes are generated for approved guests and residents' vehicles, enabling quick and contactless entry and exit.

Live Parking Heatmap: Both residents and guards can view a real-time, color-coded grid of all parking spots to see availability at a glance.

Self-Service for Residents: Residents can manage their own vehicle details and use a permanent QR code for personal parking without needing to make a request each time.

🎨 Modern User Interface:

Light & Dark Mode: A sleek theme switcher allows users to choose their preferred interface.

Glassmorphism Design: The UI features a modern "frosted glass" effect with blurred, semi-transparent backgrounds for a premium look and feel.

Responsive Layout: The dashboards are fully responsive and work seamlessly on desktop, tablet, and mobile devices.

🛠️ Tech Stack
This project leverages a modern and powerful set of technologies:

Backend: Python, FastAPI, SQLAlchemy, Pydantic

Database: MySQL

Frontend: HTML5, JavaScript (ES6+), Tailwind CSS

Dependencies: Uvicorn (ASGI Server), python-dotenv, pymysql, python-qrcode

🚀 Getting Started
Follow these instructions to get a local copy of the project up and running for development and testing purposes.

Prerequisites
Python 3.10+

MySQL Server

An IDE or text editor (e.g., VS Code)

Installation
Clone the repository:

git clone <YOUR_REPOSITORY_LINK>
cd <repository_folder>

Create and activate a virtual environment:

# For Windows
python -m venv venv
.\venv\Scripts\activate

# For macOS/Linux
python3 -m venv venv
source venv/bin/activate

Install the required dependencies:

pip install -r requirements.txt

Set up the database:

Create a new database in your MySQL server.

Create a .env file in the root directory of the project.

Add your database connection URL to the .env file:

DATABASE_URL="mysql+pymysql://YOUR_USERNAME:YOUR_PASSWORD@localhost/your_database_name"

Run the application:
The application uses Uvicorn as its ASGI server. Run the following command from the project's root directory:

uvicorn app.main:app --reload

The --reload flag will automatically restart the server whenever you make changes to the code.

Usage
Backend API: The API will be running at http://127.0.0.1:8000. You can access the interactive API documentation (provided by Swagger UI) at http://127.0.0.1:8000/docs.

Frontend Dashboards:

Open the index.html file in your browser to access the Resident Dashboard.

Open the guard.html file to access the Guard Dashboard.

Note: For the best experience and to avoid potential CORS issues, it is recommended to view the HTML files using a local server extension, such as "Live Server" for VS Code.

📂 Project Structure
The project is organized into logical modules to maintain a clean and scalable codebase:

├── app/
│   ├── __init__.py
│   ├── crud.py         # Database CRUD (Create, Read, Update, Delete) functions
│   ├── database.py     # Database engine and session configuration
│   ├── main.py         # Main FastAPI application instance and configuration
│   ├── models.py       # SQLAlchemy database models
│   ├── schemas.py      # Pydantic data validation schemas
│   └── seed.py         # Script to seed initial data (e.g., parking spots)
├── routers/
│   ├── __init__.py
│   ├── residents.py    # API endpoints for residents
│   ├── visitors.py     # API endpoints for visitors
│   └── ...             # Other router files (guards, deliveries, etc.)
├── static/
│   ├── dark_theme.jpg  # Background image for dark mode
│   └── white.jpg       # Background image for light mode
├── .gitignore          # Specifies files and folders to be ignored by Git
└── README.md           # This file
