import os
from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlmodel import Session, select
from .deps import init_db, get_session
from . import crud, storage
from .auth import create_access_token, verify_password, get_current_user, admin_required
from typing import List

# ensure storage
storage.ensure_storage()
init_db()

app = FastAPI(title="DMS Prototype")

@app.post("/api/login")
def login(email: str = Form(...), password: str = Form(...), session: Session = Depends(get_session)):
    user = crud.get_user_by_email(session, email)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({"sub": user.id})
    return {"access_token": token, "token_type": "bearer", "user": {"id": user.id, "email": user.email, "role": user.role}}

# Admin: create user
@app.post("/api/admin/users", dependencies=[Depends(admin_required)])
def admin_create_user(email: str = Form(...), password: str = Form(...), full_name: str = Form(None), role: str = Form("user"), session: Session = Depends(get_session)):
    existing = crud.get_user_by_email(session, email)
    if existing:
        raise HTTPException(status_code=400, detail="User exists")
    user = crud.create_user(session, email, password, full_name, role)
    return {"id": user.id, "email": user.email, "role": user.role}

# Create client (admin)
@app.post("/api/clients", dependencies=[Depends(admin_required)])
def create_client(name: str = Form(...), session: Session = Depends(get_session)):
    c = crud.create_client(session, name)
    return c

# Create case (admin)
@app.post("/api/clients/{client_id}/cases", dependencies=[Depends(admin_required)])
def create_case(client_id: str, case_number: str = Form(None), title: str = Form(None), session: Session = Depends(get_session)):
    cs = crud.create_case(session, client_id, case_number, title)
    return cs

# Create document (user)
@app.post("/api/cases/{case_id}/documents")
def create_document(case_id: str, title: str = Form(...), doc_type: str = Form(None), confidentiality: str = Form("Restricted"), current_user=Depends(get_current_user), session: Session = Depends(get_session)):
    doc = crud.create_document(session, case_id, title, doc_type, confidentiality, created_by=current_user.id)
    return doc

# Upload new version
@app.post("/api/documents/{document_id}/upload")
def upload_version(document_id: str, file: UploadFile = File(...), change_notes: str = Form(None), current_user=Depends(get_current_user), session: Session = Depends(get_session)):
    # fetch document and case info
    doc = session.get(crud.Document, document_id) if False else session.exec(select(crud.Document).where(crud.Document.id==document_id)).first()
    if not doc:
        # alternative retrieval
        from .models import Document
        doc = session.get(Document, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    # get case and client for storage path
    from .models import Case, Client
    case = session.get(Case, doc.case_id)
    client = session.get(Client, case.client_id)
    # compute next version
    next_ver = crud.get_latest_version_no(session, document_id) + 1
    # determine file path
    file_content = file.file.read()
    safe_path = storage.get_doc_version_path(client.name, case.id, document_id, next_ver, file.filename)
    with open(safe_path, "wb") as f:
        f.write(file_content)
    dv = crud.create_document_version(session, document_id, next_ver, file.filename, safe_path, uploaded_by=current_user.id, change_notes=change_notes)
    return {"version": dv.version_no, "file": dv.filename, "path": dv.file_path}

# List document versions
@app.get("/api/documents/{document_id}/versions")
def list_versions(document_id: str, current_user=Depends(get_current_user), session: Session = Depends(get_session)):
    from .models import DocumentVersion
    stmt = select(DocumentVersion).where(DocumentVersion.document_id == document_id).order_by(DocumentVersion.version_no)
    rows = session.exec(stmt).all()
    return rows

# Download a version
@app.get("/api/versions/{version_id}/download")
def download_version(version_id: str, current_user=Depends(get_current_user), session: Session = Depends(get_session)):
    from .models import DocumentVersion
    v = session.get(DocumentVersion, version_id)
    if not v:
        raise HTTPException(status_code=404, detail="Version not found")
    return FileResponse(v.file_path, filename=v.filename)

# Basic listing endpoints for front-end
@app.get("/api/clients")
def list_clients(current_user=Depends(get_current_user), session: Session = Depends(get_session)):
    from .models import Client
    stmt = select(Client)
    return session.exec(stmt).all()

@app.get("/api/cases/{client_id}")
def list_cases(client_id: str, current_user=Depends(get_current_user), session: Session = Depends(get_session)):
    from .models import Case
    stmt = select(Case).where(Case.client_id == client_id)
    return session.exec(stmt).all()

@app.get("/api/documents/{case_id}")
def list_documents(case_id: str, current_user=Depends(get_current_user), session: Session = Depends(get_session)):
    from .models import Document
    stmt = select(Document).where(Document.case_id == case_id)
    return session.exec(stmt).all()
