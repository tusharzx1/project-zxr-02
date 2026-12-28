import { initializeApp } from "https://www.gstatic.com/firebasejs/13.5.1/firebase-app.js";
import { getAnalytics, isSupported, logEvent } from "https://www.gstatic.com/firebasejs/13.5.1/firebase-analytics.js";
import { firebaseConfig } from "./firebase.config.js";

export const app = initializeApp(firebaseConfig);
let analyticsInstance = null;

isSupported()
  .then((supported) => {
    if (supported) analyticsInstance = getAnalytics(app);
  })
  .catch(() => {});

export function logMissionEvent(name, params = {}) {
  if (!analyticsInstance) return;
  try {
    logEvent(analyticsInstance, name, params);
  } catch {}
}
