# NOVA Finance — Requirements and Design

## Project description
NOVA Finance is a desktop GUI application for managing personal income, expenses, categories, monthly budgets and reports. Data is stored locally in SQLite.

## Target users
University students, working professionals and individuals who want to manage personal spending.

## Personas
### Persona 1 — Alex
- Age: 22; university student; basic computer skills.
- Goal: Track daily expenses and avoid exceeding a monthly budget.
- Frustration: Often forgets small purchases.
- Needs: Quick transaction entry, clear categories and monthly overview.

### Persona 2 — Daniel
- Age: 29; office employee; intermediate computer skills.
- Goal: Compare income and expenses and set category limits.
- Frustration: Financial information is spread across notes.
- Needs: Search, date filters, monthly summaries and budget status.

## User stories
1. As a user, I want to add income so that I can track earnings.
2. As a user, I want to add expenses so that I can monitor spending.
3. As a user, I want to view transactions so that I can review records.
4. As a user, I want to edit transactions so that I can correct mistakes.
5. As a user, I want to delete transactions so that I can remove incorrect records.
6. As a user, I want to search transactions so that I can find records quickly.
7. As a user, I want to filter by category so that I can analyze spending.
8. As a user, I want to filter by type so that I can separate income and expenses.
9. As a user, I want to filter by date range so that I can review a period.
10. As a user, I want to set monthly category budgets so that I can control spending.
11. As a user, I want to view reports so that I can understand my finances.
12. As a user, I want my data saved so that it remains after restarting.
13. As a user, I want validation feedback so that I can correct invalid inputs.
14. As a user, I want to export records so that I can keep a separate copy.

## Functional requirements
FR-01 Add income and expenses.
FR-02 Display all saved transactions.
FR-03 Edit and delete transactions.
FR-04 Search descriptions and categories.
FR-05 Filter by category and transaction type.
FR-06 Filter by date range.
FR-07 Create, update and delete monthly category budgets.
FR-08 Display monthly income, expenses and net balance.
FR-09 Display expense totals by category and budget status.
FR-10 Validate amount, type, category, description and date.
FR-11 Persist transactions, budgets and preferences in SQLite.
FR-12 Save currency and theme preferences.
FR-13 Export transactions to CSV.
FR-14 Back up the SQLite database.
FR-15 Provide confirmation and feedback dialogs.
FR-16 Provide keyboard shortcuts.

## Non-functional requirements
NFR-01 Performance: typical local operations should respond within one second for ordinary datasets.
NFR-02 Usability: labels and navigation should be understandable to first-time users.
NFR-03 Reliability: invalid inputs and handled file/database errors must not crash the app.
NFR-04 Accessibility: main actions should be reachable by keyboard and text should be readable.
NFR-05 Maintainability: separate views, controllers, models and database access.
NFR-06 Persistence: records remain after application restart.
NFR-07 Compatibility: Windows with Python 3.10+ and Tkinter.
NFR-08 Responsiveness: use layout managers and resizable windows.
NFR-09 Error handling: messages explain how to correct invalid data.
NFR-10 Consistency: shared fonts, spacing, colours and controls.

## Main views
Dashboard; Transactions; Transaction Form; Reports & Budget; Settings.

## Technology
Python, Tkinter/ttk, SQLite, unittest, Git and GitHub.

## Limitations
Local single-user use; no online banking connection or automatic transaction import.
