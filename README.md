# Swastik Education – Cross-platform Coaching Management App

A single Expo/React Native codebase for **Android, iPhone/iPad and laptop/desktop web**, backed by FastAPI + MongoDB.

## Platforms

- **Android:** Expo Go during development; APK/AAB can be built with EAS.
- **iPhone/iPad:** Expo Go during development; App Store/TestFlight builds can be made with EAS. A paid Apple Developer account is required for App Store/TestFlight distribution.
- **Laptop/Desktop:** Expo Web runs the same UI in a browser (Chrome/Edge/Safari/Firefox).

The app keeps the same authentication, roles and backend API across all three platforms.

## Roles
- **Admin:** students, teachers, admission enquiries, notices, timetable, attendance and academic management.
- **Teacher:** students, attendance, tests/results, homework, study material, timetable and notices.
- **Student:** attendance, fees/status, timetable, tests/results, homework, study material and notices.
- **Parent:** linked child's attendance, academic information, homework, materials, tests/results and notices.

## What is completed
- JWT authentication with role checks.
- Student/parent access is restricted to the linked student where applicable.
- Admin and teacher forms for core academic operations.
- Admin student/teacher management and enquiry view.
- Attendance marking for a class.
- Test creation and result entry.
- Homework, material, timetable and notice publishing.
- Student/parent read-only learning views.
- Optional Razorpay endpoints remain in the backend, but **payment is not required for the core app** and there is no payment UI in the current frontend.
- Responsive layouts that work on phone screens and wider laptop browsers.
- Platform-aware API URL with `EXPO_PUBLIC_API_URL` override.

## Demo accounts
Demo seeding is intentionally **off by default**.

To enable the sample accounts for local testing, set `SEED_DEMO=true` in `backend/.env`:
- Admin: `admin@swastik.edu` / `admin123`
- Teacher: `priya@swastik.edu` / `teacher123`
- Student: `arjun@swastik.edu` / `student123`
- Parent: `parent@swastik.edu` / `parent123`

Do not use these passwords in production.

## Backend
1. Copy `backend/.env.example` to `backend/.env`.
2. Set a strong random `JWT_SECRET` and your MongoDB connection.
3. For production, set `CORS_ORIGINS` to the actual frontend origin(s), not `*`.
4. Install dependencies:
   `pip install -r backend/requirements.txt`
5. Run:
   `uvicorn backend.server:app --reload --host 0.0.0.0 --port 8000`

## Frontend – local development

1. `cd frontend`
2. `npm install`
3. Optionally copy `.env.example` to `.env` and set `EXPO_PUBLIC_API_URL`.
4. `npx expo start`

### Android phone
Use Expo Go and scan the QR code. If the phone is on the same Wi-Fi as the computer, set:
`EXPO_PUBLIC_API_URL=http://YOUR_COMPUTER_LAN_IP:8000/api`

### Android emulator
Default is `http://10.0.2.2:8000/api` when no public API URL is set.

### iPhone/iPad
Use Expo Go and scan the QR code. For a physical iPhone/iPad, use the computer's LAN IP for the API URL, e.g.:
`EXPO_PUBLIC_API_URL=http://192.168.1.10:8000/api`

### Laptop/desktop
Run:
`npm run web`

The browser uses `http://localhost:8000/api` by default, or the value of `EXPO_PUBLIC_API_URL`.

## Production builds

Install EAS CLI, log in to your Expo account, then from `frontend/`:

- Android preview APK: `eas build --platform android --profile preview`
- Android production: `eas build --platform android --profile production`
- iOS production: `eas build --platform ios --profile production`
- Both: `eas build --platform all --profile production`

For production builds, set `EXPO_PUBLIC_API_URL` to the HTTPS URL of the deployed FastAPI backend before building.

## Free/local-first deployment path
- MongoDB Atlas free tier (where available) for the database.
- A free/low-cost backend host can run FastAPI; alternatively keep the backend on a local machine during development.
- The web build can be hosted as static files on a static hosting service.
- Expo can run the mobile client without a paid app-store account during development.

Before production, configure a strong JWT secret, restricted CORS, real user passwords, backups and HTTPS.

## Payment
Payment is deliberately optional. The app can operate with offline/manual fee records. If Razorpay is added later, configure its secrets only on the backend and add a proper checkout + webhook flow.
