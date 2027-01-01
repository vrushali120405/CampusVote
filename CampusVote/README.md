# CampusVote — Student Online Election System

A corrected and redesigned Django version of the supplied Student Online Election project. It is a lightweight, local college-project demonstration: Django templates, Python, SQLite, and responsive CSS. No Node.js, React, paid APIs, email setup, or additional database server is required.

## 1. Fastest start on Windows (recommended)

1. Extract this ZIP into a new folder, such as Desktop/CampusVote. Do not extract over your old project.
2. Open the extracted CampusVote folder.
3. Double-click **START_DEMO.bat**. It creates a small Python 3.13 virtual environment, installs Django, applies migrations, and generates demo accounts only when the database is empty.
4. When the terminal says the server is running, open **http://127.0.0.1:8000/** in Chrome.
5. Keep the terminal open. Press Ctrl+C to stop the server.
6. For later launches, double-click **RUN.bat**.

The first setup needs internet access for pip. It uses Python 3.13 (already installed on the user's laptop). Python 3.15 is not the tested runtime for this project. No original Windows virtual environment has been shipped.

### Manual commands (PowerShell or CMD inside CampusVote)

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py create_sample_data
.\.venv\Scripts\python.exe manage.py runserver
```

On Linux/macOS, use python3 (tested with Python 3.12), a virtual environment, and its python executable instead.

## 2. All demo login accounts

Use the **email address**, not the username, on the sign-in screen. Every demo account starts with **CampusDemo!2027** (case-sensitive). These are synthetic local-only accounts, not original account passwords.

| Role | Email | Account | Notes |
|---|---|---|---|
| Owner administrator | admin@campus.example | Campus Admin | All portal functions and Django system administration |
| Student | student1@campus.example | Ananya Patil | Approved, third year, eligible to vote or be promoted |
| Student | student2@campus.example | Rohan Sharma | Approved, second year, eligible to vote |
| Student | student3@campus.example | Meera Joshi | Pending approval, fourth year |
| Candidate | candidate1@campus.example | Aarav Deshmukh | Existing campaign and ballot listing |
| Candidate | candidate2@campus.example | Isha Kulkarni | Existing campaign and ballot listing |
| Candidate | candidate3@campus.example | Kabir Rao | Existing campaign and ballot listing |

The seed creates **Student Council Election**, open from one hour before setup to 30 days after setup, with all three demo candidates and zero votes. Re-running the seed does not overwrite a populated database. Use separate browser profiles/incognito windows to demonstrate multiple users, since Django sessions are per browser profile.

## 3. Who can access what?

### Owner / administrator
- **/admin-panel/**: search all accounts; view name, email, username, role, branch, year, approval status; approve/revoke voting permissions; promote approved third/fourth-year students.
- **/manage-elections/**: create elections with a name, IST start/end time, candidate roster, and enabled state. Multiple elections can run independently. Pause or enable an unfinished election. Delete only empty elections.
- **/results/**: view current and completed per-election results. Vote counts, percentages, ties, and winner when closed.
- **/admin/**: Django system administration (owner/superuser or authorized staff); create/edit/reset users, assign appropriate staff permissions, change passwords, deactivate accounts, review voter/candidate profiles and basic ballot metadata. Vote editing, deletion, and manual insertion are disabled in this UI.
- To reset an account password: System admin > Users > select the user > password change link. Passwords are hashed; the original password cannot be viewed.
- Password change is also available for the signed-in user.
- No default administrator access is granted to student registration.

### Student
- Register using personal name, student ID/username, email, department, year, and password.
- Sign in, await approval, see scheduled/open/paused/ended elections.
- When approved, review eligible candidates and campaign manifestos, select one, confirm the ballot and submit.
- A unique database constraint prevents a second ballot in the same election. A student can vote in another election separately.
- See ballot recorded status; results become available only after the election ends.

### Candidate
- Candidate role is assigned by an administrator (third/fourth-year approved students are eligible through the portal).
- View election membership, update slogan and manifesto, and see final published results.
- Candidate accounts do not cast student ballots, consistent with the supplied application's original three distinct roles.
- No live vote counts are visible to candidates or students before the scheduled end.
- A candidate promotion is blocked if the student has already voted in an unfinished election.

## 4. Quick demonstration

1. Sign in as admin; check the account directory and the open election.
2. Sign out; sign in as student3. Voting is pending.
3. Sign out; as admin, approve student3.
4. Sign out; as student1, open the ballot and vote. Try opening the same election again: only one ballot is allowed.
5. Vote as another approved student to test counts and percentages.
6. Sign in as a candidate and edit their manifesto. The change appears on ballot cards.
7. As admin, open Results. Confirm the total matches the ballots.
8. Pause the election: new ballots are blocked. Enable it again if the end time has not passed.
9. Create a separate election with a different roster to verify election-specific votes.
10. For an ended-election result demonstration, create a short test election, vote before its end, then wait until the end time. The results become available to students and candidates.

## 5. Recover your original data instead of demo data

The uploaded database was tested on an independent copy: 25 accounts (1 admin, 19 voters, 5 candidates), 5 elections, and 9 ballots remained intact after migration. The original schema did not record per-election candidate rosters, so the migration assigns all existing candidate profiles to each old election. Historical ballots are preserved. Verify legacy rosters against your original records if needed. Legacy voters with recorded ballots or the old email-verified flag are marked approved; other students require approval.

Use a **fresh extracted copy** of CampusVote; do NOT run START_DEMO.bat first if importing old data. Stop any running server and make private backups of old project/data. From CampusVote:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe import_legacy.py "C:\path\to\Student-Online-Election--main.zip"
.\.venv\Scripts\python.exe manage.py migrate
```

The importer never overwrites an existing db.sqlite3. Alternatively, supply the path to the original db.sqlite3. The old ZIP remains untouched.

**Important:** the original registration flow used a shared default password. Do not trust old passwords. To invalidate all legacy passwords and sessions, intentionally run the command below BEFORE making a new owner. It does not remove users, elections or ballots. It locks all previous accounts until you reset their individual passwords.

```powershell
.\.venv\Scripts\python.exe manage.py secure_legacy_accounts --confirm
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

Choose an unused email, username and strong password for your new owner account. Log in at http://127.0.0.1:8000/ and access existing accounts through Accounts & access or System admin. The owner can assign fresh passwords to any existing users; there is no safe way to recover passwords from hashes.

To reset one specific existing user from the terminal (replace email):

```powershell
.\.venv\Scripts\python.exe manage.py changepassword user@example.com
```

If you want a fresh private project without demo data, use the same manual setup without create_sample_data and create your own superuser.

## 6. Changes made

- Replaced broken console-only magic-link login with email/password and real validated registration.
- Eliminated shared registration password, duplicate profile creation and unstable random secret key per server restart. Local secret is generated once and excluded from Git.
- Fixed login routing, redirect behavior and separate role enforcement, including Django-created superusers.
- Added explicit student voting approval, account search/filter and safe admin controls.
- Fixed invalid dates, missing candidate/election validation, vote submission outside election time, repeated ballots, incorrect global candidate counts and historical result selection.
- Added per-election candidate rosters and per-election vote calculations from stored ballot records rather than stale counters.
- Mutating actions use POST with CSRF protection; admin system ballot modification is disabled.
- Protected recorded ballots from cascading deletion; account deletion is disabled in Django admin in favor of deactivation.
- Responsive portal with custom CSS, accessible form labeling, distinct role dashboards, candidate cards, result bars, useful feedback and empty states.
- Removed unnecessary REST/CORS apps, old .env and embedded SMTP configuration, archived virtual environment, and stale templates.
- Added requirements, migrations, local Windows setup scripts, importer, password reset utility and tests.

## 7. Testing

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test --verbosity 2
```

See TEST_REPORT.md for the verification results and limits.

## 8. Project structure

- manage.py — Django command-line entry point
- voting_system/settings.py — project configuration
- voting_system/urls.py — project routes
- voting/models.py — accounts, profiles, elections, ballots
- voting/views.py — authentication, role-specific logic and election operations
- voting/forms.py — student, election and candidate forms
- voting/urls.py — page routes
- voting/admin.py — Django admin configuration
- voting/migrations/ — database schema history and upgrade migrations
- voting/templates/ — role-specific HTML pages
- voting/static/voting/portal.css — responsive portal design
- voting/tests.py — automated functional test suite
- voting/management/commands/ — demo setup and legacy credential security
- import_legacy.py — safe original database import
- START_DEMO.bat / RUN.bat — Windows launch helpers

## 9. Important limitations and safety

This is a college/demo application, not independently audited election infrastructure. SQLite is intended for local or small demonstrations; a real concurrent election would need a production database, strong authentication/identity verification, access logs and deployment hardening. The database stores voter-to-candidate links for duplicate prevention, so this is not a cryptographically anonymous ballot. The admin UI hides that association, but a database operator still has access to it. It does not snapshot the eligible voter population, so results show recorded ballots and shares rather than a misleading turnout percentage. Candidate profiles are editable, and candidate assignment is set at election creation. No automatic email verification/reset is configured; owners approve accounts and reset passwords manually. Ties require an external decision, not an automatic tie-break.

The included demo credentials are public examples. Never deploy those accounts, your old database, your local secret, or personal data to a public GitHub repository. For production set DJANGO_DEBUG=0, DJANGO_SECRET_KEY and DJANGO_ALLOWED_HOSTS and use HTTPS, a supported deployment server and proper operational controls. The built-in Django development server is not a production server.

To keep your laptop storage low, only one virtual environment is needed. Do not copy .venv into GitHub or repeatedly extract the original project (which included a full virtual environment). Keep one private backup of the SQLite database and use Git for source code (the included .gitignore excludes the private database and .venv).
