import React, { useState } from "react";
import LoginForm from "./components/LoginForm";
import AdminDashboard from "./components/AdminDashboard";

export default function App(){
  const [token, setToken] = useState(localStorage.getItem("token") || null);
  const [user, setUser] = useState(JSON.parse(localStorage.getItem("user") || "null"));

  if(!token){
    return <LoginForm onLogin={(t,u)=>{ setToken(t); setUser(u); localStorage.setItem("token", t); localStorage.setItem("user", JSON.stringify(u)); }} />
  }
  return <AdminDashboard token={token} user={user} onLogout={()=>{ localStorage.removeItem("token"); localStorage.removeItem("user"); setToken(null); setUser(null); }} />
}
