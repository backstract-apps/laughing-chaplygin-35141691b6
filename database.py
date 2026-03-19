

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-9a3697e7592249a4ba5ea617b1f1fb20-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzM5MTAyMDIsInAiOnsicm9hIjp7Im5zIjpbIjAxOWQwNTQ5LTg4MDEtN2EwMC1iMDdhLWYwMjc4ZjA5YjM3ZSJdfSwicnciOnsibnMiOlsiMDE5ZDA1NDktODgwMS03YTAwLWIwN2EtZjAyNzhmMDliMzdlIl19fSwicmlkIjoiN2YyOTIxMWQtYzAxYy00Y2ZhLThlYzQtYWFkMzk5Njg5NWFjIn0.NDCZpoL1s5Ir9Q9AuEZ5algz5fIzUtDMBLjdMf7WhEaSoOo6rYcGyHy2ddia84okP9AyRA8430GCi57K30lXCQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

