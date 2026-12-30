// Signing in, and the place where each learner's progress is kept.
// Everything here talks to Firebase. The rest of the site only uses the functions below.
import {
  initializeApp, getAuth, GoogleAuthProvider, onAuthStateChanged, signInWithPopup, reauthenticateWithPopup, signOut, deleteUser,
  getFirestore, collection, doc, getDoc, getDocs, setDoc, deleteDoc, query, where, serverTimestamp
} from './firebase.js';

// These values only say which Firebase project this is. They are not secret.
// What each person may read or write is decided by the rules in firestore.rules.
const app = initializeApp({
  apiKey: 'AIzaSyDa1_j8JI2A2BziwmkNQhEAO_K6t_du1_k',
  authDomain: 'automation-school-6e9d2.firebaseapp.com',
  projectId: 'automation-school-6e9d2',
  storageBucket: 'automation-school-6e9d2.firebasestorage.app',
  messagingSenderId: '945567349673',
  appId: '1:945567349673:web:82f2b0e73c20af445a62b8'
});
const auth = getAuth(app), db = getFirestore(app), google = new GoogleAuthProvider();
google.setCustomParameters({ prompt: 'select_account' });      // on a shared computer, always ask which account
const progress = uid => collection(db, 'learners', uid, 'progress');

export const watch = tell => onAuthStateChanged(auth, u => tell(u && { uid: u.uid, name: u.displayName || '', email: u.email || '' }));
export const enter = () => signInWithPopup(auth, google);
export const leave = () => signOut(auth);

export async function load(uid) {
  const found = await getDocs(progress(uid));
  return Object.fromEntries(found.docs.map(d => [d.id, d.data()]));
}
// Replaces only the fields that changed, so two devices do not wipe each other's work.
export const write = (uid, id, change) => setDoc(doc(progress(uid), id), change, { mergeFields: Object.keys(change) });

// A short summary beside each learner's progress, so a teacher's list does not have to open every lesson.
export const summary = (uid, facts) => setDoc(doc(db, 'learners', uid), facts);

// For teachers. The rules refuse these to everyone else, whatever the page shows.
export const isTeacher = uid => getDoc(doc(db, 'teachers', uid)).then(d => d.exists(), () => false);
export const students = async () => (await getDocs(collection(db, 'learners'))).docs.map(d => ({ ...d.data(), uid: d.id }));

// Certificates. Anyone can open one if they know its number, so that a client or employer can check it.
const mine = uid => getDocs(query(collection(db, 'certificates'), where('uid', '==', uid)));
const facts = d => ({ ...d.data(), number: d.id, at: d.data().at?.toMillis?.() || 0 });
export const certificate = async number => { const d = await getDoc(doc(db, 'certificates', number)); return d.exists() ? facts(d) : null; };
export async function issue(uid, number, about) {      // at most one for each course: asking again returns the first one
  const had = (await mine(uid)).docs.map(facts).find(c => c.course === about.course);
  if (had) return had;
  await setDoc(doc(db, 'certificates', number), { ...about, uid, at: serverTimestamp() });
  return certificate(number);
}
export const withdraw = number => deleteDoc(doc(db, 'certificates', number));   // the rules allow this for teachers

export async function remove() {             // the learner confirms with Google first, then everything goes
  const u = auth.currentUser;
  await reauthenticateWithPopup(u, google);
  const all = await getDocs(progress(u.uid));
  await Promise.all(all.docs.map(d => deleteDoc(d.ref)));
  await deleteDoc(doc(db, 'learners', u.uid));
  const certificates = await mine(u.uid).catch(e => { if (e.code === 'permission-denied') return { docs: [] }; throw e; });
  await Promise.all(certificates.docs.map(d => deleteDoc(d.ref)));
  await deleteUser(u);
}
