import { useState } from "react";
import { api } from "../services/api";
export default function Login({onLogin}: {onLogin:(data:any)=>void}) {
 const [mode,setMode]=useState<"login"|"register">("login"), [name,setName]=useState(""), [email,setEmail]=useState(""), [password,setPassword]=useState(""), [role,setRole]=useState("patient"), [error,setError]=useState("");
 async function submit(e:React.FormEvent){e.preventDefault();setError("");try{
  if(mode==="register") { await api("/auth/register",{method:"POST",body:JSON.stringify({full_name:name,email,password,role})}); if(role==="pharmacy"){setMode("login");setError("Pharmacy created. Ask the administrator to approve your account before signing in.");return;} }
  const data=await api<any>("/auth/login",{method:"POST",headers:{"Content-Type":"application/x-www-form-urlencoded"},body:new URLSearchParams({username:email,password})});
  localStorage.setItem("medicare_token",data.access_token);onLogin(data.user);
 }catch(err){setError((err as Error).message)}}
 return <main className="authwrap"><form className="authcard" onSubmit={submit}><div className="eyebrow">MEDICARE360 · CARE PLATFORM</div><h1>{mode==="login"?"Welcome back":"Create your account"}</h1><p className="muted">Appointments and pharmacy services in one place. Create a patient, doctor or pharmacy account.</p>
 {mode==="register"&&<><label>Full name<input required value={name} onChange={e=>setName(e.target.value)}/></label><label>Account type<select value={role} onChange={e=>setRole(e.target.value)}><option value="patient">Patient</option><option value="doctor">Doctor</option><option value="pharmacy">Pharmacy</option></select></label></>}
 <label>Email<input type="email" required value={email} onChange={e=>setEmail(e.target.value)}/></label><label>Password<input type="password" minLength={8} required value={password} onChange={e=>setPassword(e.target.value)}/></label>
 {error&&<p className="error">{error}</p>}<button className="primary full">{mode==="login"?"Sign in":"Create account"}</button>
 <p className="switch">{mode==="login"?"New to MediCare360?":"Already registered?"} <button type="button" onClick={()=>setMode(mode==="login"?"register":"login")}>{mode==="login"?"Create account":"Sign in"}</button></p>
 </form></main>;
}
