from flask import Flask, request, render_template, send_file, redirect, session, url_for, flash
from flask_wtf import CSRFProtect
from pymongo import MongoClient
import pandas as pd
import qrcode
import os
import zipfile
from dotenv import load_dotenv
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
CSV_PATH = os.path.join(DATA_DIR, "vehicle_data.csv")

load_dotenv(os.path.join(BASE_DIR, ".env"))

app = Flask(
    __name__,
    static_folder=os.path.join(BASE_DIR, "static"),
    template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates"),
)
app.secret_key = os.environ.get("SECRET_KEY", "change-me-in-production")
csrf = CSRFProtect(app)

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
client = MongoClient(MONGO_URI)
db = client[os.environ.get("MONGO_DB", "vehicle_qr")]
admin_credentials = db["admin_credentials"]

ADMIN_USER = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASS = os.environ.get("ADMIN_PASSWORD", "admin123")

if not admin_credentials.find_one({"username": ADMIN_USER}):
    admin_credentials.insert_one({
        "username": ADMIN_USER,
        "password": generate_password_hash(ADMIN_PASS),
    })


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or not password:
            flash("Username and password are required", "error")
        else:
            admin = admin_credentials.find_one({"username": username})
            if admin and check_password_hash(admin["password"], password):
                session["admin_logged_in"] = True
                return redirect(url_for("dashboard"))
            else:
                flash("Invalid username or password", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("admin_logged_in", None)
    return redirect(url_for("login"))


@app.route("/dashboard")
@admin_required
def dashboard():
    return render_template("dashboard.html")


qr_code_folder = os.path.join(BASE_DIR, "web", "qr_codes")
os.makedirs(qr_code_folder, exist_ok=True)

ALLOWED_EXTENSIONS = {"csv"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def load_vehicle_data(csv_file=None):
    path = csv_file if csv_file else CSV_PATH
    return pd.read_csv(path)


@app.route("/")
@admin_required
def index():
    vehicles = load_vehicle_data().to_dict(orient="records")
    return render_template("index.html", vehicles=vehicles)


@app.route("/search", methods=["GET"])
@admin_required
def search():
    query = request.args.get("q", "").strip()
    data = load_vehicle_data()
    if query:
        filtered_data = data[data["Vehicle_Number"].str.contains(query, case=False, na=False)]
    else:
        filtered_data = data
    return render_template("index.html", vehicles=filtered_data.to_dict(orient="records"))


@app.route("/generate_qr/<vehicle_number>")
@admin_required
def generate_qr(vehicle_number):
    data = load_vehicle_data()
    vehicle = data[data["Vehicle_Number"] == vehicle_number].to_dict(orient="records")
    if not vehicle:
        return "Vehicle not found", 404

    vehicle = vehicle[0]
    qr_data = (
        f"Vehicle Number: {vehicle['Vehicle_Number']}\n"
        f"Student Name: {vehicle['Student_Name']}\n"
        f"Roll No: {vehicle['Roll_No']}\n"
        f"Batch: {vehicle['Batch']}\n"
        f"Owner Name: {vehicle['Owner_Name']}\n"
        f"Department: {vehicle['Department']}\n"
        f"Licence Verified: {vehicle['Licence_Verified']}\n"
        f"RC Verified: {vehicle['RC_Verified']}\n"
        f"Insurance Verified: {vehicle['Insurance_Verified']}"
    )
    qr_path = os.path.join(qr_code_folder, f"{vehicle_number}.png")

    if not os.path.exists(qr_path):
        qr = qrcode.make(qr_data)
        qr.save(qr_path)

    return send_file(qr_path, mimetype="image/png")


@app.route("/upload", methods=["GET", "POST"])
@admin_required
def upload():
    if request.method == "POST":
        if "file" not in request.files:
            flash("No file part")
            return redirect(request.url)
        file = request.files["file"]
        if file.filename == "":
            flash("No selected file")
            return redirect(request.url)
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(qr_code_folder, filename)
            file.save(file_path)
            flash(f"File uploaded successfully: {filename}")

            try:
                csv_data = pd.read_csv(file_path)
                if csv_data.empty:
                    flash("The uploaded file is empty.")
                    return redirect(request.url)

                zip_path = os.path.join(qr_code_folder, "qr_codes.zip")
                with zipfile.ZipFile(zip_path, "w") as zipf:
                    for _, row in csv_data.iterrows():
                        try:
                            vehicle_number = row["Vehicle_Number"]
                            qr_data = (
                                f"Vehicle Number: {vehicle_number}\n"
                                f"Student Name: {row['Student_Name']}\n"
                                f"Roll No: {row['Roll_No']}\n"
                                f"Batch: {row['Batch']}\n"
                                f"Owner Name: {row['Owner_Name']}\n"
                                f"Department: {row['Department']}\n"
                                f"Licence Verified: {row['Licence_Verified']}\n"
                                f"RC Verified: {row['RC_Verified']}\n"
                                f"Insurance Verified: {row['Insurance_Verified']}"
                            )
                            qr_path = os.path.join(qr_code_folder, f"{vehicle_number}.png")
                            qr = qrcode.make(qr_data)
                            qr.save(qr_path)
                            zipf.write(qr_path, os.path.basename(qr_path))
                        except KeyError as e:
                            flash(f"Missing column in CSV: {e}")
                            return redirect(request.url)
                        except Exception as e:
                            flash(f"Error generating QR for {vehicle_number}: {e}")
                            continue
                return send_file(
                    zip_path,
                    mimetype="application/zip",
                    as_attachment=True,
                    download_name="qr_codes.zip",
                )
            except Exception as e:
                flash(f"Error processing file: {e}")
                return redirect(request.url)
        else:
            flash("Invalid file type. Only CSV files are allowed.")
            return redirect(request.url)
    return render_template("upload.html")


if __name__ == "__main__":
    app.run(debug=False)
