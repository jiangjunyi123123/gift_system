import type { CapacitorConfig } from '@capacitor/cli'
import { KeyboardResize, KeyboardStyle } from '@capacitor/keyboard'

const config: CapacitorConfig = {
  appId: 'com.gift.system',
  appName: '吾悦有礼',
  webDir: 'dist',
  bundledWebRuntime: false,
  plugins: {
    StatusBar: {
      style: 'light',
      backgroundColor: '#4f46e5'
    },
    SplashScreen: {
      launchShowDuration: 1500,
      launchAutoHide: true,
      backgroundColor: '#4f46e5',
      androidSplashResourceName: 'splash',
      androidScaleType: 'CENTER_CROP',
      showSpinner: false
    },
    Keyboard: {
      resize: KeyboardResize.Body,
      style: KeyboardStyle.Light,
      resizeOnFullScreen: true
    }
  },
  android: {
    allowMixedContent: true,
    backgroundColor: '#4f46e5'
  },
  server: {
    url: 'http://192.168.141.160:5173',
    cleartext: true,
    allowNavigation: [
      '192.168.141.160',
      '192.168.141.160:8000',
      'http://192.168.141.160',
      'http://192.168.141.160:8000',
      'http://192.168.141.160:5173'
    ]
  }
}

export default config