import { HeartPulse, LogOut } from "lucide-react";
export default function Topbar({user, onLogout}: {user: any; onLogout: () => void}) {
  return <header className="topbar"><div className="brand"><HeartPulse/> MediCare<span>360</span></div>
    <div className="userbox">{user ? <><span>{user.full_name} · {user.role}</span><button className="iconbtn" onClick={onLogout} title="Log out"><LogOut size={18}/></button></> : <span>Healthcare, simplified</span>}</div>
  </header>;
}
