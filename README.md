# Intelligent Parking System - KPRCAS Vahan Portal

## About the Project

The **Intelligent Parking System** is a web-based vehicle management portal built for **KPR College of Arts and Science (KPRCAS)**. It solves a real-world campus problem: verifying and managing the vehicles that enter college premises every day.

In many colleges, hundreds of students bring two-wheelers and four-wheelers to campus. Security staff at the gate need a quick way to verify whether a vehicle is registered, whether the student has a valid license, and whether the vehicle's RC and insurance documents are up to date. Without a system, this is a manual, time-consuming, and error-prone process.

This project digitizes that entire workflow. Each registered vehicle gets a **unique QR code** containing the vehicle number, student details, and document verification status. These QR codes are printed and placed on the vehicle's windshield. When a vehicle arrives at the gate, security can scan the QR code to instantly see all the details - no manual register lookup needed.

The system is managed through a **secure admin panel** where college administrators can:

- View a full list of registered vehicles with their verification status
- Search for any vehicle instantly by registration number
- Generate and download individual QR codes for specific vehicles
- Bulk-upload a CSV file containing hundreds of vehicle records and generate all QR codes at once as a downloadable ZIP file

### How It Works

1. **Admin Login** - Only authorized college administrators can access the system through a secure login page backed by MongoDB.

2. **Vehicle Database** - All vehicle records are stored in a structured CSV format with details like vehicle number, student name, roll number, batch, department, and the status of three key documents: driving license, RC (Registration Certificate), and insurance.

3. **QR Code Generation** - The system generates QR codes that encode all the vehicle and student details along with verification status. These QR codes can be downloaded individually or in bulk.

4. **Bulk Upload** - Administrators can upload a CSV file with multiple vehicle records and the system will automatically generate QR codes for every vehicle in the file, packaging them into a single ZIP download.

5. **Gate Verification** - The generated QR codes are printed and stuck on vehicle windshields. Security staff scan them at the gate to instantly verify the vehicle's authenticity and document status.

### Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3 / Flask |
| Database | MongoDB (admin credentials) |
| Data Source | CSV files (vehicle records) |
| QR Generation | qrcode library + Pillow |
| Frontend | Jinja2 templates with embedded CSS |
| Deployment | Gunicorn + Docker |

## Getting Started

### Option 1: Docker (Recommended)

Docker runs both the Flask application and MongoDB together, so you don't need to install anything besides Docker itself.

```bash
# Clone the repository
git clone <repo-url>
cd Intelligent-Parking-System-main

# Create your environment configuration
cp .env.example .env

# Edit .env and set a secure SECRET_KEY and ADMIN_PASSWORD
# On Windows: notepad .env
# On Linux/Mac: nano .env

# Build and start everything
docker-compose up --build

# The app is now running at http://localhost:5000
# Login with: admin / admin123 (change these in .env)
```

To stop the system:
```bash
docker-compose down
```

To stop and also delete the database data:
```bash
docker-compose down -v
```

### Option 2: Manual Setup

Use this if you prefer to run things without Docker.

#### Prerequisites

- Python 3.9 or higher installed
- MongoDB installed and running on `localhost:27017`
  - Windows: Install from [mongodb.com](https://www.mongodb.com/try/download/community) and start the MongoDB service
  - Linux: `sudo systemctl start mongod`
  - Mac: `brew services start mongodb-community`

#### Installation

```bash
# Navigate to the project directory
cd Intelligent-Parking-System-main

# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install all dependencies
pip install -r requirements.txt

# Create your environment configuration
cp .env.example .env
# Edit .env with your preferred settings

# Start the application
python web/app.py
```

The application will be available at `http://localhost:5000`.

### Default Login Credentials

| Field | Value |
|-------|-------|
| URL | http://localhost:5000/login |
| Username | `admin` |
| Password | `admin123` |

> **Important:** Change the default credentials before deploying to production. Set `ADMIN_USERNAME` and `ADMIN_PASSWORD` in your `.env` file.

## CSV Data Format

The system reads vehicle data from CSV files. Each row represents one registered vehicle. The CSV must include the following columns:

```csv
Vehicle_Number,Student_Name,Roll_No,Batch,Owner_Name,Department,Licence_Verified,RC_Verified,Insurance_Verified,Document_Link
TN01AB1234,ABHINAV S,22COIT01,2022-2025,ABHINAV S,B. Com IT,Yes,Yes,Yes,https://drive.google.com/...
```

| Column | Required | Description | Example |
|--------|----------|-------------|---------|
| Vehicle_Number | Yes | Vehicle registration number | TN01AB1234 |
| Student_Name | Yes | Full name of the student | ABHINAV S |
| Roll_No | Yes | College roll number | 22COIT01 |
| Batch | Yes | Academic batch year | 2022-2025 |
| Owner_Name | Yes | Name of the vehicle owner | ABHINAV S |
| Department | Yes | Student's department | B. Com IT |
| Licence_Verified | Yes | Is the driving license verified? | Yes / No |
| RC_Verified | Yes | Is the RC document verified? | Yes / No |
| Insurance_Verified | Yes | Is the insurance verified? | Yes / No |
| Document_Link | No | URL to uploaded documents | https://drive.google.com/... |

A sample data file is included at `data/vehicle_data.csv` with 59 vehicle records that you can use for testing.

## Features in Detail

### Admin Dashboard
The landing page after login provides quick access to the vehicle list and CSV upload functionality with a clean, card-based interface.

### Vehicle List and Search
The main vehicle list shows all registered vehicles in a table with their full details including verification status. You can search any vehicle instantly by typing its registration number in the search bar. Each row has a "Download QR" button to get that vehicle's QR code.

### Individual QR Code Generation
Click "Download QR" on any vehicle to generate and download its QR code. The QR code encodes the vehicle number, student name, roll number, batch, owner name, department, and all three verification statuses. The QR code is cached after first generation for faster subsequent downloads.

### Bulk QR Code Upload
Upload a CSV file with multiple vehicle records and the system will:
1. Read all records from the CSV
2. Generate a QR code for each vehicle
3. Package all QR codes into a single ZIP file
4. Download the ZIP file containing all QR code images

## Environment Variables

All configuration is managed through environment variables. Copy `.env.example` to `.env` and modify as needed.

| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | `change-me-in-production` | Secret key for Flask session encryption. Use a long random string in production. |
| `MONGO_URI` | `mongodb://localhost:27017/` | MongoDB connection string. Use `mongodb://mongodb:27017/` in Docker. |
| `MONGO_DB` | `vehicle_qr` | Name of the MongoDB database. |
| `ADMIN_USERNAME` | `admin` | Default admin login username. |
| `ADMIN_PASSWORD` | `admin123` | Default admin login password. |

## Project Structure

```
Intelligent-Parking-System-main/
│
├── data/
│   ├── vehicle_data.csv          # Vehicle records (59 sample entries)
│   └── sampleerror.csv           # Empty placeholder for error cases
│
├── scripts/
│   └── generate_qr.py           # Standalone script to batch-generate QR codes from CSV
│
├── static/
│   └── images/
│       ├── College_Logo.jpg      # College logo
│       ├── College_Logo.png      # College logo (PNG)
│       └── kprcas-2048x912.jpg   # Background image for login page
│
├── web/
│   ├── app.py                    # Main Flask application (all routes and logic)
│   ├── qr_codes/                 # Generated QR codes stored here (auto-created)
│   └── templates/
│       ├── login.html            # Admin login page
│       ├── dashboard.html        # Post-login dashboard with navigation
│       ├── index.html            # Vehicle list table with search
│       └── upload.html           # CSV upload page for bulk QR generation
│
├── wsgi.py                       # WSGI entry point for Gunicorn deployment
├── Dockerfile                    # Docker image definition
├── docker-compose.yml            # Docker Compose config (Flask + MongoDB)
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variable template
└── .gitignore                    # Git ignore rules
```

## Standalone QR Generator

The project also includes a standalone script at `scripts/generate_qr.py` that can generate QR codes without running the web application. This is useful for offline batch processing.

```bash
# From the project root
python scripts/generate_qr.py
```

QR codes will be saved to a `qrcodes/` folder in the project root.

## Deployment Notes

- **Never use the Flask development server in production.** Use Gunicorn as configured in the Dockerfile.
- **Change all default credentials** before deploying to a public server.
- **Use a strong SECRET_KEY** - generate one with: `python -c "import secrets; print(secrets.token_hex(32))"`
- **Back up your MongoDB** data regularly if running in production.
- **The QR codes folder** (`web/qr_codes/`) should have sufficient disk space as it stores all generated QR images.
