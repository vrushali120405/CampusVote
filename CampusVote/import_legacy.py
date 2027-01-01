"""Recover the original database from the user's uploaded project ZIP.
Usage: python import_legacy.py path-to-original-project.zip
Never overwrites an existing database. Does not change the source archive.
"""
import argparse
from pathlib import Path
import shutil
import sqlite3
import tempfile
import zipfile

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('source',type=Path,help='Original project ZIP or original db.sqlite3')
args=parser.parse_args()
target=Path(__file__).resolve().parent/'db.sqlite3'
if target.exists():
    parser.error('db.sqlite3 already exists. Stop the server and back it up outside the project before importing.')
with tempfile.TemporaryDirectory() as folder:
    staged=Path(folder)/'db.sqlite3'
    if args.source.suffix.lower()=='.zip':
        with zipfile.ZipFile(args.source) as archive:
            matches=[n for n in archive.namelist() if n.rsplit('/',1)[-1]=='db.sqlite3' and '/.venv/' not in n]
            if len(matches)!=1:
                parser.error('Expected exactly one project database in the ZIP.')
            with archive.open(matches[0]) as src,staged.open('wb') as dst:
                shutil.copyfileobj(src,dst)
    else:
        shutil.copyfile(args.source,staged)
    with sqlite3.connect(staged) as db:
        actual={row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        required={'voting_customuser','voting_election','voting_vote','django_migrations'}
        if not required.issubset(actual):
            parser.error('Not a recognized Student Online Election database.')
    with target.open('xb') as dst,staged.open('rb') as src:
        shutil.copyfileobj(src,dst)
print('Original database copied. Run manage.py migrate before starting the application.')
