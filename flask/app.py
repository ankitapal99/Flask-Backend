import os
import time
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import OperationalError

app = Flask(__name__)

# Pick database configuration from environment variables
DB_USER = os.environ.get('DB_USER', 'postgres')
DB_PASSWORD = os.environ.get('DB_PASSWORD', 'postgres')
DB_HOST = os.environ.get('DB_HOST', 'db')
DB_PORT = os.environ.get('DB_PORT', '5432')
DB_NAME = os.environ.get('DB_NAME', 'student_db')

app.config['SQLALCHEMY_DATABASE_URI'] = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Student(db.Model):
    __tablename__ = 'student'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email
        }

# Ensure database tables are created.
# Since postgres might take a few seconds to start up, we retry connection.
def init_db():
    retries = 5
    while retries > 0:
        try:
            with app.app_context():
                db.create_all()
            print("Database tables initialized successfully.")
            break
        except OperationalError as e:
            print(f"Database connection failed, retrying in 2 seconds... ({retries} retries left)")
            time.sleep(2)
            retries -= 1
    else:
        print("Could not connect to the database. Exiting.")

init_db()

@app.route('/save', methods=['POST'])
def save_student():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid payload'}), 400
    
    name = data.get('name')
    email = data.get('email')
    
    if not name or not email:
        return jsonify({'error': 'name and email are required fields'}), 400
    
    try:
        existing = Student.query.filter_by(email=email).first()
        if existing:
            return jsonify({'error': 'Student with this email already exists'}), 400
        
        student = Student(name=name, email=email)
        db.session.add(student)
        db.session.commit()
        return jsonify(student.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/get-all', methods=['GET'])
def get_all_students():
    try:
        students = Student.query.all()
        return jsonify([s.to_dict() for s in students]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    # Flask port can also be configured via env
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
