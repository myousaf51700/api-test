from fastapi import FastAPI
from pydantic import BaseModel
import psycopg2

app = FastAPI()

# Connection string
DATABASE_URL = "postgresql://neondb_owner:npg_NxQy2IiSd3YW@ep-delicate-pine-a1wuwlm6-pooler.ap-southeast-1.aws.neon.tech/flutterDB?sslmode=require&channel_binding=require"

# Create database connection
def get_db_connection():
    conn = psycopg2.connect(DATABASE_URL)
    return conn

# Request Model
class User(BaseModel):
    email: str
    password: str


# ============= Signup API ==================
@app.post("/signup")
async def signup(user: User):
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("INSERT INTO users (email, password) VALUES (%s, %s)", 
                       (user.email, user.password))
        conn.commit()
        cursor.close()
        conn.close()
        return {"message": "User created successfully!"}

    except Exception as e:
        conn.rollback()
        cursor.close()
        conn.close()
        return {"error": str(e)}


# ============= Login API ==================
@app.post("/login")
async def login(user: User):
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT password FROM users WHERE email = %s", (user.email,))
        result = cursor.fetchone()

        if result is None:
            cursor.close()
            conn.close()
            return {"error": "User not found!"}

        stored_password = result[0]

        if stored_password == user.password:
            cursor.close()
            conn.close()
            return {"message": "Login successful!"}
        else:
            cursor.close()
            conn.close()
            return {"error": "Invalid password!"}

    except Exception as e:
        cursor.close()
        conn.close()
        return {"error": str(e)}

