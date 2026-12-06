import {useEffect,useRef,useState,type FormEvent} from 'react';
import {Link,useLocation,useNavigate,useSearchParams} from 'react-router-dom';
import {loginAccount,registerAccount,resendVerification,verifyEmail} from './api';
import {useAuth} from './AuthContext';

const input='mt-2 min-h-12 w-full rounded-xl border border-slate-300 bg-white px-4';
const button='min-h-12 w-full rounded-xl bg-leaf px-5 font-semibold text-white disabled:opacity-50';

export function AuthPage({mode}:{mode:'login'|'register'}){
 const navigate=useNavigate();
 const location=useLocation();
 const {refresh,user}=useAuth();
 const registrationRedirect=useRef(false);
 const [email,setEmail]=useState('');
 const [password,setPassword]=useState('');
 const [busy,setBusy]=useState(false);
 const [error,setError]=useState('');
 const [message,setMessage]=useState('');
 const [needsVerification,setNeedsVerification]=useState(false);
 const isRegister=mode==='register';
 useEffect(()=>{if(user&&!registrationRedirect.current)navigate('/b',{replace:true})},[user,navigate]);
 const submit=async(e:FormEvent)=>{
  e.preventDefault();setBusy(true);setError('');setMessage('');setNeedsVerification(false);
  try{
   if(isRegister){const result=await registerAccount(email,password);setPassword('');registrationRedirect.current=true;if(result.user)await refresh();navigate('/b/welcome',{replace:true,state:{email,accountReady:!!result.user,verificationPending:!result.user,message:result.message}})}
   else{await loginAccount(email,password);await refresh();const from=(location.state as {from?:string}|null)?.from;navigate(from||'/b',{replace:true})}
  }catch(err){const text=(err as Error).message;setError(text);setNeedsVerification(text.toLowerCase().includes('confirm your email'))}
  finally{setBusy(false)}
 };
 const resend=async()=>{setBusy(true);setError('');setMessage('');try{const result=await resendVerification(email);setMessage(result.message)}catch(err){setError((err as Error).message)}finally{setBusy(false)}};
 return <main className="mx-auto flex min-h-screen max-w-md flex-col justify-center px-5 py-10 text-ink">
  <Link to="/b" className="mb-6 text-sm font-semibold text-leaf">← CookAI</Link>
  <section className="rounded-3xl bg-white p-6 shadow-soft sm:p-8">
   <p className="text-xs font-bold uppercase tracking-[.18em] text-leaf">Your cooking account</p>
   <h1 className="mt-3 text-3xl font-bold">{isRegister?'Create account':'Welcome back'}</h1>
   <p className="mt-2 text-slate-600">{isRegister?'Confirm your email before signing in.':'Sign in with your verified email address.'}</p>
   <form onSubmit={submit} className="mt-6 space-y-4">
    <label className="block text-sm font-semibold">Email<input className={input} type="email" autoComplete="email" required maxLength={254} value={email} onChange={e=>setEmail(e.target.value)}/></label>
    <label className="block text-sm font-semibold">Password<input className={input} type="password" autoComplete={isRegister?'new-password':'current-password'} required minLength={isRegister?12:1} maxLength={128} value={password} onChange={e=>setPassword(e.target.value)}/>{isRegister&&<span className="mt-1 block text-xs font-normal text-slate-500">Use at least 12 characters.</span>}</label>
    {error&&<p role="alert" className="rounded-xl bg-red-50 p-3 text-sm text-red-800">{error}</p>}
    {message&&<p role="status" className="rounded-xl bg-green-50 p-3 text-sm text-green-900">{message}</p>}
    <button className={button} disabled={busy}>{busy?'Please wait…':isRegister?'Create account':'Sign in'}</button>
   </form>
   {needsVerification&&<button onClick={resend} disabled={busy} className="mt-3 min-h-11 w-full rounded-xl border border-leaf font-semibold text-leaf disabled:opacity-50">Resend verification email</button>}
   <p className="mt-5 text-center text-sm text-slate-600">{isRegister?'Already have an account? ':'New to CookAI? '}<Link className="font-semibold text-leaf underline" to={isRegister?'/login':'/register'}>{isRegister?'Sign in':'Create account'}</Link></p>
  </section>
 </main>;
}

export function RegistrationSuccessPage(){
 const location=useLocation();
 const {user}=useAuth();
 const state=location.state as {email?:string;accountReady?:boolean;verificationPending?:boolean;message?:string}|null;
 const accountReady=state?.accountReady??!!user;
 return <main className="mx-auto flex min-h-screen max-w-md flex-col justify-center px-5 py-10 text-ink">
  <section className="rounded-3xl bg-white p-7 text-center shadow-soft">
   <div className="text-4xl" aria-hidden="true">{accountReady?'✓':'✉️'}</div>
   <p className="mt-4 text-xs font-bold uppercase tracking-[.18em] text-leaf">CookAI account</p>
   <h1 className="mt-2 text-3xl font-bold">{accountReady?'Your account is ready':'Check your email'}</h1>
   <p className="mt-3 text-slate-600">{accountReady?'Your registration is complete. Continue to CookAI to find and save recipes.':`If ${state?.email||'your email address'} can be registered, we’ll send a confirmation link. Confirm your email before signing in.`}</p>
   {!accountReady&&state?.message&&<p role="status" className="mt-3 rounded-xl bg-green-50 p-3 text-sm text-green-900">{state.message}</p>}
   {accountReady?<Link to="/b" className="mt-6 inline-flex min-h-12 items-center justify-center rounded-xl bg-leaf px-6 font-semibold text-white">Continue to CookAI</Link>:<Link to="/login" className="mt-6 inline-flex min-h-12 items-center justify-center rounded-xl bg-leaf px-6 font-semibold text-white">Go to sign in</Link>}
   <Link to="/b" className="mt-4 flex min-h-10 items-center justify-center text-sm font-semibold text-leaf underline">Browse recipes</Link>
  </section>
 </main>;
}

export function VerifyEmailPage(){
 const [params]=useSearchParams();
 const navigate=useNavigate();
 const {refresh}=useAuth();
 const [message,setMessage]=useState('Confirming your email…');
 const [error,setError]=useState(false);
 const started=useRef(false);
 useEffect(()=>{
  if(started.current)return;
  started.current=true;
  const token=params.get('token');
  if(!token){setError(true);setMessage('This verification link is invalid. Request a new one by registering or signing in.') ;return}
  let active=true;
  verifyEmail(token).then(async verifiedUser=>{await refresh();if(active)navigate('/b/welcome',{replace:true,state:{email:verifiedUser.email,accountReady:true}})})
   .catch(err=>{if(active){setError(true);setMessage((err as Error).message)}});
  return()=>{active=false};
 },[params,refresh,navigate]);
 return <main className="mx-auto flex min-h-screen max-w-md flex-col justify-center px-5 py-10 text-ink"><section className="rounded-3xl bg-white p-7 text-center shadow-soft"><div className="text-4xl" aria-hidden="true">{error?'✉️':'✓'}</div><h1 className="mt-4 text-2xl font-bold">{error?'Email confirmation':'Confirming your email'}</h1><p role={error?'alert':'status'} className="mt-3 text-slate-600">{message}</p>{error&&<Link to="/login" className="mt-5 inline-flex min-h-11 items-center font-semibold text-leaf underline">Return to sign in</Link>}</section></main>;
}
