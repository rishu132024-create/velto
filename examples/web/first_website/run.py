
from pathlib import Path
import sys
import sqlite3

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from velto_web.server import VeltoServer
from velto_web.response import Response
from velto_web.templates import TemplateEngine
from velto_web.database import Database
from velto_web.validation import validate

PROJECT = Path(__file__).resolve().parent

app = VeltoServer(
    host="127.0.0.1",
    port=8000,
    public_dir=str(PROJECT / "public")
)

templates = TemplateEngine(str(PROJECT / "templates"))

db = Database(str(PROJECT / "velto.db"))

db.create_table("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    age INTEGER NOT NULL
)
""")


@app.get("/")
def home(request):
    return Response.html(
        templates.render("home.html", {
            "title": "Velto Web",
            "name": "Velto",
            "message": "Welcome to Velto Web Development!"
        })
    )


@app.get("/api/hello")
def hello(request):
    return Response.json({
        "success": True,
        "message": "Hello from Velto Backend!"
    })


@app.get("/api/search")
def search(request):
    query = request.get_query("q", "")

    return Response.json({
        "success": True,
        "query": query,
        "message": "Search completed"
    })


@app.get("/users/{user_id}")
def user_page(request):
    user_id = request.params["user_id"]

    return Response.json({
        "message": "User page",
        "user_id": user_id
    })


@app.get("/products/{product_id}")
def product_page(request):
    product_id = request.params["product_id"]

    return Response.json({
        "message": "Product page",
        "product_id": product_id
    })


@app.get("/register")
def register_page(request):
    return Response.html(
        templates.render("register.html")
    )


@app.post("/register")
def register_user(request):
    try:
        data = request.form()

        cleaned, errors = validate(data, {
            "name": [
                ("required",),
                ("min", 2),
                ("max", 50)
            ],
            "email": [
                ("required",),
                ("email",)
            ],
            "age": [
                ("required",)
            ]
        })

        if errors:
            return Response.json({
                "success": False,
                "errors": errors
            }, status=400)

        age = int(cleaned["age"])

        if age < 1 or age > 120:
            return Response.json({
                "success": False,
                "errors": {
                    "age": "Invalid age"
                }
            }, status=400)

        db.execute(
            "INSERT INTO users (name, email, age) VALUES (?, ?, ?)",
            (cleaned["name"], cleaned["email"], age)
        )

        return Response.html(
            templates.render("success.html", {
                "name": cleaned["name"],
                "email": cleaned["email"],
                "age": age
            }),
            status=201
        )

    except sqlite3.IntegrityError:
        return Response.json({
            "success": False,
            "error": "Email already registered"
        }, status=409)

    except (ValueError, TypeError, UnicodeDecodeError):
        return Response.json({
            "success": False,
            "error": "Invalid form data"
        }, status=400)


@app.get("/api/users")
def list_users(request):
    users = db.fetch_all(
        "SELECT id, name, email, age FROM users ORDER BY id DESC"
    )

    return Response.json({
        "success": True,
        "count": len(users),
        "users": users
    })


@app.get("/api/users/{user_id}")
def get_user_details(request):
    user_id = request.params["user_id"]

    if not user_id.isdigit():
        return Response.json({
            "error": "Invalid user ID"
        }, status=400)

    user = db.fetch_one(
        "SELECT id, name, email, age FROM users WHERE id = ?",
        (int(user_id),)
    )

    if user is None:
        return Response.json({
            "error": "User not found"
        }, status=404)

    return Response.json(user)


@app.put("/api/users/{user_id}")
def update_user_details(request):
    user_id = request.params["user_id"]

    if not user_id.isdigit():
        return Response.json({
            "error": "Invalid user ID"
        }, status=400)

    try:
        data = request.json()

        name = str(data.get("name", "")).strip()
        age = int(data.get("age", 0))

        if not name or len(name) > 50 or age < 1 or age > 120:
            return Response.json({
                "error": "Invalid user data"
            }, status=400)

        user = db.fetch_one(
            "SELECT id FROM users WHERE id = ?",
            (int(user_id),)
        )

        if user is None:
            return Response.json({
                "error": "User not found"
            }, status=404)

        db.execute(
            "UPDATE users SET name = ?, age = ? WHERE id = ?",
            (name, age, int(user_id))
        )

        updated = db.fetch_one(
            "SELECT id, name, email, age FROM users WHERE id = ?",
            (int(user_id),)
        )

        return Response.json({
            "success": True,
            "user": updated
        })

    except (ValueError, TypeError, AttributeError):
        return Response.json({
            "error": "Invalid request data"
        }, status=400)


@app.delete("/api/users/{user_id}")
def delete_user_details(request):
    user_id = request.params["user_id"]

    if not user_id.isdigit():
        return Response.json({
            "error": "Invalid user ID"
        }, status=400)

    user = db.fetch_one(
        "SELECT id FROM users WHERE id = ?",
        (int(user_id),)
    )

    if user is None:
        return Response.json({
            "error": "User not found"
        }, status=404)

    db.execute(
        "DELETE FROM users WHERE id = ?",
        (int(user_id),)
    )

    return Response.json({
        "success": True,
        "message": "User deleted"
    })


if __name__ == "__main__":
    print("Velto Web Server")
    print("http://127.0.0.1:8000")
    app.start()
