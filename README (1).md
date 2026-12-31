# Task 2 — Tree Registration Prototype

A mobile-friendly Python Flask application with SQLite storage.

## Implemented requirements
- Register multiple trees with species, planting-site location and initial health.
- Generate a unique tree ID automatically, or accept a manually entered ID.
- Reject duplicate IDs using a SQLite primary-key constraint and show an error.
- Require a tree photograph or a clearly labelled simulated photo substitute.
- Associate the photo/substitute with the correct saved tree record.
- Save records persistently in SQLite and reopen them from the saved-record list.
- Two initial sample records are marked `SIMULATED`; they are not field evidence.
- Required-field validation is included.

## Run
```bash
python -m pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:5000`.

## Test checklist
1. Register two different trees; confirm they receive different IDs and both appear in Saved records.
2. Open each record; confirm species, location, health and its photo/substitute appear with the correct ID.
3. Submit without species, location or health; confirm validation rejects it.
4. Enter an existing manual ID such as `SIM-TREE-001`; confirm the duplicate is rejected.
5. Restart the app; confirm saved records remain available.

## GitHub
Upload `app.py`, `requirements.txt`, and `README.md`. Do not commit private or real planting-site photographs without permission. The SQLite database and uploaded photos are created at runtime; add suitable deployment/storage controls before real-world use.
