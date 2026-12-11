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
