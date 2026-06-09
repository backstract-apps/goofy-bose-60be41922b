

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-bab43e36a83b47f5820281ebbaf855f8-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA4Mzk4MDEsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVhMjUyLWQ5MDEtNzIyZC04MzNjLTdkNjIzZjJiNDg3ZSJdfSwicnciOnsibnMiOlsiMDE5ZWEyNTItZDkwMS03MjJkLTgzM2MtN2Q2MjNmMmI0ODdlIl19fSwicmlkIjoiOTUwZjBkMDQtZDJmYS00ZWNjLWIyZjEtMDZiZmU1YzYyNGZlIn0.HmydfPQOrmbhpnaeVBtwk2vx24ecB9Z1fN5pHXPvOhISz_XKCbLx_eb_ifYxbK7FtCkDdILTNNWxEfbVoZOnDg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

