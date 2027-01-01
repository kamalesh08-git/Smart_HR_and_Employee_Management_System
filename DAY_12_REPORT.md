\# Day 12 – End-to-End Testing Report



\## 1. Frontend Testing



\- Admin, HR Manager and Employee workflows tested successfully.

\- Employee profile, attendance, leave, salary, payslips and notifications verified.

\- Admin Users account creation successfully connected to the backend API and tested.

\- Newly created Employee account verified in the database through the Users API.

\- Mobile responsive testing completed successfully.

\- ESLint completed without errors.

\- Vite production build completed successfully (712 modules transformed).



\## 2. Backend Testing



\- Django system check passed with no issues.

\- Pytest: 38 tests passed, 0 failed.

\- JWT signing key warnings resolved by configuring a separate secure signing key.

\- PostgreSQL test database cleanup warning was not reproduced when running pytest with --reuse-db.



\## 3. Observations



\- Attendance duration sometimes displays 0h00m for sessions shorter than one minute. Investigation found this is due to duration being displayed in whole minutes.

\- Admin account creation API integration and testing completed successfully.

\- Backend tests completed successfully with no warnings using --reuse-db.

\## 4. Conclusion



Day 12 end-to-end testing completed successfully. Frontend and backend functionality were verified, and the Admin account creation integration was confirmed working. Remaining backend warnings are documented for follow-up.

