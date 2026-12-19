# Requirements Verification Questions - Module 3a

## Question 1: CSV data handling
When reading `data/expense_claims.csv`, should the tool:

A. Load the CSV fresh on every call (simple, always current, small performance cost)  
B. Load it once when the server starts and cache it in memory  
C. Use a database or other data layer instead of reading CSV directly  
D. Other (please describe)

**Recommended:** A - Load fresh on every call. The file is small (6 claims) and this keeps the tool simple and always current with the data.

**Reason:** The existing `search_handbook` tool follows a similar pattern of calling a function that handles data access. For a small CSV in a learning module, simplicity wins.

[Answer]: A – Load the CSV fresh on every call.

---

## Question 2: Error handling for missing CSV file
If `data/expense_claims.csv` is missing or unreadable, should the tool:

A. Return an empty list (the employee has no claims)  
B. Raise an error that stops the tool call  
C. Log a warning and return empty list  
D. Other (please describe)

**Recommended:** B - Raise an error. A missing data file is a system problem, not a "no claims" situation.

**Reason:** The tests expect the data file to exist. If it's missing, something is wrong with the deployment, and we should fail loudly rather than silently returning empty results.

[Answer]: B – Raise an error if the CSV is missing or unreadable.

---

## Question 3: Date format in expense_date field
The CSV has dates like "2026-11-28". Should the tool return them:

A. As-is, as strings in YYYY-MM-DD format  
B. As ISO 8601 strings with time (2026-11-28T00:00:00Z)  
C. As epoch timestamps (integers)  
D. Other (please describe)

**Recommended:** A - Return as strings in YYYY-MM-DD format, matching the CSV.

**Reason:** The rule says "dates as YYYY-MM-DD" and the test checks `claim["expense_date"] == "2026-12-07"`. Keep it simple.

[Answer]: A – Return dates as YYYY-MM-DD strings, exactly as stored in the CSV.

---

## Question 4: Fields to include in each claim
The CSV has 9 columns. Should the tool return:

A. All 9 fields from the CSV  
B. Only the 8 fields the test checks (all except decided_by)  
C. A subset of key fields (claim_id, date, vendor, amount, status)  
D. Other (please describe)

**Recommended:** A - All 9 fields. The description will list the key ones, but returning everything gives the model full context.

**Reason:** More data helps the model answer follow-up questions. The test checks 8 fields exist; it doesn't forbid others.

[Answer]: A – Return all 9 columns from expense_claims.csv, including decided_by.

---

## Question 5: Sorting order
"Newest first" means:

A. Sort by expense_date descending (the date the expense happened)  
B. Sort by submitted_on descending (when the claim was filed)  
C. Sort by claim_id descending (assuming higher IDs are newer)  
D. Other (please describe)

**Recommended:** A - Sort by expense_date descending.

**Reason:** "Newest" in the context of expense claims usually means the most recent expense, not when it was submitted. The test for E012 expects ["EXP-0031", "EXP-0027"], and EXP-0031 has expense_date 2026-12-02 vs EXP-0027's 2026-11-20.

[Answer]: A – Sort by expense_date in descending order (newest first), NOT submitted_on.

---

## Question 6: Amount field format
The CSV has amounts like "650" and "4200". Should the tool return them:

A. As integers (650, 4200)  
B. As floats (650.0, 4200.0)  
C. As strings ("650", "4200")  
D. Other (please describe)

**Recommended:** A - As integers, since the CSV has whole rupee amounts with no decimals.

**Reason:** Simpler and matches the data. The description will say "amounts in rupees" and JSON can represent integers directly.

[Answer]: A – Return amounts as integers, without a ₹ symbol.

---

## Assumptions

1. **Employee ID validation:** The tool will not validate that the asker_id exists in `data/employees.csv`. An unknown employee simply gets an empty list (no claims).

2. **CSV structure:** The CSV has a header row and the columns are in the order shown in the given file.

3. **Empty fields:** Some fields like `decided_by` may be empty. The tool will return them as empty strings, not null.

4. **Tool name:** The tool will be named exactly `get_my_expense_claims` (lowercase with underscores), matching the test.

5. **Logging:** Any logging will use Python's `logging` module writing to stderr, following the pattern of the existing `search_handbook` tool.

6. **No claim ID in input:** The tool returns all of the asker's claims, not a single claim by ID. That would be a different tool.
