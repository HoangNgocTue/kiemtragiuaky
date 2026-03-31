from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
import time
import hashlib
import os

app = Flask(__name__)
CORS(app)

# ===== DB CONNECT =====
def connect_db():
    while True:
        try:
            db = mysql.connector.connect(
                host=os.getenv("DB_HOST"),
                user=os.getenv("DB_USER"),
                password=os.getenv("DB_PASSWORD"),
                database=os.getenv("DB_NAME")
            )
            print("Connected DB")
            return db
        except:
            print("Waiting DB...")
            time.sleep(3)

def get_db():
    return connect_db()

# ===== AUTH =====
@app.route('/register', methods=['POST'])
def register():
    data = request.json or {}

    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '').strip()
    role = data.get('role', 'student')

    if not name or not email or not password:
        return {"error": "Thiếu dữ liệu"}, 400

    db = get_db()
    cursor = db.cursor(dictionary=True)

    # check email tồn tại
    cursor.execute("SELECT id FROM users WHERE email=%s", (email,))
    if cursor.fetchone():
        return {"error": "Email đã tồn tại"}, 400

    # hash password
    password = hashlib.md5(password.encode()).hexdigest()

    cursor.execute(
        "INSERT INTO users (name,email,password,role) VALUES (%s,%s,%s,%s)",
        (name, email, password, role)
    )
    db.commit()

    return {"message": "registered"}

@app.route('/login', methods=['POST'])
def login():
    data = request.json or {}

    email = data.get('email', '').strip()
    password = data.get('password', '').strip()

    if not email or not password:
        return {"message": "Thiếu dữ liệu"}, 400

    password = hashlib.md5(password.encode()).hexdigest()

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT id,name,email,role FROM users WHERE email=%s AND password=%s",
        (email, password)
    )

    user = cursor.fetchone()

    if user:
        return user

    return {"message": "fail"}

# ===== USER =====
@app.route('/me/<int:id>', methods=['GET'])
def get_me(id):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT id,name,email,role FROM users WHERE id=%s", (id,))
    return jsonify(cursor.fetchone())

@app.route('/me/<int:id>', methods=['PUT'])
def update_me(id):
    data = request.json or {}

    name = data.get('name', '').strip()
    if not name:
        return {"error": "Thiếu name"}, 400

    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "UPDATE users SET name=%s WHERE id=%s",
        (name, id)
    )
    db.commit()
    return {"message": "updated"}

# ===== CLASS =====
@app.route('/classes', methods=['GET'])
def get_classes():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM classes")
    return jsonify(cursor.fetchall())

@app.route('/join', methods=['POST'])
def join_class():
    data = request.json or {}

    student_id = data.get('student_id')
    class_id = data.get('class_id')

    if not student_id or not class_id:
        return {"error": "Thiếu dữ liệu"}, 400

    db = get_db()
    cursor = db.cursor(dictionary=True)

    # check đã join chưa
    cursor.execute("""
        SELECT id FROM enrollments
        WHERE student_id=%s AND class_id=%s
    """, (student_id, class_id))

    if cursor.fetchone():
        return {"message": "Đã tham gia rồi"}

    cursor.execute(
        "INSERT INTO enrollments (student_id,class_id) VALUES (%s,%s)",
        (student_id, class_id)
    )
    db.commit()

    return {"message": "joined"}

# ===== TEACHER =====
@app.route('/teacher/<int:id>/students', methods=['GET'])
def teacher_students(id):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT users.id, users.name, classes.name AS class_name
        FROM users
        JOIN enrollments ON users.id = enrollments.student_id
        JOIN classes ON classes.id = enrollments.class_id
        WHERE classes.teacher_id = %s
    """, (id,))

    return jsonify(cursor.fetchall())

@app.route('/remove', methods=['POST'])
def remove_student():
    data = request.json or {}

    student_id = data.get('student_id')
    class_id = data.get('class_id')

    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM enrollments WHERE student_id=%s AND class_id=%s",
        (student_id, class_id)
    )
    db.commit()

    return {"message": "removed"}

@app.route('/teacher/<int:id>/classes', methods=['GET'])
def teacher_classes(id):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM classes WHERE teacher_id=%s", (id,)
    )

    return jsonify(cursor.fetchall())
@app.route('/create-class', methods=['POST'])
def create_class():
    data = request.json or {}

    name = data.get('name', '').strip()
    teacher_id = data.get('teacher_id')

    if not name or not teacher_id:
        return {"error": "Thiếu dữ liệu"}, 400

    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "INSERT INTO classes (name, teacher_id) VALUES (%s,%s)",
        (name, teacher_id)
    )
    db.commit()

    return {"message": "Class created"}
# ===== HEALTH =====
@app.route('/health')
def health():
    return {"status": "ok"}

# ===== ABOUT =====
@app.route('/about')
def about():
    return {
        "name": "Hoàng Ngọc Tuệ",
        "student_id": "2251220023",
        "class": "22CT1"
    }

app.run(host="0.0.0.0", port=5000)