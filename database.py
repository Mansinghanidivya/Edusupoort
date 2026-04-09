import sqlite3
import hashlib
import os
from datetime import datetime

class Database:
    def __init__(self, db_name="edusupport.db"):
        self.db_name = db_name
        self.create_tables()
        self.insert_sample_data()
    
    def get_connection(self):
        """Get database connection with row factory for named columns"""
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row  # This allows accessing columns by name
        return conn
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def create_tables(self):
        """Create all database tables with proper schema"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # ============================================
        # 1. USERS TABLE
        # ============================================
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT CHECK(role IN ('admin', 'teacher', 'student')) NOT NULL,
                phone TEXT,
                address TEXT,
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # ============================================
        # 2. SUBJECTS TABLE
        # ============================================
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS subjects (
                subject_id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_name TEXT NOT NULL,
                subject_code TEXT UNIQUE NOT NULL,
                description TEXT,
                credit_hours INTEGER DEFAULT 3,
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # ============================================
        # 3. TEACHER-SUBJECTS JUNCTION TABLE
        # ============================================
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS teacher_subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                teacher_id INTEGER NOT NULL,
                subject_id INTEGER NOT NULL,
                assigned_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (teacher_id) REFERENCES users(user_id) ON DELETE CASCADE,
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id) ON DELETE CASCADE,
                UNIQUE(teacher_id, subject_id)
            )
        ''')
        
        # ============================================
        # 4. QUESTIONS TABLE
        # ============================================
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS questions (
                question_id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id INTEGER NOT NULL,
                question_text TEXT NOT NULL,
                option_a TEXT NOT NULL,
                option_b TEXT NOT NULL,
                option_c TEXT NOT NULL,
                option_d TEXT NOT NULL,
                correct_option TEXT CHECK(correct_option IN ('A', 'B', 'C', 'D')) NOT NULL,
                marks INTEGER DEFAULT 1,
                difficulty TEXT DEFAULT 'medium' CHECK(difficulty IN ('easy', 'medium', 'hard')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id) ON DELETE CASCADE
            )
        ''')
        
        # ============================================
        # 5. QUIZ ATTEMPTS TABLE
        # ============================================
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS quiz_attempts (
                attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                subject_id INTEGER NOT NULL,
                start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                end_time TIMESTAMP,
                total_questions INTEGER DEFAULT 0,
                attempt_number INTEGER DEFAULT 1,
                status TEXT DEFAULT 'in_progress' CHECK(status IN ('in_progress', 'completed', 'abandoned')),
                FOREIGN KEY (student_id) REFERENCES users(user_id) ON DELETE CASCADE,
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id) ON DELETE CASCADE
            )
        ''')
        
        # ============================================
        # 6. STUDENT ANSWERS TABLE
        # ============================================
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS student_answers (
                answer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                attempt_id INTEGER NOT NULL,
                question_id INTEGER NOT NULL,
                selected_option CHAR(1),
                is_correct BOOLEAN DEFAULT 0,
                answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (attempt_id) REFERENCES quiz_attempts(attempt_id) ON DELETE CASCADE,
                FOREIGN KEY (question_id) REFERENCES questions(question_id) ON DELETE CASCADE,
                UNIQUE(attempt_id, question_id)
            )
        ''')
        
        # ============================================
        # 7. RESULTS TABLE (with calculated_at column)
        # ============================================
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS results (
                result_id INTEGER PRIMARY KEY AUTOINCREMENT,
                attempt_id INTEGER UNIQUE NOT NULL,
                student_id INTEGER NOT NULL,
                subject_id INTEGER NOT NULL,
                total_marks INTEGER DEFAULT 0,
                obtained_marks INTEGER DEFAULT 0,
                percentage REAL DEFAULT 0,
                status TEXT CHECK(status IN ('pass', 'fail')) NOT NULL,
                grade TEXT,
                calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (attempt_id) REFERENCES quiz_attempts(attempt_id) ON DELETE CASCADE,
                FOREIGN KEY (student_id) REFERENCES users(user_id) ON DELETE CASCADE,
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id) ON DELETE CASCADE
            )
        ''')
        
        # ============================================
        # 8. SUPPORT REQUESTS TABLE
        # ============================================
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS support_requests (
                request_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                subject_id INTEGER NOT NULL,
                teacher_id INTEGER,
                result_id INTEGER NOT NULL,
                request_message TEXT,
                teacher_response TEXT,
                status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'accepted', 'completed', 'rejected')),
                priority TEXT DEFAULT 'medium' CHECK(priority IN ('low', 'medium', 'high')),
                requested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                responded_at TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES users(user_id) ON DELETE CASCADE,
                FOREIGN KEY (subject_id) REFERENCES subjects(subject_id) ON DELETE CASCADE,
                FOREIGN KEY (teacher_id) REFERENCES users(user_id) ON DELETE SET NULL,
                FOREIGN KEY (result_id) REFERENCES results(result_id) ON DELETE CASCADE
            )
        ''')
        
        # ============================================
        # 9. CREATE INDEXES FOR BETTER PERFORMANCE
        # ============================================
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_role ON users(role)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_questions_subject ON questions(subject_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_results_student ON results(student_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_results_subject ON results(subject_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_attempts_student ON quiz_attempts(student_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_support_status ON support_requests(status)')
        
        conn.commit()
        conn.close()
        print("[OK] Database tables created successfully!")
    
    def insert_sample_data(self):
        """Insert sample data for testing"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Check if data already exists
        cursor.execute("SELECT COUNT(*) FROM users")
        count = cursor.fetchone()[0]
        
        if count > 0:
            print("[INFO] Sample data already exists. Skipping insertion.")
            conn.close()
            return
        
        # ============================================
        # INSERT ADMIN USER
        # ============================================
        admin_password = self.hash_password('admin123')
        cursor.execute('''
            INSERT INTO users (name, email, password, role, phone, address, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', ('Administrator', 'admin@edusupport.com', admin_password, 'admin', 
              '+91 98765 43210', 'Admin Office, Main Campus', 'active'))
        print("[OK] Admin user created")
        
        # ============================================
        # INSERT TEACHER USER
        # ============================================
        teacher_password = self.hash_password('teacher123')
        cursor.execute('''
            INSERT INTO users (name, email, password, role, phone, address, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', ('John Teacher', 'teacher@college.edu', teacher_password, 'teacher',
              '+91 98765 43211', 'Science Block, Room 101', 'active'))
        teacher_id = cursor.lastrowid
        print("[OK] Teacher user created")
        
        # ============================================
        # INSERT STUDENT USER
        # ============================================
        student_password = self.hash_password('student123')
        cursor.execute('''
            INSERT INTO users (name, email, password, role, phone, address, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', ('Jane Student', 'student@college.edu', student_password, 'student',
              '+91 98765 43212', 'Hostel Block A, Room 101', 'active'))
        student_id = cursor.lastrowid
        print("[OK] Student user created")
        
        # ============================================
        # INSERT MORE STUDENTS FOR TESTING
        # ============================================
        more_students = [
            ('Alice Johnson', 'alice@college.edu', self.hash_password('alice123'), 
             'student', '+91 98765 43213', 'Hostel Block B, Room 202', 'active'),
            ('Bob Smith', 'bob@college.edu', self.hash_password('bob123'), 
             'student', '+91 98765 43214', 'Hostel Block C, Room 305', 'active'),
            ('Carol Davis', 'carol@college.edu', self.hash_password('carol123'), 
             'student', '+91 98765 43215', 'Day Scholar', 'active'),
        ]
        
        for student in more_students:
            cursor.execute('''
                INSERT INTO users (name, email, password, role, phone, address, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', student)
        print("[OK] Additional students created")
        
        # ============================================
        # INSERT SUBJECTS
        # ============================================
        subjects = [
            ('Mathematics', 'MATH101', 'Basic Mathematics including Algebra, Calculus, and Geometry', 4, 'active'),
            ('Physics', 'PHY101', 'Fundamental Physics including Mechanics, Optics, and Electricity', 4, 'active'),
            ('Chemistry', 'CHEM101', 'Basic Chemistry including Organic, Inorganic, and Physical Chemistry', 4, 'active'),
            ('Computer Science', 'CS101', 'Introduction to Programming and Computer Fundamentals', 4, 'active'),
            ('English', 'ENG101', 'Communication Skills and Technical Writing', 3, 'active'),
            ('Biology', 'BIO101', 'Introduction to Life Sciences', 4, 'active')
        ]
        
        subject_ids = {}
        for subject in subjects:
            cursor.execute('''
                INSERT INTO subjects (subject_name, subject_code, description, credit_hours, status)
                VALUES (?, ?, ?, ?, ?)
            ''', subject)
            subject_ids[subject[0]] = cursor.lastrowid
            print(f"[OK] Subject created: {subject[0]}")
        
        # ============================================
        # ASSIGN TEACHER TO SUBJECTS
        # ============================================
        teacher_assignments = [
            ('Mathematics', teacher_id),
            ('Physics', teacher_id),
            ('Computer Science', teacher_id)
        ]
        
        for subject_name, t_id in teacher_assignments:
            if subject_name in subject_ids:
                cursor.execute('''
                    INSERT INTO teacher_subjects (teacher_id, subject_id)
                    VALUES (?, ?)
                ''', (t_id, subject_ids[subject_name]))
                print(f"[OK] Teacher assigned to {subject_name}")
        
        # ============================================
        # INSERT SAMPLE QUESTIONS FOR EACH SUBJECT
        # ============================================
        
        # Mathematics Questions
        math_questions = [
            ('What is 2 + 2?', '3', '4', '5', '6', 'B', 1, 'easy'),
            ('What is 5 x 6?', '30', '25', '35', '40', 'A', 1, 'easy'),
            ('What is the square root of 64?', '6', '7', '8', '9', 'C', 1, 'medium'),
            ('Solve for x: 2x + 5 = 15', 'x = 5', 'x = 10', 'x = 7', 'x = 8', 'A', 2, 'medium'),
            ('What is the value of pi approximately?', '3.14', '2.71', '1.61', '4.20', 'A', 1, 'easy'),
            ('What is 15% of 200?', '30', '20', '25', '35', 'A', 2, 'medium'),
            ('What is the area of a circle with radius 7?', '154', '144', '164', '174', 'A', 2, 'hard'),
            ('What is the derivative of x?', 'x', '2x', '1', '0', 'C', 2, 'hard'),
            ('What is 10! (10 factorial)?', '3628800', '362880', '36288000', '362880000', 'A', 2, 'hard'),
            ('What is the Pythagorean theorem?', 'a + b = c', 'a = b = c', 'a = b + c', 'a + b = c', 'A', 2, 'medium'),
        ]
        
        for q in math_questions:
            cursor.execute('''
                INSERT INTO questions (subject_id, question_text, option_a, option_b, option_c, option_d, 
                                       correct_option, marks, difficulty)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (subject_ids['Mathematics'],) + q)
        print("[OK] Mathematics questions added")
        
        # Physics Questions
        physics_questions = [
            ('What is the SI unit of force?', 'Watt', 'Joule', 'Newton', 'Pascal', 'C', 1, 'easy'),
            ('What is the speed of light?', '3x10^6 m/s', '3x10^7 m/s', '3x10^8 m/s', '3x10^9 m/s', 'C', 1, 'medium'),
            ('What is Newtons First Law of Motion?', 'F = ma', 'Action-Reaction', 'Inertia', 'Conservation of Energy', 'C', 2, 'hard'),
            ('What is the acceleration due to gravity?', '9.8 m/s2', '8.9 m/s2', '10 m/s2', '9.8 km/s2', 'A', 1, 'easy'),
            ('What is Ohms Law?', 'V = IR', 'P = VI', 'E = mc2', 'F = ma', 'A', 2, 'medium'),
            ('What is the unit of resistance?', 'Volt', 'Ampere', 'Ohm', 'Watt', 'C', 1, 'easy'),
        ]
        
        for q in physics_questions:
            cursor.execute('''
                INSERT INTO questions (subject_id, question_text, option_a, option_b, option_c, option_d, 
                                       correct_option, marks, difficulty)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (subject_ids['Physics'],) + q)
        print("[OK] Physics questions added")
        
        # Computer Science Questions
        cs_questions = [
            ('What does CPU stand for?', 'Central Processing Unit', 'Computer Personal Unit', 'Central Program Unit', 'Core Processing Unit', 'A', 1, 'easy'),
            ('Which of these is a programming language?', 'HTML', 'HTTP', 'Python', 'SMTP', 'C', 1, 'easy'),
            ('What does RAM stand for?', 'Random Access Memory', 'Read Access Memory', 'Rapid Access Memory', 'Random Allocation Memory', 'A', 1, 'easy'),
            ('What is the brain of the computer?', 'CPU', 'RAM', 'Hard Drive', 'Motherboard', 'A', 1, 'easy'),
            ('What does HTTP stand for?', 'HyperText Transfer Protocol', 'High Transfer Text Protocol', 'Hyper Transfer Text Protocol', 'High Text Transfer Protocol', 'A', 1, 'medium'),
            ('Which data structure uses LIFO?', 'Queue', 'Stack', 'Array', 'Linked List', 'B', 2, 'medium'),
        ]
        
        for q in cs_questions:
            cursor.execute('''
                INSERT INTO questions (subject_id, question_text, option_a, option_b, option_c, option_d, 
                                       correct_option, marks, difficulty)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (subject_ids['Computer Science'],) + q)
        print("[OK] Computer Science questions added")
        
        # Chemistry Questions
        chemistry_questions = [
            ('What is the chemical symbol for Gold?', 'Go', 'Gd', 'Au', 'Ag', 'C', 1, 'easy'),
            ('What is H2O commonly known as?', 'Oxygen', 'Hydrogen', 'Water', 'Peroxide', 'C', 1, 'easy'),
            ('What is the pH of pure water?', '0', '7', '14', '1', 'B', 1, 'easy'),
            ('What is the atomic number of Carbon?', '4', '5', '6', '7', 'C', 1, 'medium'),
        ]
        
        for q in chemistry_questions:
            cursor.execute('''
                INSERT INTO questions (subject_id, question_text, option_a, option_b, option_c, option_d, 
                                       correct_option, marks, difficulty)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (subject_ids['Chemistry'],) + q)
        print("[OK] Chemistry questions added")
        
        # ============================================
        # INSERT SAMPLE QUIZ ATTEMPTS AND RESULTS
        # ============================================
        
        # Create a sample quiz attempt for the student
        cursor.execute('''
            INSERT INTO quiz_attempts (student_id, subject_id, total_questions, attempt_number, status, start_time, end_time)
            VALUES (?, ?, 10, 1, 'completed', datetime('now', '-5 days'), datetime('now', '-5 days', '+10 minutes'))
        ''', (student_id, subject_ids['Mathematics']))
        attempt_id = cursor.lastrowid
        
        # Insert sample answers (simulating 7 correct out of 10)
        math_qs = cursor.execute("SELECT question_id, correct_option FROM questions WHERE subject_id = ? LIMIT 10", 
                                  (subject_ids['Mathematics'],)).fetchall()
        
        obtained = 0
        total = len(math_qs)
        
        for i, q in enumerate(math_qs):
            # First 7 correct, last 3 incorrect
            if i < 7:
                selected = q[1]
                is_correct = 1
                obtained += 1
            else:
                selected = 'A' if q[1] != 'A' else 'B'
                is_correct = 0
            
            cursor.execute('''
                INSERT INTO student_answers (attempt_id, question_id, selected_option, is_correct)
                VALUES (?, ?, ?, ?)
            ''', (attempt_id, q[0], selected, is_correct))
        
        percentage = (obtained / total) * 100
        status = 'pass' if percentage >= 60 else 'fail'
        
        # Determine grade
        if percentage >= 90: grade = 'A+'
        elif percentage >= 80: grade = 'A'
        elif percentage >= 70: grade = 'B+'
        elif percentage >= 60: grade = 'B'
        elif percentage >= 50: grade = 'C'
        elif percentage >= 40: grade = 'D'
        else: grade = 'F'
        
        cursor.execute('''
            INSERT INTO results (attempt_id, student_id, subject_id, total_marks, obtained_marks, percentage, status, grade)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (attempt_id, student_id, subject_ids['Mathematics'], total, obtained, percentage, status, grade))
        print("[OK] Sample quiz result created")
        
        # Create a failed attempt for support request demo
        cursor.execute('''
            INSERT INTO quiz_attempts (student_id, subject_id, total_questions, attempt_number, status, start_time, end_time)
            VALUES (?, ?, 10, 1, 'completed', datetime('now', '-2 days'), datetime('now', '-2 days', '+10 minutes'))
        ''', (student_id, subject_ids['Physics']))
        attempt_id2 = cursor.lastrowid
        
        # Simulate poor performance (4 correct out of 10)
        physics_qs = cursor.execute("SELECT question_id, correct_option FROM questions WHERE subject_id = ? LIMIT 10", 
                                     (subject_ids['Physics'],)).fetchall()
        
        obtained2 = 0
        total2 = len(physics_qs)
        
        for i, q in enumerate(physics_qs):
            if i < 4:  # Only 4 correct
                selected = q[1]
                is_correct = 1
                obtained2 += 1
            else:
                selected = 'A' if q[1] != 'A' else 'B'
                is_correct = 0
            
            cursor.execute('''
                INSERT INTO student_answers (attempt_id, question_id, selected_option, is_correct)
                VALUES (?, ?, ?, ?)
            ''', (attempt_id2, q[0], selected, is_correct))
        
        percentage2 = (obtained2 / total2) * 100
        status2 = 'fail'
        
        cursor.execute('''
            INSERT INTO results (attempt_id, student_id, subject_id, total_marks, obtained_marks, percentage, status, grade)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (attempt_id2, student_id, subject_ids['Physics'], total2, obtained2, percentage2, status2, 'F'))
        result_id = cursor.lastrowid
        print("[OK] Failed quiz result created")
        
        # Create support request for failed attempt
        cursor.execute('''
            INSERT INTO support_requests (student_id, subject_id, teacher_id, result_id, request_message, status, priority)
            VALUES (?, ?, ?, ?, ?, 'pending', 'high')
        ''', (student_id, subject_ids['Physics'], teacher_id, result_id, 
              "I'm struggling with Physics concepts, especially mechanics and electricity. Need extra help!"))
        print("[OK] Support request created")
        
        conn.commit()
        conn.close()
        
        # ============================================
        # PRINT SUMMARY
        # ============================================
        print("\n" + "="*60)
        print("DATABASE SETUP COMPLETE!")
        print("="*60)
        print("\nDatabase Statistics:")
        print("-"*40)
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE role='student'")
        print(f"Students: {cursor.fetchone()[0]}")
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE role='teacher'")
        print(f"Teachers: {cursor.fetchone()[0]}")
        
        cursor.execute("SELECT COUNT(*) FROM subjects")
        print(f"Subjects: {cursor.fetchone()[0]}")
        
        cursor.execute("SELECT COUNT(*) FROM questions")
        print(f"Questions: {cursor.fetchone()[0]}")
        
        cursor.execute("SELECT COUNT(*) FROM results")
        print(f"Results: {cursor.fetchone()[0]}")
        
        cursor.execute("SELECT COUNT(*) FROM support_requests")
        print(f"Support Requests: {cursor.fetchone()[0]}")
        
        conn.close()
        
        print("\n" + "="*60)
        print("Default Login Credentials:")
        print("-"*40)
        print("Admin:    admin@edusupport.com / admin123")
        print("Teacher:  teacher@college.edu / teacher123")
        print("Student:  student@college.edu / student123")
        print("="*60)
    
    def execute_query(self, query, params=None):
        """Execute a query and return results"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            if query.strip().upper().startswith('SELECT'):
                result = cursor.fetchall()
                conn.close()
                return result
            else:
                conn.commit()
                last_id = cursor.lastrowid
                conn.close()
                return last_id
        except Exception as e:
            conn.close()
            raise e
    
    def get_user_by_email(self, email):
        """Get user by email"""
        result = self.execute_query("SELECT * FROM users WHERE email = ?", (email,))
        return result[0] if result else None
    
    def get_subjects_by_teacher(self, teacher_id):
        """Get subjects assigned to a teacher"""
        return self.execute_query('''
            SELECT s.* FROM subjects s
            JOIN teacher_subjects ts ON s.subject_id = ts.subject_id
            WHERE ts.teacher_id = ?
        ''', (teacher_id,))
    
    def get_weak_students(self, teacher_id=None):
        """Get students scoring below 60%"""
        if teacher_id:
            return self.execute_query('''
                SELECT DISTINCT u.user_id, u.name, u.email, s.subject_name, r.percentage
                FROM results r
                JOIN users u ON r.student_id = u.user_id
                JOIN subjects s ON r.subject_id = s.subject_id
                JOIN teacher_subjects ts ON r.subject_id = ts.subject_id
                WHERE ts.teacher_id = ? AND r.percentage < 60
                ORDER BY r.percentage ASC
            ''', (teacher_id,))
        else:
            return self.execute_query('''
                SELECT u.name, u.email, s.subject_name, r.percentage
                FROM results r
                JOIN users u ON r.student_id = u.user_id
                JOIN subjects s ON r.subject_id = s.subject_id
                WHERE r.percentage < 60
                ORDER BY r.percentage ASC
            ''')
    
    def get_student_performance(self, student_id):
        """Get performance summary for a student"""
        result = self.execute_query('''
            SELECT 
                COUNT(*) as total_quizzes,
                AVG(percentage) as avg_score,
                SUM(CASE WHEN status = 'pass' THEN 1 ELSE 0 END) as passed,
                SUM(CASE WHEN status = 'fail' THEN 1 ELSE 0 END) as failed,
                MAX(percentage) as best_score,
                MIN(percentage) as worst_score
            FROM results
            WHERE student_id = ?
        ''', (student_id,))
        return result[0] if result else None