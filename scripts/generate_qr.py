import qrcode
import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "data", "vehicle_data.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "qrcodes")
os.makedirs(OUTPUT_DIR, exist_ok=True)

data = pd.read_csv(CSV_PATH)

for _, row in data.iterrows():
    content = (
        f"Vehicle Number: {row['Vehicle_Number']}\n"
        f"Student Name: {row['Student_Name']}\n"
        f"Roll No: {row['Roll_No']}\n"
        f"Owner Name: {row['Owner_Name']}\n"
        f"Batch: {row['Batch']}\n"
        f"Department: {row['Department']}\n"
        f"Licence Verified: {row['Licence_Verified']}\n"
        f"RC Verified: {row['RC_Verified']}\n"
        f"Insurance Verified: {row['Insurance_Verified']}"
    )
    qr = qrcode.make(content)
    qr.save(os.path.join(OUTPUT_DIR, f"{row['Vehicle_Number']}.png"))

print(f"QR codes generated successfully in {OUTPUT_DIR}")
