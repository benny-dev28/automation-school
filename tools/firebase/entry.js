// Only the parts of Firebase the school uses. Built into docs/firebase.js, see README.md.
export { initializeApp } from 'firebase/app';
export { getAuth, GoogleAuthProvider, onAuthStateChanged, signInWithPopup, reauthenticateWithPopup, signOut, deleteUser } from 'firebase/auth';
export { getFirestore, collection, doc, getDoc, getDocs, setDoc, deleteDoc, query, where, serverTimestamp } from 'firebase/firestore/lite';
