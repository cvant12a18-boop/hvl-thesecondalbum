# HVL Web Player - Capacitor iPhone wrapper

This project is prepared to be wrapped as an iPhone app using Capacitor.

## Requirements

- Node.js + npm
- Xcode (for iPhone/macOS only)

## Setup

1. Install dependencies:
   npm install

2. Add the iOS app project:
   npx cap add ios

3. Sync web assets into the native app:
   npx cap sync ios

4. Open in Xcode:
   npx cap open ios

5. In Xcode, select your team, sign the app, and run it on a simulator or device.

## Notes

- The web app lives in the project root so Capacitor can package it directly.
- On iPhone, real background audio is still limited by iOS Safari/Capacitor behavior unless you add a native background audio plugin.
- If you want the strongest background playback, you should add a native audio plugin later.

## Common commands

- npm run add:ios
- npm run sync
- npm run open:ios
