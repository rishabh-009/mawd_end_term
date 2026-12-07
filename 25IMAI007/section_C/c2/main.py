import hashlib
import os
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, Field

DATABASE = "shop.db"


SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
ALGORITHM = "HS256"

app = FastAPI(title="Book Store API")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login", auto_error=False)


class RegisterUser(BaseModel):
    username: str
    password: str = Field(min_length=6)


class Book(BaseModel):
    title: str
    author: str
    price: float = Field(gt=0)


def CreateConnection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    return conn


def HashPassword(password):
    salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100000)

    return "$".join((salt, hashed.hex()))


def VerifyPassword(password, saved):
    try:
        salt, hashed = saved.split("$")

        new_hash = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100000)

        return secrets.compare_digest(new_hash.hex(), hashed)
    except (ValueError, AttributeError):
        return False


def InitializeDatabase():
    conn = CreateConnection()


    try:
        conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL UNIQUE, password TEXT NOT NULL, role TEXT NOT NULL)")

        conn.execute("CREATE TABLE IF NOT EXISTS books (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, author TEXT NOT NULL, price REAL NOT NULL)")


        admin = conn.execute("SELECT id FROM users WHERE username = ?", ("admin",)).fetchone()

        if admin is None:
            conn.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", ("admin", HashPassword("admin123"), "admin"))

        conn.commit()

    finally:
        conn.close()


def CreateToken(username, role):
    data = {
        "sub": username,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
    }

    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)


def GetCurrentUser(token: str = Depends(oauth2_scheme)):
    error = HTTPException(
        status_code=401, detail="Missing, invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if token is None:
        raise error


    try:
        payload = jwt.decode(
            token, SECRET_KEY, algorithms=[ALGORITHM],
            options={"require": ["sub", "role", "exp"]},
        )
        username = payload.get("sub")
        role = payload.get("role")

        if not username or not isinstance(role, str) or not role:
            raise error

        return {"username": username, "role": role}
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired", headers={"WWW-Authenticate": "Bearer"})
    except jwt.InvalidTokenError:
        raise error


def AdminOnly(user: dict = Depends(GetCurrentUser)):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admins only")

    return user


@app.post("/register", status_code=201)
def Register(user: RegisterUser):
    conn = CreateConnection()


    try:
        cursor = conn.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (user.username, HashPassword(user.password), "student"))

        conn.commit()

        return {"id": cursor.lastrowid, "username": user.username, "role": "student"}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Username already exists")

    finally:
        conn.close()


@app.post("/login")
def Login(form: OAuth2PasswordRequestForm = Depends()):
    conn = CreateConnection()


    try:
        user = conn.execute("SELECT * FROM users WHERE username = ?", (form.username,)).fetchone()

    finally:
        conn.close()


    if user is None or not VerifyPassword(form.password, user["password"]):
        raise HTTPException(status_code=401, detail="Wrong username or password")

    return {"access_token": CreateToken(user["username"], user["role"]), "token_type": "bearer"}


@app.get("/books")
def GetBooks(user: dict = Depends(GetCurrentUser)):
    conn = CreateConnection()


    try:
        rows = conn.execute("SELECT * FROM books ORDER BY id").fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


@app.post("/books", status_code=201)
def AddBook(book: Book, user: dict = Depends(AdminOnly)):
    conn = CreateConnection()


    try:
        cursor = conn.execute("INSERT INTO books (title, author, price) VALUES (?, ?, ?)", (book.title, book.author, book.price))

        conn.commit()

        return {"id": cursor.lastrowid, **book.model_dump()}

    finally:
        conn.close()


@app.put("/books/{book_id}")
def UpdateBook(book_id: int, book: Book, user: dict = Depends(AdminOnly)):
    conn = CreateConnection()


    try:
        cursor = conn.execute("UPDATE books SET title = ?, author = ?, price = ? WHERE id = ?", (book.title, book.author, book.price, book_id))

        conn.commit()

        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Book not found")

        return {"id": book_id, **book.model_dump()}

    finally:
        conn.close()


@app.delete("/books/{book_id}")
def DeleteBook(book_id: int, user: dict = Depends(AdminOnly)):
    conn = CreateConnection()


    try:
        cursor = conn.execute("DELETE FROM books WHERE id = ?", (book_id,))

        conn.commit()

        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Book not found")

        return {"message": "Book deleted"}

    finally:
        conn.close()


InitializeDatabase()
