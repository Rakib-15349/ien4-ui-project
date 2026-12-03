# NOVA Finance — Personal Expense & Budget Tracker

**Course:** Naudotojo sąsajos programavimas — User Interface Programming  
**Group:** IEN4  
**Project:** Individual Desktop GUI Application

## Description
NOVA Finance is a desktop application for recording income and expenses, searching and filtering financial records, setting monthly category budgets, reviewing monthly summaries, and saving data locally in SQLite.

## Technology
Python 3, Tkinter/ttk, SQLite, unittest, Git and GitHub.

## Features
- Dashboard with monthly income, expenses, balance and recent transactions
- Full transaction CRUD
- Search by description/category
- Filter by category, transaction type and date range
- Field-specific validation messages
- SQLite persistence
- Monthly category budgets with create/update/delete
- Reports with category spending bars and budget status
- Currency and light/dark theme preferences
- Menu bar, keyboard shortcuts, confirmation dialogs
- CSV export and database backup
- Resizable layouts

## Run
1. Install Python 3.10+ and ensure Tkinter is included.
2. Open the project root folder in VS Code.
3. In terminal run `python main.py`.

No external Python packages are required.

## Tests
Run `python -m unittest discover -s tests -v`.

## Requirements and user stories
See `docs/requirements/requirements.md`.

## Wireframes
See `docs/wireframes/`.

## Usability testing
Use `docs/usability-testing/test-plan.md` and `results-template.csv`. Test with three people outside the group, record actual task success/time/problems, and document at least three fixes with before/after screenshots. Do not invent test results.

## Screenshots
Save genuine screenshots in `docs/screenshots/`. Use `before/` and `after/` for usability fixes.

## Demo video
Add the actual 3–5 minute demonstration video URL here before submission.

## Known issues
- This is a local single-user application; it does not connect to online banking.
- The student must complete real usability testing, add real screenshots, record actual fixes, create the public GitHub repository, invite `themanoftalent`, and add the real demo-video link before submitting.
- The application should be tested on the student's own Windows computer and any issues discovered should be fixed and re-tested.

## Academic integrity
The student should understand and be able to explain the code, perform their own usability testing, and submit authentic evidence.
