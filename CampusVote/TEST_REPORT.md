# CampusVote — verification report

## Environment

- Python 3.12.16, Django 5.2.7 (from the original archive's packages, isolated for testing).
- SQLite, local Django test client and development server.
- Windows launch scripts target Python 3.13, which the project owner already has installed. The Windows scripts were reviewed but not executed on a physical Windows machine.

## Results

| Check | Result |
|---|---|
| Django system checks | Pass, zero issues |
| Migration consistency | Pass, no missing migrations |
| Clean database migration and demo account generation | Pass |
| Original database upgrade on independent copy | Pass: 25 accounts, 5 elections, 9 votes retained |
| Automated functional tests | 23 passed, zero failures |
| Admin user creation and password change | Pass |
| Legacy password invalidation confirmation and owner login | Pass |
| Access roles and CSRF / POST-only mutations | Pass |
| Duplicate ballot constraint and election timing | Pass |
| Per-election result isolation and publication rules | Pass |

## Automated test coverage

1. Email/password login, failed login, logout and unauthenticated redirect.
2. Valid student registration, secure password and injected role rejection.
3. Duplicate email and invalid year rejection.
4. Valid ballot, repeat ballot prevention and recorded state.
5. Database-level unique ballot constraint.
6. Independent voting across multiple elections.
7. Future, expired and paused election rejection.
8. Candidate outside the roster rejected.
9. Pending student blocked from vote submission.
10. Student and candidate role restrictions.
11. Admin mutation POST-only and CSRF enforcement.
12. Account directory and approve/revoke workflow.
13. Candidate promotion eligibility.
14. Election creation and invalid date rejection.
15. Election deletion protection for recorded ballots.
16. Candidate campaign updates and unpublished results restriction.
17. Election-specific results and accurate totals.
18. System admin page rendering and user password changes.
19. Safe refusal to seed over existing accounts.
20. GET vote submission rejected.
21. Malformed voting/promotion data and invalid approval actions handled.
22. Superuser routing and explicit legacy password invalidation.
23. Owner creates a new account using Django administration.

## Remaining verification / limits

The Django client successfully rendered the principal pages. The environment's Chromium executable was missing, so full visual/browser interaction and pixel-level desktop/mobile checks could not be run. Responsive CSS is included, but verify the layout in Chrome after local setup. The project is a local demonstration, not load-tested or security-audited production election infrastructure. No real SMTP, public hosting or multi-server database integration was tested.
