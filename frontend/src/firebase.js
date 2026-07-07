// Import the functions you need from the SDKs you need
import { initializeApp } from "firebase/app";
import { getAnalytics } from "firebase/analytics";
import { getAuth } from 'firebase/auth';
// TODO: Add SDKs for Firebase products that you want to use
// https://firebase.google.com/docs/web/setup#available-libraries

// Your web app's Firebase configuration
// For Firebase JS SDK v7.20.0 and later, measurementId is optional
const firebaseConfig = {
  apiKey: "AIzaSyB1NpWy8xj_sTYZxvfU73MYQfTU4OcxPbA",
  authDomain: "aiincidentmanager.firebaseapp.com",
  projectId: "aiincidentmanager",
  storageBucket: "aiincidentmanager.firebasestorage.app",
  messagingSenderId: "26899587214",
  appId: "1:26899587214:web:fbd03861b56139ea1869df",
  measurementId: "G-EDVZJB7JD7"
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);
const analytics = getAnalytics(app);

export const auth = getAuth(app);