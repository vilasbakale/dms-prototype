import React, { useState } from "react";

export default function LoginForm({ onLogin }){
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    const form = new FormData();
    form.append("email", email);
    form.append("password", password);
    const res = await fetch("http://localhost:8000/api/login", { method: "POST", body: form });
    if(!res.ok){ setErr("Login failed"); return; }
    const data = await res.json();
    onLogin(data.access_token, data.user);
  }

  return (
    <div style={{ padding: 20 }}>
      <h2>Admin Login</h2>
      <form onSubmit={submit}>
        <div><input placeholder="email" value={email} onChange={e=>setEmail(e.target.value)} /></div>
        <div><input placeholder="password" type="password" value={password} onChange={e=>setPassword(e.target.value)} /></div>
        <button>Login</button>
      </form>
      <div style={{color:"red"}}>{err}</div>
    </div>
  )
}
