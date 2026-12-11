# MediCare360 — JSON edition
Local educational MVP. No SQL server, ORM or migrations. All records live in backend/data/store.json; prescription files live in backend/uploads/prescriptions. Use a single Uvicorn worker only. JSON is not suitable for real patient data or multi-process deployment. No old database records are migrated.

## Windows setup
From backend: `py -3.12 -m venv venv`, `.\venv\Scripts\Activate.ps1`, `python -m pip install -r requirements.txt`, `python -m uvicorn app.main:app --reload`. Open http://127.0.0.1:8000/docs.
From frontend in another terminal: `npm install`, `npm run dev`. Open http://localhost:5173.

Patient and doctor self-registration is available. To provision a local demo admin/pharmacy, register a demo account, stop the server, edit its role in store.json to admin or pharmacy, and restart. Never expose this file publicly. Set a strong SECRET_KEY in backend/.env before sharing the server. Payment and prescription verification remain unimplemented; prescription-only medicines are blocked. Optional Celery task scaffold is not required to run the app.

## Consultation upgrade
Keep a backup of your existing backend/data/store.json and copy it into this version before starting the server to retain records. Old bookings default to in-person. New bookings offer online or in-person. Use separate browser profiles for patient and doctor. Book a future half-hour slot; the doctor can start 10 minutes before it. Unstarted bookings become missed 30 minutes after scheduled time when appointments are next requested. Dashboards refresh every 15 seconds. Started consultations require manual completion or missed marking. Online calls open a shared random Jitsi room in another tab; internet, camera/microphone permissions and possibly host authentication are required. This is a demo, not a secure clinical conferencing service. No attendance or call-end integration. Doctor enters OP findings and finalizes; both roles can print or save PDF via browser. Use fictional patient data only. Run one backend worker. 

### Patient approval workflow
Doctors may request a new future half-hour slot or start an upcoming/missed appointment at any time. Starting within the booked minute starts immediately; other starts require patient approval. Patients open the appointment to approve or reject. The original slot stays unchanged until approval, when availability is checked again. One pending request per appointment; doctors may withdraw it. Online room access is shown only once the consultation starts. Dashboards poll every five seconds. Completed/cancelled appointments cannot restart. Pending requests are not automatically expired; withdraw stale start requests before leaving. Run one backend worker and use fictional data only.

## Pharmacy upgrade
Stop the backend before provisioning a pharmacy account. From backend run `python create_pharmacy.py` and enter your own email and password. This also loads fictional demo inventory (prices/stock are illustrative). Start the backend again and sign in using the normal login screen. Existing JSON data can be copied from the previous version before provisioning. Completed OP reports show exact normalized medicine-name matches; unmatched items require manual catalog entry. OP-linked orders reserve stock pending pharmacist review; rejection restores stock. No automatic therapeutic substitutions, payment or delivery integration. Use fictional patient data only.

## Commerce and UI upgrade
Register a Pharmacy on the website. Before starting the backend, run `python create_admin.py` from backend to create an administrator, then sign in as administrator and approve the pharmacy. Pharmacy staff can load the demo catalog. Existing locally provisioned pharmacies remain active. All pharmacies share a single demo inventory and order queue; this is not a multi-tenant marketplace.

Patients can pay for ordinary orders or pharmacist-approved OP orders using simulated UPI/card checkout (no actual money, card details or gateway). Enter a fictional delivery address. Pharmacy staff advance paid orders through confirmed, packed, shipped, out for delivery and delivered. Patient dashboard polls every five seconds and offers a JSON demo receipt. Tracking is manual, not courier GPS.

Run backend: `python -m pip install -r requirements.txt`, then `python -m uvicorn app.main:app --reload`. Frontend: `npm install`, `npm run dev`. Use Python 3.12 and Node 22 LTS. Copy previous store.json only while servers are stopped. Set a unique SECRET_KEY in backend/.env for non-demo use. Existing PBKDF2-SHA256 password format is retained; JWT library changed to PyJWT. Use fictional data only.

Testing: `python -m pytest -q` from backend passed four tests, including HTTP registration, approval, payment and delivery. Frontend dependency installation/build and browser testing could not be completed because npm dependencies were unavailable. Live conferencing and real payments/courier integration are not verified.


# 🏥 MediCare360

### Smart Healthcare Management System

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?logo=react)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)
![JSON](https://img.shields.io/badge/Storage-JSON-orange)

## 📖 About the Project

MediCare360 is a full-stack healthcare management platform designed to connect patients, doctors, pharmacies and administrators through a single digital platform.

The project simplifies appointment booking, online consultations, digital prescriptions, medicine ordering, simulated online payments and delivery tracking.

## ✨ Key Features

### Patient Module
- Patient registration and secure login
- Doctor appointment booking
- Online video consultations
- Appointment rescheduling and approval
- Digital OP reports and prescriptions
- Online medicine ordering
- Simulated online payments
- Medicine delivery tracking

### Doctor Module
- Doctor registration and login
- Appointment management
- Online consultations
- Patient-approved rescheduling
- Digital prescription generation
- OP report management

### Pharmacy Module
- Pharmacy registration and login
- Medicine inventory management
- Prescription review
- Medicine order management
- Payment status monitoring
- Delivery status updates

### Admin Module
- Administrator authentication
- Pharmacy account approval
- Platform statistics and monitoring

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| React | Frontend development |
| TypeScript | Type-safe frontend |
| CSS | Responsive UI and animations |
| JSON | File-based data storage |
| JWT | Authentication |
| Jitsi Meet | Video consultations |
| Git & GitHub | Version control and collaboration |

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Patient] --> E[React Frontend]
    B[Doctor] --> E
    C[Pharmacy] --> E
    D[Admin] --> E
    E --> F[FastAPI Backend]
    F --> G[JWT Authentication]
    F --> H[Appointment Management]
    F --> I[Pharmacy Management]
    F --> J[Payment and Delivery]
    G --> K[JSON Storage]
    H --> K
    I --> K
    J --> K
```

## 📂 Project Structure

```text
MediCare360/
├── backend/
│   ├── app/
│   ├── data/
│   ├── tests/
│   ├── create_admin.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   └── package.json
├── .gitignore
└── README.md
```

## 🚀 Installation and Setup

### Prerequisites

- Python
- Node.js and npm
- Git
- VS Code (recommended)

### 1. Clone the repository

```bash
git clone https://github.com/jaswanthreddy31776/MediCare360.git
cd MediCare360
```

### 2. Backend setup (Windows)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
cd backend
python -m pip install -r requirements.txt
```

### 3. Create an administrator

```bash
python create_admin.py
```

### 4. Start the backend

```bash
python -m uvicorn app.main:app --reload
```

API documentation: http://127.0.0.1:8000/docs

### 5. Start the frontend

Open a new terminal from the project root:

```bash
cd frontend
npm install
npm run dev
```

Application URL: http://localhost:5173

## 🧪 Testing

Backend tests can be executed using:

```bash
cd backend
python -m pytest -v
```

## 🔮 Future Enhancements

- Real-time payment gateway integration
- GPS-based delivery tracking
- Email and SMS notifications
- AI-powered healthcare assistance
- Cloud deployment
- Enhanced security and database scalability
- Mobile application development

## ⚠️ Disclaimer

MediCare360 is an academic and demonstration project. Payments are simulated, and delivery statuses are manually updated. It is not intended for production medical use.

Private patient records and credentials must not be committed to GitHub.

---

Developed as a collaborative academic project using modern full-stack technologies.


Member 1 — You
Jaswanth Reddy
jaswanthreddy31776
ContributionsBackend development, FastAPI, authentication, JSON storage and API integration

Member 2 — Your teammate
charanveerachar
charanveerachar
ContributionsFrontend development, React, TypeScript, UI design and testing

README preview
👥 Team Members & Contributions
Jaswanth Reddy
@jaswanthreddy31776Backend development, FastAPI, authentication, JSON storage and API integration



charan
@charanveeracharFrontend development, React, TypeScript, UI design and testing