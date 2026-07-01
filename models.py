# ============================================================
# models.py
# File ini mendefinisikan "bentuk" tabel di database kita.
# Satu class = satu tabel. Ini yang disebut ORM (Object Relational Mapper):
# kita tulis class Python, SQLAlchemy yang urus SQL-nya.
# ============================================================

from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

# Class User merepresentasikan tabel bernama "users" di database.
# Setiap atribut (id, username, dll) = satu kolom di tabel.
class User(Base):

    # __tablename__ menentukan nama tabel di database
    __tablename__ = "users"

    # Column(Integer, primary_key=True) → kolom angka, ID unik tiap user
    # index=True supaya pencarian berdasarkan ID lebih cepat
    id = Column(Integer, primary_key=True, index=True)

    # Column(String) → kolom teks
    # unique=True → tidak boleh ada username yang sama
    # index=True → pencarian username lebih cepat
    username = Column(String, unique=True, index=True, nullable=False)

    # Email juga harus unik, tidak boleh ada yang sama
    email = Column(String, unique=True, index=True, nullable=False)

    # Password disimpan plain text (teks biasa) untuk tujuan pembelajaran.
    # CATATAN PENTING: Di aplikasi nyata, password HARUS di-hash!
    # Materi hashing akan dibahas di modul Kriptografi nanti.
    password = Column(String, nullable=False)

    # Nama lengkap user, boleh kosong (nullable=True adalah default)
    full_name = Column(String, nullable=True)

    # Nama file foto profil. Kosong kalau belum upload.
    photo = Column(String, nullable=True)

    # Relasi ke daftar Tugas
    tasks = relationship(
        "Task",
        back_populates="owner",
        cascade="all, delete-orphan"  # hapus semua tugas kalau user dihapus
    )

# Class Task merepresentasikan tabel bernama "tasks" di database.
class Task(Base):

    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)

    #Foreign key ke tabel users. Setiap tugas harus punya pemilik (user).
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # Judul tugas, tidak boleh kosong
    title = Column(String, nullable=False)

    # Prioritas tugas: 1 = Rendah, 2 = Sedang, 3 = Tinggi
    priority = Column(String, nullable=False, default="Sedang")

    # Status tugas: True = selesai, False = belum selesai
    is_done = Column(Boolean, nullable=False, default=False)

    # Tenggat waktu tugas, boleh kosong (nullable=True)
    due_date = Column(Date, nullable=True)

    # Waktu Tugas dibuat, otomatis diisi saat record dibuat
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Relasi ke pemilik tugas (User)
    owner = relationship("User", back_populates="tasks")