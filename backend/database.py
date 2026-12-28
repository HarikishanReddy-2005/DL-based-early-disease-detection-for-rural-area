import sqlite3
import os

DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'instance', 'healthcare.db')

def get_db_connection():
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Enable foreign keys
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    # Create Rural Clinics table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS rural_clinics (
            clinic_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            location TEXT NOT NULL,
            region TEXT NOT NULL
        )
    ''')
    
    # Create Healthcare Workers table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS healthcare_workers (
            worker_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            specialization TEXT NOT NULL,
            clinic_id INTEGER,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            FOREIGN KEY (clinic_id) REFERENCES rural_clinics(clinic_id)
        )
    ''')
    
    # Create Patients table with status and emergency contacts
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            dob TEXT NOT NULL,
            gender TEXT NOT NULL,
            location TEXT NOT NULL,
            primary_contact TEXT NOT NULL,
            emergency_contact_1 TEXT,
            emergency_contact_2 TEXT,
            status TEXT DEFAULT 'Under Treatment',
            clinic_id INTEGER,
            FOREIGN KEY (clinic_id) REFERENCES rural_clinics(clinic_id)
        )
    ''')
    
    # Create DL Models table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS dl_models (
            model_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            version TEXT NOT NULL,
            model_type TEXT NOT NULL,
            description TEXT NOT NULL,
            metrics TEXT NOT NULL
        )
    ''')
    
    # Create Specialists table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS specialists (
            specialist_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialization TEXT NOT NULL,
            contact TEXT NOT NULL,
            location TEXT NOT NULL DEFAULT 'Bengaluru'
        )
    ''')
    
    # Create Diagnoses table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS diagnoses (
            diagnosis_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            worker_id INTEGER,
            model_id INTEGER,
            date_generated TEXT NOT NULL,
            predicted_condition TEXT NOT NULL,
            confidence_score REAL NOT NULL,
            symptoms TEXT,
            explanation_heatmap_file TEXT,
            referral_status TEXT NOT NULL,
            specialist_id INTEGER,
            FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
            FOREIGN KEY (worker_id) REFERENCES healthcare_workers(worker_id),
            FOREIGN KEY (model_id) REFERENCES dl_models(model_id),
            FOREIGN KEY (specialist_id) REFERENCES specialists(specialist_id)
        )
    ''')
    
    # Seed default data if empty
    cursor.execute("SELECT COUNT(*) FROM rural_clinics")
    if cursor.fetchone()[0] == 0:
        # 1. Seed Clinics
        cursor.execute("INSERT INTO rural_clinics (name, location, region) VALUES ('CURE AI HEALTH CENTER', 'Bengaluru', 'Karnataka')")
        cursor.execute("INSERT INTO rural_clinics (name, location, region) VALUES ('Chittoor Primary Health Clinic', 'Chittoor', 'Andhra Pradesh')")
        cursor.execute("INSERT INTO rural_clinics (name, location, region) VALUES ('Wayanad Community Clinic', 'Kalpetta', 'Kerala')")
        
        # 2. Seed Workers
        cursor.execute("INSERT INTO healthcare_workers (name, role, specialization, clinic_id, username, password) VALUES ('Administrator', 'ASHA Health Officer', 'General Screening', 1, 'admin', 'admin123')")
        cursor.execute("INSERT INTO healthcare_workers (name, role, specialization, clinic_id, username, password) VALUES ('Jeevan', 'ASHA Health Officer', 'General Screening', 1, 'jeevan', 'jeevan123')")
        cursor.execute("INSERT INTO healthcare_workers (name, role, specialization, clinic_id, username, password) VALUES ('Hari', 'ASHA Health Officer', 'General Screening', 1, 'hari', 'hari123')")
        cursor.execute("INSERT INTO healthcare_workers (name, role, specialization, clinic_id, username, password) VALUES ('Deepu', 'ASHA Health Officer', 'General Screening', 1, 'deepu', 'deepu123')")
        cursor.execute("INSERT INTO healthcare_workers (name, role, specialization, clinic_id, username, password) VALUES ('Darshu', 'ASHA Health Officer', 'General Screening', 1, 'darshu', 'darshu123')")
        
        # 3. Seed Specialists (Location-Aware)
        # Bengaluru / CURE AI HEALTH CENTER
        cursor.execute("INSERT INTO specialists (name, specialization, contact, location) VALUES ('Dr. Arulmozhi (MD)', 'Pulmonologist', '+91 94441 23456', 'Bengaluru')")
        cursor.execute("INSERT INTO specialists (name, specialization, contact, location) VALUES ('Dr. Swapna (MD)', 'Dermatologist', '+91 98480 65432', 'Bengaluru')")
        cursor.execute("INSERT INTO specialists (name, specialization, contact, location) VALUES ('Dr. Kurian (MD)', 'General Medicine Specialist', '+91 94470 12345', 'Bengaluru')")
        
        # Bengaluru
        cursor.execute("INSERT INTO specialists (name, specialization, contact, location) VALUES ('Dr. Amit Shah (MD)', 'Pulmonologist', '+91 98860 11111', 'Bengaluru')")
        cursor.execute("INSERT INTO specialists (name, specialization, contact, location) VALUES ('Dr. Preeti Reddy (MD)', 'Dermatologist', '+91 98860 22222', 'Bengaluru')")
        cursor.execute("INSERT INTO specialists (name, specialization, contact, location) VALUES ('Dr. Shivashankar (MD)', 'General Medicine Specialist', '+91 98860 33333', 'Bengaluru')")
        cursor.execute("INSERT INTO specialists (name, specialization, contact, location) VALUES ('Dr. Rajan (MD)', 'Ophthalmologist', '+91 94441 55555', 'Bengaluru')")
        
        # Chittoor
        cursor.execute("INSERT INTO specialists (name, specialization, contact, location) VALUES ('Dr. Venkatesh (MD)', 'Pulmonologist', '+91 99000 44444', 'Chittoor')")
        cursor.execute("INSERT INTO specialists (name, specialization, contact, location) VALUES ('Dr. Anusha (MD)', 'Dermatologist', '+91 99000 55555', 'Chittoor')")
        cursor.execute("INSERT INTO specialists (name, specialization, contact, location) VALUES ('Dr. Ramana (MD)', 'General Medicine Specialist', '+91 99000 66666', 'Chittoor')")
        
        # Kalpetta / Wayanad
        cursor.execute("INSERT INTO specialists (name, specialization, contact, location) VALUES ('Dr. Mathew (MD)', 'Pulmonologist', '+91 94470 77777', 'Kalpetta')")
        cursor.execute("INSERT INTO specialists (name, specialization, contact, location) VALUES ('Dr. Sheela (MD)', 'Dermatologist', '+91 94470 88888', 'Kalpetta')")
        cursor.execute("INSERT INTO specialists (name, specialization, contact, location) VALUES ('Dr. Thomas (MD)', 'General Medicine Specialist', '+91 94470 99999', 'Kalpetta')")
        
        # 4. Seed Patients (Empty for clean initial state)
        pass
        
        # 5. Seed DL/ML Models metadata
        cursor.execute("INSERT INTO dl_models (name, version, model_type, description, metrics) VALUES ('Symptom-Disease Random Forest', 'v1.0', 'Random Forest', 'Predicts 40 diseases based on multi-symptom questionnaire inputs', 'Accuracy: 94.2%, F1-Score: 0.93')")
        cursor.execute("INSERT INTO dl_models (name, version, model_type, description, metrics) VALUES ('Chest X-Ray Pneumonia CNN', 'v1.0', 'CNN (MobileNetV2 backbone)', 'Classifies Chest X-Rays into Normal vs Pneumonia', 'Accuracy: 96.5%, Sensitivity: 97.2%')")
        cursor.execute("INSERT INTO dl_models (name, version, model_type, description, metrics) VALUES ('Skin Lesion CNN Classifier', 'v1.0', 'CNN (Custom)', 'Classifies skin lesion photos into Normal vs Melanoma/Infection', 'Accuracy: 91.8%, Precision: 92.0%')")
        
    conn.commit()
    conn.close()

if __name__ == '__main__':
    # Force recreate database to apply new schema for college demo
    if os.path.exists(DATABASE_PATH):
        try:
            os.remove(DATABASE_PATH)
            print("Resetting database with new columns...")
        except Exception as e:
            print(f"Could not remove database file: {e}")
            
    init_db()
    print("Database initialized successfully.")
