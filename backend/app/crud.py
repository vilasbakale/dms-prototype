from sqlmodel import select
from .models import User, Client, Case, Document, DocumentVersion
from .auth import get_password_hash
from sqlmodel import Session

def create_user(session: Session, email: str, password: str, full_name: str = None, role: str = "user"):
    hashed = get_password_hash(password)
    user = User(email=email, full_name=full_name, hashed_password=hashed, role=role)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

def get_user_by_email(session: Session, email: str):
    stmt = select(User).where(User.email == email)
    return session.exec(stmt).first()

def create_client(session: Session, name: str):
    c = Client(name=name)
    session.add(c)
    session.commit()
    session.refresh(c)
    return c

def create_case(session: Session, client_id: str, case_number: str = None, title: str = None):
    cs = Case(client_id=client_id, case_number=case_number, title=title)
    session.add(cs)
    session.commit()
    session.refresh(cs)
    return cs

def create_document(session: Session, case_id: str, title: str, doc_type: str = None, confidentiality: str = "Restricted", created_by: str = None):
    doc = Document(case_id=case_id, title=title, doc_type=doc_type, confidentiality=confidentiality, created_by=created_by)
    session.add(doc)
    session.commit()
    session.refresh(doc)
    return doc

def create_document_version(session: Session, document_id: str, version_no: int, filename: str, file_path: str, uploaded_by: str = None, change_notes: str = None):
    dv = DocumentVersion(document_id=document_id, version_no=version_no, filename=filename, file_path=file_path, uploaded_by=uploaded_by, change_notes=change_notes)
    session.add(dv)
    session.commit()
    session.refresh(dv)
    return dv

def get_latest_version_no(session: Session, document_id: str):
    stmt = select(DocumentVersion).where(DocumentVersion.document_id == document_id).order_by(DocumentVersion.version_no.desc())
    v = session.exec(stmt).first()
    return v.version_no if v else 0
