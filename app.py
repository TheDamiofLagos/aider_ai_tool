from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'

# Database setup
def init_db():
    conn = sqlite3.connect('learning_platform.db')
    c = conn.cursor()
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE NOT NULL,
                  email TEXT UNIQUE NOT NULL,
                  password_hash TEXT NOT NULL)''')
    
    # Courses table
    c.execute('''CREATE TABLE IF NOT EXISTS courses
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  title TEXT NOT NULL,
                  description TEXT,
                  content TEXT,
                  instructor TEXT)''')
    
    # Insert sample courses
    sample_courses = [
        ('Introduction to Python', 'Learn the basics of Python programming', 
         'This course covers variables, loops, functions, and basic data structures.', 'John Doe'),
        ('Web Development Basics', 'HTML, CSS, and JavaScript fundamentals',
         'Build your first website with modern web technologies.', 'Jane Smith'),
        ('Data Science Fundamentals', 'Introduction to data analysis and visualization',
         'Learn pandas, matplotlib, and basic statistics.', 'Dr. Wilson')
    ]
    
    c.executemany('INSERT OR IGNORE INTO courses (title, description, content, instructor) VALUES (?, ?, ?, ?)', 
                  sample_courses)
    
    conn.commit()
    conn.close()

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/courses')
def courses():
    conn = sqlite3.connect('learning_platform.db')
    c = conn.cursor()
    c.execute('SELECT * FROM courses')
    courses = c.fetchall()
    conn.close()
    return render_template('courses.html', courses=courses)

@app.route('/course/<int:course_id>')
def course_detail(course_id):
    if 'user_id' not in session:
        flash('Please log in to view course content.')
        return redirect(url_for('login'))
    
    conn = sqlite3.connect('learning_platform.db')
    c = conn.cursor()
    c.execute('SELECT * FROM courses WHERE id = ?', (course_id,))
    course = c.fetchone()
    conn.close()
    
    if course:
        return render_template('course_detail.html', course=course)
    else:
        flash('Course not found.')
        return redirect(url_for('courses'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        if not username or not email or not password:
            flash('All fields are required.')
            return render_template('register.html')
        
        password_hash = generate_password_hash(password)
        
        try:
            conn = sqlite3.connect('learning_platform.db')
            c = conn.cursor()
            c.execute('INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
                     (username, email, password_hash))
            conn.commit()
            conn.close()
            flash('Registration successful! Please log in.')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or email already exists.')
            return render_template('register.html')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = sqlite3.connect('learning_platform.db')
        c = conn.cursor()
        c.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = c.fetchone()
        conn.close()
        
        if user and check_password_hash(user[3], password):
            session['user_id'] = user[0]
            session['username'] = user[1]
            flash('Login successful!')
            return redirect(url_for('courses'))
        else:
            flash('Invalid username or password.')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.')
    return redirect(url_for('home'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
