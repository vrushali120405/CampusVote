# CampusVote

CampusVote is a Django application for running student elections. Administrators select candidates and set voting dates, candidates publish their campaign promises, and approved students cast one ballot per election.

**Python · Django 5.2 · SQLite · Django templates · HTML & CSS**

[Run locally](#run-locally) · [Try the demo](#try-the-demo) · [Test report](CampusVote/TEST_REPORT.md) · [Full setup guide](CampusVote/README.md)

## Three views of the same election

| Role | What the user can do |
| --- | --- |
| Administrator | Approve student accounts, promote eligible candidates, schedule elections, pause voting and review live totals. |
| Student | Compare manifestos, submit a ballot, check that it was recorded and view results after the election closes. |
| Candidate | Update a slogan and manifesto, see assigned elections and review published results. |

## How voting works

A student who has voted in the Student Council Election can still vote in the College President Election. Each election has its own candidate list, schedule and results.

- **One ballot per election.** A database uniqueness constraint on the voter and election prevents duplicate submissions. The application also checks voting status before showing the ballot.
- **Eligibility at submission.** The server checks approval, election dates, pause status and candidate membership when a student submits a vote. This covers ballots left open while an administrator pauses voting.
- **Results by election.** Django counts stored ballots for the selected election and calculates each candidate’s share. Students and candidates see results after the scheduled end. A tie is flagged for review, and an election with zero votes has no winner.

[Data models](CampusVote/voting/models.py) · [Voting and results logic](CampusVote/voting/views.py) · [Functional tests](CampusVote/voting/tests.py)

## Run locally

Install Git and Python 3.12 or 3.13. From a terminal, clone the repository and enter the directory containing `manage.py`.

```bash
git clone https://github.com/vrushali120405/CampusVote.git
cd CampusVote/CampusVote
```

### Windows

With Python 3.13 installed, run this command in PowerShell or double-click `START_DEMO.bat` in File Explorer.

```powershell
.\START_DEMO.bat
```

The script creates a virtual environment, installs Django, applies database migrations and adds sample data to an empty database. Use `RUN.bat` for later launches.

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py create_sample_data --if-empty
python manage.py runserver
```

Open [CampusVote on localhost](http://127.0.0.1:8000/). Keep the terminal open while using the app. Press Ctrl+C to stop the server.

## Try the demo

A fresh demo starts with seven synthetic accounts and one election open for 30 days. All demo accounts use the local password `CampusDemo!2027`.

| Sign in as | Email | First thing to try |
| --- | --- | --- |
| Administrator | `admin@campus.example` | Open **Elections** and check the ballot count. |
| Approved student | `student1@campus.example` | Open **Review ballot** and vote. |
| Candidate | `candidate1@campus.example` | Edit the campaign slogan and save it. |
| Student awaiting approval | `student3@campus.example` | Check the pending status before and after admin approval. |

**To verify a vote**, keep the administrator signed in and open a private browser window for the student. Submit one ballot as the student, then refresh **Results** in the administrator window. The total should increase by one. The student dashboard should show **Voted** for that election.

[All seven accounts and password reset instructions](CampusVote/README.md)

## Testing

The [23 automated tests](CampusVote/voting/tests.py) cover registration, role permissions, approvals, candidate promotion, voting deadlines, duplicate submissions, election-specific totals and account management.

From the directory containing `manage.py`, run the following commands with the virtual environment active. On Windows PowerShell, you can replace `python` with `.\.venv\Scripts\python.exe` without activating the environment.

```bash
python manage.py check
python manage.py test --verbosity 2
```

## Scope and privacy

CampusVote is a local college project adapted from Student Online Election. The database stores the relationship between a voter and their selected candidate. Anyone with direct database access can see that relationship, so the project does not provide secret ballots.

Use synthetic data for demonstrations. Keep the SQLite database and local secret out of version control. The shared demo credentials and development server are for local use only.
