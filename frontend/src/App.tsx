import {useState} from "react";
import Topbar from "./components/Topbar";
import Login from "./pages/Login";
import PatientHome from "./patient/PatientHome";
import DoctorHome from "./doctor/DoctorHome";
import PharmacyHome from "./pharmacy/PharmacyHome";
import AdminHome from "./admin/AdminHome";
import "./styles.css";
export default function App(){
 const [user,setUser]=useState<any>(()=>{const raw=localStorage.getItem("medicare_user");return raw?JSON.parse(raw):null});
 function login(u:any){localStorage.setItem("medicare_user",JSON.stringify(u));setUser(u)}
 function logout(){localStorage.removeItem("medicare_user");localStorage.removeItem("medicare_token");setUser(null)}
 return <><Topbar user={user} onLogout={logout}/>{!user?<Login onLogin={login}/>:<main className="shell">{user.role==="doctor"?<DoctorHome/>:user.role==="pharmacy"?<PharmacyHome/>:user.role==="admin"?<AdminHome/>:<PatientHome/>}<footer>© {new Date().getFullYear()} MediCare360 · Demo healthcare platform</footer></main>}</>;
}
