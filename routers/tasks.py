from datetime import datetime, date 
from fastapi import APIRouter, Depends, Request, Form, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import get_db
from models import Task, User

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# Prioritas tugas: Rendah, Sedang, Tinggi
PRIORITIES = ["Rendah", "Sedang", "Tinggi"]

# Fungsi Bantu
def get_user_or_404(db: Session, user_id: int):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User tidak ditemukan")
    return user

def parse_date(text: str):
    text = (text or "").strip()
    if not text:
        return None
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        return None
    
# Fungsi Lihat Daftar Tugas (Read)
# q = query string untuk pencarian, misal ?q=belajar
@router.get("/tasks/{user_id}", response_class=HTMLResponse)
def list_tasks(user_id: int, request: Request, q: str = "", filter: str = "semua", db: Session = Depends(get_db)):
    user = get_user_or_404(db, user_id)

    query = db.query(Task).filter(Task.user_id == user_id)

    # Pencarian Judul
    if q:
        query = query.filter(Task.title.ilike(f"%{q}%"))
    
    # Filter berdasarkan status
    if filter == "aktif":
        query = query.filter(Task.is_done == False)
    elif filter == "selesai":
        query = query.filter(Task.is_done == True)

    # Urutan: yang belum selesai dulu, lalu yang terbaru
    tasks = query.order_by(Task.is_done.asc(), Task.id.desc()).all()

    # Ringkasan di header
    total = db.query(Task).filter(Task.user_id == user_id).count()
    done = db.query(Task).filter(Task.user_id == user_id, Task.is_done == True).count()

    return templates.TemplateResponse(request, "tasks.html", {
        "user": user,
        "tasks": tasks,
        "priorities": PRIORITIES,
        "q": q,
        "filter": filter,
        "total": total,
        "done": done,
        "today": date.today(),
    })

# Fungsi Tambah Tugas (Create)
@router.post("/tasks/{user_id}/create")
def create_task(
    user_id: int,
    request: Request,
    title: str = Form(...),
    priority: str = Form("Sedang"),
    due_date: str = Form(""),
    db: Session = Depends(get_db),
):
    user = get_user_or_404(db, user_id)

    # Validasi input: Judul tidak boleh kosong
    if not title.strip():
        return RedirectResponse(url=f"/tasks/{user_id}?error=1", status_code=303)
    
    if priority not in PRIORITIES:
        priority = "Sedang"

    new_task = Task(
        user_id=user_id,
        title=title.strip(),
        priority=priority,
        due_date=parse_date(due_date),
        is_done=False,
    )
    db.add(new_task)
    db.commit()

    return RedirectResponse(url=f"/tasks/{user_id}?created=1", status_code=303)

# Fungsi Tandai Tugas Selesai (Update)
@router.post("/tasks/{user_id}/toggle/{task_id}")
def toggle_task(user_id: int, task_id: int, db: Session = Depends(get_db)):
    get_user_or_404(db, user_id)

    task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Tugas tidak ditemukan")
    
    task.is_done = not task.is_done
    db.commit()

    return RedirectResponse(url=f"/tasks/{user_id}", status_code=303)

# Form Edit Tugas
@router.get("/tasks/{user_id}/edit/{task_id}", response_class=HTMLResponse)
def edit_task_page(user_id: int, task_id: int, request: Request, db: Session = Depends(get_db)):
    user = get_user_or_404(db, user_id)

    task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Tugas tidak ditemukan")
    
    return templates.TemplateResponse(request, "task_edit.html", {
        "user": user,
        "task": task,
        "priorities": PRIORITIES,
    })

# Simpan Hasil Edit Tugas
@router.post("/tasks/{user_id}/edit/{task_id}")
def update_task(
    user_id: int,
    task_id: int,
    request: Request,
    title: str = Form(...),
    priority: str = Form("Sedang"),
    due_date: str = Form(""),
    db: Session = Depends(get_db),
):
    get_user_or_404(db, user_id)

    task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Tugas tidak ditemukan")
    
    if priority not in PRIORITIES:
        priority = "Sedang"

    task.title = title.strip()
    task.priority = priority
    task.due_date = parse_date(due_date)
    db.commit()

    return RedirectResponse(url=f"/tasks/{user_id}?updated=1", status_code=303)

# Hapus Tugas
@router.post("/tasks/{user_id}/delete/{task_id}")
def delete_task(user_id: int, task_id: int, db: Session = Depends(get_db)):
    get_user_or_404(db, user_id)

    task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Tugas tidak ditemukan")
    
    db.delete(task)
    db.commit()

    return RedirectResponse(url=f"/tasks/{user_id}?deleted=1", status_code=303)
    