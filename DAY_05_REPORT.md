&#x20;DAY 05 REPORT – LEAVE MANAGEMENT



Project: Smart HR \& Employee Management System  

Date: 21 December 2026  

Team Member: Frontend \& UI/UX  

Branch: `feature/frontend`



&#x20;1. Completed Frontend Work



&#x20;Employee Leave Application

\- Implemented leave application form.

\- Added Casual, Sick, Earned and Personal leave types.

\- Added from-date, to-date and reason fields.

\- Implemented date and reason validation.

\- Displayed illustrative leave balances.

\- Added employee leave request history.

\- Implemented cancellation of pending requests.



&#x20;HR Manager and Admin Leave Management

\- Added Leave Requests menu for Admin.

\- Enabled HR Manager and Admin access to the leave management page.

\- Displayed pending, approved, rejected and total request counts.

\- Implemented approval confirmation.

\- Implemented rejection with a required rejection reason.

\- Displayed rejection reasons in the request table.

\- Added an empty-state display.



&#x20;2. Frontend Testing



| Test | Result |

|---|---|

| Employee leave application | Passed |

| Date validation | Passed |

| Leave request history | Passed |

| Cancel pending request | Passed |

| HR Manager approval confirmation | Passed |

| HR Manager rejection with reason | Passed |

| Admin Leave Requests access | Passed |

| Admin approval | Passed |

| Mobile layout | Passed |

| ESLint | Passed |

| Production build | Passed |

| Git diff check | Passed |



&#x20;3. Backend Integration Verification



Inspected the latest `origin/feature/backend` branch on 21 December 2026.



Verified the following:



\- `backend/apps/leaves/models.py` contains only a placeholder.

\- `backend/apps/leaves/views.py` contains only a placeholder.

\- `backend/apps/leaves/urls.py` has an empty `urlpatterns` list.

\- `docs/API\_CONTRACT.md` marks leave endpoints as Planned.

\- `docs/DATABASE\_SCHEMA.md` marks the leave database tables as Planned for Phase 4.



&#x20;Planned Leave Database Tables

\- `leaves\_leavetype`

\- `leaves\_leavebalance`

\- `leaves\_leaverequest`



&#x20;Planned API Endpoints

\- `GET /api/v1/leaves/types/`

\- `GET /api/v1/leaves/balances/me/`

\- `GET/POST /api/v1/leaves/requests/`

\- `POST /api/v1/leaves/requests/{id}/approve/`

\- `POST /api/v1/leaves/requests/{id}/reject/`



Integration status: Pending backend implementation. No real leave API or database integration has been completed or claimed.



&#x20;4. Current Limitations and Pending Work



\- Frontend currently uses demo leave data.

\- Leave balances are illustrative, not actual company balances.

\- Leave request changes reset on reload.

\- Real database persistence and balance deduction require backend implementation.

\- API integration and end-to-end testing are pending.

\- Admin rejection flow requires separate testing.



&#x20;5. Code Quality



\- `npm.cmd run lint` – Passed.

\- `npm.cmd run build` – Passed.

\- `git diff --check` – Passed.



&#x20;6. Conclusion



The Day 5 frontend Leave Management interface has been implemented and tested using demo data.



Backend verification confirmed that leave models, API views, routes and database tables are still planned. Frontend API integration will be completed after the backend endpoints are implemented and verified.

