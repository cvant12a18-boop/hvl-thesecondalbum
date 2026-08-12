import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.hvl.player',
  appName: 'HVL Web Player',
  webDir: '.',
  bundledWebRuntime: false,
  server: {
    androidScheme: 'https',
    cleartext: true,
  },
  ios: {
    scheme: 'HVLWebPlayer',
  },
};

export default config;
