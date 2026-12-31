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


## Saved-record view and how to open a record

After a tree is saved, the home page displays a **Saved records** section. Each saved
entry shows its tree ID, species, location and initial health. Select **Open saved
record** beside an entry to open that specific record at:

`/tree/<tree_id>`

The record page displays the same tree ID with its species, location, health, notes,
and its associated uploaded photograph or clearly labelled simulated substitute.
The **Back to all records** link returns to the saved-record list.

### Evidence to capture for the Pull Request

Run the app and capture these real application screenshots:

1. **Saved-record list:** show at least two different saved tree IDs and the
   **Open saved record** links.
2. **Opened record:** tap one link and capture the individual record page showing
   the tree ID, fields and associated photo/substitute.
3. **Optional duplicate-ID test:** submit an already-used manual ID and capture
   the duplicate-ID rejection message.

Do not use the two preloaded sample records as real field evidence; they are marked
`SIMULATED SAMPLE`. Use simulated entries for demonstration unless verified field
data and permission are available.
