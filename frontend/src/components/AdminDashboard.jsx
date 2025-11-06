import React, { useEffect, useState } from "react";

export default function AdminDashboard({ token, user, onLogout }){
  const [clients, setClients] = useState([]);
  const [newClient, setNewClient] = useState("");
  const [selectedClient, setSelectedClient] = useState(null);
  const [cases, setCases] = useState([]);
  const [newCaseTitle, setNewCaseTitle] = useState("");
  const [caseId, setCaseId] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [file, setFile] = useState(null);
  const [selectedDoc, setSelectedDoc] = useState(null);
  const [docTitle, setDocTitle] = useState("");

  const hdr = { "Authorization": `Bearer ${token}` };

  useEffect(()=>{
    fetchClients();
  },[]);

  async function fetchClients(){
    const res = await fetch("http://localhost:8000/api/clients", { headers: hdr });
    if(res.ok){ setClients(await res.json()); }
  }

  async function createClient(){
    const form = new FormData(); form.append("name", newClient);
    const res = await fetch("http://localhost:8000/api/clients", { method: "POST", headers: hdr, body: form });
    if(res.ok){ setNewClient(""); fetchClients(); }
  }

  async function fetchCases(client_id){
    const res = await fetch(`http://localhost:8000/api/cases/${client_id}`, { headers: hdr });
    if(res.ok){ setCases(await res.json()); }
  }

  async function createCase(){
    const form = new FormData(); form.append("case_number",""); form.append("title", newCaseTitle);
    const res = await fetch(`http://localhost:8000/api/clients/${selectedClient}/cases`, { method: "POST", headers: hdr, body: form });
    if(res.ok){ setNewCaseTitle(""); fetchCases(selectedClient); }
  }

  async function createDocument(){
    const form = new FormData(); form.append("title", docTitle);
    const res = await fetch(`http://localhost:8000/api/cases/${caseId}/documents`, { method: "POST", headers: hdr, body: form });
    if(res.ok){ setDocTitle(""); fetchDocuments(caseId); }
  }

  async function fetchDocuments(case_id){
    const res = await fetch(`http://localhost:8000/api/documents/${case_id}`, { headers: hdr });
    if(res.ok){ setDocuments(await res.json()); }
  }

  async function uploadVersion(document_id){
    if(!file) return alert("choose file");
    const form = new FormData(); form.append("file", file); form.append("change_notes", "Uploaded from UI");
    const res = await fetch(`http://localhost:8000/api/documents/${document_id}/upload`, { method: "POST", headers: hdr, body: form });
    if(res.ok){ alert("uploaded"); fetchDocuments(caseId); }
    else { alert("upload failed"); }
  }

  return (
    <div style={{ padding: 20 }}>
      <div style={{ display: "flex", justifyContent: "space-between" }}>
        <h2>Admin Dashboard — {user?.email}</h2>
        <button onClick={onLogout}>Logout</button>
      </div>

      <section style={{ borderTop: "1px solid #ccc", paddingTop: 12 }}>
        <h3>Clients</h3>
        <input placeholder="New client name" value={newClient} onChange={e=>setNewClient(e.target.value)} />
        <button onClick={createClient}>Create Client</button>
        <ul>
          {clients.map(c => <li key={c.id}>
            <button onClick={()=>{ setSelectedClient(c.id); fetchCases(c.id); }}>{c.name}</button>
          </li>)}
        </ul>
      </section>

      {selectedClient && <section>
        <h3>Cases for selected client</h3>
        <input placeholder="Case title" value={newCaseTitle} onChange={e=>setNewCaseTitle(e.target.value)} />
        <button onClick={createCase}>Create Case</button>
        <ul>
          {cases.map(cs => <li key={cs.id}>
            <button onClick={()=>{ setCaseId(cs.id); fetchDocuments(cs.id); }}>{cs.title || cs.case_number || cs.id}</button>
          </li>)}
        </ul>
      </section>}

      {caseId && <section>
        <h3>Documents in case</h3>
        <input placeholder="Document title" value={docTitle} onChange={e=>setDocTitle(e.target.value)} />
        <button onClick={createDocument}>Create Document</button>
        <ul>
          {documents.map(d => <li key={d.id}>
            <div><strong>{d.title}</strong> ({d.doc_type})</div>
            <div>
              <input type="file" onChange={e=>setFile(e.target.files[0])} />
              <button onClick={()=>uploadVersion(d.id)}>Upload New Version</button>
            </div>
          </li>)}
        </ul>
      </section>}
    </div>
  );
}
