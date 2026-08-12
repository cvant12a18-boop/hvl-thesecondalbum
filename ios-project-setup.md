# HVL iPhone App Setup

## 1. Install Cap

Run on a Mac:

```bash
cd "/path/to/HVL Web Player"
npm install
npx cap add ios
npx cap sync ios
npx cap open ios
```

## 2. Enable background audio in Xcode

Open the iOS project in Xcode:
- Select the app target
- Go to Signing & Capabilities
- Add Background Modes
- Enable Audio

## 3. AppDelegate

Replace the generated AppDelegate.swift with the one in this folder or add the setupAudioSession method.

## 4. Important note

This gives the app a much better chance to keep audio running while the phone screen is off, but iOS still imposes strict limits on web audio in background. The best result is from a native iOS wrapper with audio session enabled.
