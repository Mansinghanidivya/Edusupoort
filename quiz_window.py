import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import sqlite3

class QuizWindow:
    def __init__(self, parent, db, user, subject_id, refresh_callback):
        self.parent = parent
        self.db = db
        self.user = user
        self.subject_id = subject_id
        self.refresh_callback = refresh_callback
        
        self.questions = []
        self.answers = {}
        self.current_q = 0
        self.time_left = 600  # 10 minutes in seconds
        self.attempt_id = None
        self.option_var = None
        self.timer_running = True
        
        # Get subject name for title
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT subject_name FROM subjects WHERE subject_id = ?", (subject_id,))
        result = cursor.fetchone()
        self.subject_name = result[0] if result else "Unknown Subject"
        conn.close()
        
        self.create_quiz_window()
        self.load_questions()
        self.start_timer()
    
    def create_quiz_window(self):
        self.window = tk.Toplevel(self.parent)
        self.window.title(f"Quiz - {self.subject_name}")
        self.window.geometry("900x650")
        self.window.configure(bg='#f0f2f5')
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)  # Handle window close
        
        # Top info bar
        info_frame = tk.Frame(self.window, bg='#2c3e50', height=80)
        info_frame.pack(fill='x')
        
        # Subject name
        tk.Label(info_frame, text=f"📚 {self.subject_name}", font=('Arial', 16, 'bold'),
                bg='#2c3e50', fg='white').pack(side='left', padx=20, pady=10)
        
        # Student name
        tk.Label(info_frame, text=f"Student: {self.user['name']}", font=('Arial', 12),
                bg='#2c3e50', fg='#bdc3c7').pack(side='right', padx=20, pady=10)
        
        # Timer frame
        timer_frame = tk.Frame(self.window, bg='#e74c3c', height=70)
        timer_frame.pack(fill='x')
        
        self.timer_label = tk.Label(timer_frame, text="⏱️ Time Remaining: 10:00",
                                   font=('Arial', 24, 'bold'), bg='#e74c3c', fg='white')
        self.timer_label.pack(pady=15)
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(self.window, length=800, mode='determinate')
        self.progress_bar.pack(pady=10)
        
        # Question frame
        self.question_frame = tk.Frame(self.window, bg='white', relief='raised', bd=1)
        self.question_frame.pack(fill='both', expand=True, padx=30, pady=20)
        
        # Progress text
        self.progress_label = tk.Label(self.window, text="Question 1 of 0", 
                                      font=('Arial', 11), bg='#f0f2f5', fg='#7f8c8d')
        self.progress_label.pack()
        
        # Navigation buttons
        nav_frame = tk.Frame(self.window, bg='#f0f2f5')
        nav_frame.pack(pady=20)
        
        self.prev_btn = tk.Button(nav_frame, text="◀ Previous", font=('Arial', 11, 'bold'),
                                 bg='#7f8c8d', fg='white', state='disabled',
                                 command=self.prev_question, cursor='hand2', width=12)
        self.prev_btn.pack(side='left', padx=10)
        
        self.next_btn = tk.Button(nav_frame, text="Next ▶", font=('Arial', 11, 'bold'),
                                 bg='#3498db', fg='white', command=self.next_question,
                                 cursor='hand2', width=12)
        self.next_btn.pack(side='left', padx=10)
        
        self.submit_btn = tk.Button(nav_frame, text="✅ Submit Quiz", font=('Arial', 11, 'bold'),
                                   bg='#2ecc71', fg='white', command=self.submit_quiz,
                                   cursor='hand2', width=14)
        self.submit_btn.pack(side='left', padx=10)
        
        # Question palette (shows which questions are answered)
        self.create_question_palette()
    
    def create_question_palette(self):
        """Create a question palette showing answered/unanswered status"""
        palette_frame = tk.LabelFrame(self.window, text="Question Navigator", 
                                      font=('Arial', 10, 'bold'), bg='#f0f2f5', fg='#2c3e50')
        palette_frame.pack(side='bottom', fill='x', padx=30, pady=10)
        
        self.palette_buttons = []
        palette_inner = tk.Frame(palette_frame, bg='#f0f2f5')
        palette_inner.pack(pady=10)
        
        # Will be populated after questions are loaded
        self.palette_inner = palette_inner
    
    def update_question_palette(self):
        """Update the question palette colors based on answered status"""
        # Clear existing buttons
        for btn in self.palette_buttons:
            btn.destroy()
        self.palette_buttons.clear()
        
        # Create new buttons
        for i, q in enumerate(self.questions):
            qid = str(q[0])
            is_answered = qid in self.answers
            color = "#2ecc71" if is_answered else "#e74c3c"  # Green if answered, red if not
            text_color = "white"
            
            btn = tk.Button(self.palette_inner, text=str(i+1), font=('Arial', 9, 'bold'),
                           bg=color, fg=text_color, width=3, height=1,
                           relief='flat', cursor='hand2',
                           command=lambda idx=i: self.jump_to_question(idx))
            btn.pack(side='left', padx=2, pady=2)
            self.palette_buttons.append(btn)
    
    def jump_to_question(self, index):
        """Jump to a specific question from the palette"""
        # Save current answer
        if self.option_var and self.option_var.get():
            self.answers[str(self.questions[self.current_q][0])] = self.option_var.get()
        
        self.current_q = index
        self.display_question()
        self.update_nav_buttons()
        self.update_progress()
    
    def load_questions(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Get 10 random questions for the subject
        cursor.execute('''
            SELECT question_id, question_text, option_a, option_b, option_c, option_d, marks
            FROM questions WHERE subject_id = ? ORDER BY RANDOM() LIMIT 10
        ''', (self.subject_id,))
        
        self.questions = cursor.fetchall()
        
        if len(self.questions) == 0:
            messagebox.showerror("Error", "No questions available for this subject.")
            self.window.destroy()
            return
        
        # Check if there's an existing in-progress attempt
        cursor.execute('''
            SELECT attempt_id, start_time FROM quiz_attempts 
            WHERE student_id = ? AND subject_id = ? AND status = 'in_progress'
            ORDER BY attempt_id DESC LIMIT 1
        ''', (self.user['user_id'], self.subject_id))
        
        existing = cursor.fetchone()
        
        if existing:
            # Resume existing attempt
            self.attempt_id = existing[0]
            
            # Load previous answers
            cursor.execute('''
                SELECT question_id, selected_option 
                FROM student_answers WHERE attempt_id = ?
            ''', (self.attempt_id,))
            
            for row in cursor.fetchall():
                self.answers[str(row[0])] = row[1]
            
            # Calculate remaining time (if needed)
            # For simplicity, we'll start fresh with 10 minutes
            
        else:
            # Create new quiz attempt
            cursor.execute('''
                INSERT INTO quiz_attempts (student_id, subject_id, total_questions, attempt_number, status, start_time)
                VALUES (?, ?, ?, 
                    (SELECT COALESCE(MAX(attempt_number), 0) + 1 FROM quiz_attempts WHERE student_id = ? AND subject_id = ?),
                    'in_progress', datetime('now'))
            ''', (self.user['user_id'], self.subject_id, len(self.questions), 
                  self.user['user_id'], self.subject_id))
            
            self.attempt_id = cursor.lastrowid
        
        conn.commit()
        conn.close()
        
        # Update progress bar max value
        self.progress_bar.config(maximum=len(self.questions))
        
        # Create question palette
        self.update_question_palette()
        
        self.update_progress()
        self.display_question()
    
    def display_question(self):
        # Clear frame
        for widget in self.question_frame.winfo_children():
            widget.destroy()
        
        q = self.questions[self.current_q]
        
        # Question number badge
        badge_frame = tk.Frame(self.question_frame, bg='white')
        badge_frame.pack(pady=(20, 0))
        
        badge = tk.Label(badge_frame, text=f"Question {self.current_q + 1}", 
                        font=('Arial', 12, 'bold'), bg='#3498db', fg='white',
                        padx=15, pady=5)
        badge.pack()
        
        # Question text
        tk.Label(self.question_frame, text=q[1], 
                font=('Arial', 14), bg='white', wraplength=750, justify='left').pack(pady=20, padx=30)
        
        # Options frame
        options_frame = tk.Frame(self.question_frame, bg='white')
        options_frame.pack(fill='both', expand=True, padx=50, pady=10)
        
        self.option_var = tk.StringVar()
        if str(q[0]) in self.answers:
            self.option_var.set(self.answers[str(q[0])])
        
        options = [
            (f"A. {q[2]}", "A"),
            (f"B. {q[3]}", "B"),
            (f"C. {q[4]}", "C"),
            (f"D. {q[5]}", "D")
        ]
        
        for text, value in options:
            rb_frame = tk.Frame(options_frame, bg='white', relief='solid', bd=1)
            rb_frame.pack(fill='x', pady=5)
            
            rb = tk.Radiobutton(rb_frame, text=text, variable=self.option_var,
                               value=value, font=('Arial', 12), bg='white', anchor='w',
                               indicatoron=0, selectcolor='#d4e6f1',
                               padx=15, pady=10)
            rb.pack(fill='x')
            
            # Change color when selected
            def on_select(btn=rb, frame=rb_frame):
                frame.config(bg='#d4e6f1')
                btn.config(bg='#d4e6f1')
            
            rb.config(command=lambda v=value, btn=rb, f=rb_frame: self.on_option_select(v, btn, f))
        
        # Mark question in palette as current
        for i, btn in enumerate(self.palette_buttons):
            if i == self.current_q:
                btn.config(bg='#f39c12')  # Orange for current question
            else:
                qid = str(self.questions[i][0])
                is_answered = qid in self.answers
                btn.config(bg="#2ecc71" if is_answered else "#e74c3c")
    
    def on_option_select(self, value, rb_button, frame):
        """Handle option selection"""
        self.option_var.set(value)
        # Visual feedback
        rb_button.config(bg='#d4e6f1')
        frame.config(bg='#d4e6f1')
    
    def next_question(self):
        # Save current answer
        if self.option_var and self.option_var.get():
            self.answers[str(self.questions[self.current_q][0])] = self.option_var.get()
            self.update_question_palette()  # Update palette colors
        
        if self.current_q < len(self.questions) - 1:
            self.current_q += 1
            self.display_question()
            self.update_nav_buttons()
            self.update_progress()
    
    def prev_question(self):
        # Save current answer
        if self.option_var and self.option_var.get():
            self.answers[str(self.questions[self.current_q][0])] = self.option_var.get()
            self.update_question_palette()
        
        if self.current_q > 0:
            self.current_q -= 1
            self.display_question()
            self.update_nav_buttons()
            self.update_progress()
    
    def update_nav_buttons(self):
        self.prev_btn.config(state='normal' if self.current_q > 0 else 'disabled')
        
        if self.current_q == len(self.questions) - 1:
            self.next_btn.config(state='disabled')
        else:
            self.next_btn.config(state='normal')
    
    def update_progress(self):
        """Update progress bar and label"""
        answered = len([q for q in self.questions if str(q[0]) in self.answers])
        self.progress_bar['value'] = answered
        self.progress_label.config(text=f"📊 Progress: {answered}/{len(self.questions)} questions answered")
    
    def start_timer(self):
        def update_timer():
            while self.time_left > 0 and self.timer_running and self.window.winfo_exists():
                mins = self.time_left // 60
                secs = self.time_left % 60
                self.timer_label.config(text=f"⏱️ Time Remaining: {mins:02d}:{secs:02d}")
                
                # Change color when less than 1 minute
                if self.time_left <= 60:
                    self.timer_label.config(bg='#c0392b')
                
                time.sleep(1)
                self.time_left -= 1
            
            if self.time_left <= 0 and self.timer_running and self.window.winfo_exists():
                self.window.after(0, self.time_out)
        
        timer_thread = threading.Thread(target=update_timer, daemon=True)
        timer_thread.start()
    
    def time_out(self):
        self.timer_running = False
        messagebox.showwarning("Time's Up!", "Time is up! Submitting your quiz...")
        self.submit_quiz()
    
    def submit_quiz(self):
        # Save current answer
        if self.option_var and self.option_var.get():
            self.answers[str(self.questions[self.current_q][0])] = self.option_var.get()
        
        # Confirm submission if not all questions answered
        answered_count = len(self.answers)
        total_count = len(self.questions)
        
        if answered_count < total_count:
            if not messagebox.askyesno("Incomplete Quiz", 
                                       f"You have only answered {answered_count} out of {total_count} questions.\n\n"
                                       "Are you sure you want to submit?"):
                return
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        total_marks = 0
        obtained_marks = 0
        
        for q in self.questions:
            qid = q[0]
            marks = q[6]
            total_marks += marks
            
            selected = self.answers.get(str(qid), '')
            
            # Get correct answer
            cursor.execute("SELECT correct_option FROM questions WHERE question_id = ?", (qid,))
            correct_row = cursor.fetchone()
            if correct_row:
                correct = correct_row[0]
                is_correct = 1 if selected == correct else 0
                if is_correct:
                    obtained_marks += marks
                
                # Check if answer already exists
                cursor.execute("SELECT answer_id FROM student_answers WHERE attempt_id = ? AND question_id = ?", 
                              (self.attempt_id, qid))
                existing = cursor.fetchone()
                
                if existing:
                    # Update existing answer
                    cursor.execute('''
                        UPDATE student_answers SET selected_option = ?, is_correct = ?
                        WHERE attempt_id = ? AND question_id = ?
                    ''', (selected, is_correct, self.attempt_id, qid))
                else:
                    # Insert new answer
                    cursor.execute('''
                        INSERT INTO student_answers (attempt_id, question_id, selected_option, is_correct)
                        VALUES (?, ?, ?, ?)
                    ''', (self.attempt_id, qid, selected, is_correct))
        
        percentage = (obtained_marks / total_marks) * 100 if total_marks > 0 else 0
        status = 'pass' if percentage >= 60 else 'fail'
        
        # Determine grade
        if percentage >= 90: grade = 'A+'
        elif percentage >= 80: grade = 'A'
        elif percentage >= 70: grade = 'B+'
        elif percentage >= 60: grade = 'B'
        elif percentage >= 50: grade = 'C'
        elif percentage >= 40: grade = 'D'
        else: grade = 'F'
        
        # Update attempt
        cursor.execute('''
            UPDATE quiz_attempts SET status = 'completed', end_time = datetime('now')
            WHERE attempt_id = ?
        ''', (self.attempt_id,))
        
        # Check if result already exists
        cursor.execute("SELECT result_id FROM results WHERE attempt_id = ?", (self.attempt_id,))
        existing_result = cursor.fetchone()
        
        if existing_result:
            # Update existing result
            cursor.execute('''
                UPDATE results SET total_marks = ?, obtained_marks = ?, percentage = ?, status = ?, grade = ?
                WHERE attempt_id = ?
            ''', (total_marks, obtained_marks, percentage, status, grade, self.attempt_id))
            result_id = existing_result[0]
        else:
            # Insert new result
            cursor.execute('''
                INSERT INTO results (attempt_id, student_id, subject_id, total_marks, obtained_marks, percentage, status, grade)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (self.attempt_id, self.user['user_id'], self.subject_id, total_marks, obtained_marks, percentage, status, grade))
            result_id = cursor.lastrowid
        
        # Auto-create support request if failed and not already requested
        if status == 'fail':
            cursor.execute('''
                SELECT request_id FROM support_requests 
                WHERE student_id = ? AND subject_id = ? AND result_id = ?
            ''', (self.user['user_id'], self.subject_id, result_id))
            
            if not cursor.fetchone():
                priority = 'high' if percentage < 40 else 'medium' if percentage < 50 else 'low'
                cursor.execute('''
                    INSERT INTO support_requests (student_id, subject_id, result_id, request_message, priority, status)
                    VALUES (?, ?, ?, ?, ?, 'pending')
                ''', (self.user['user_id'], self.subject_id, result_id, 
                      f"Auto-generated from quiz. Score: {percentage:.1f}%", priority))
        
        conn.commit()
        conn.close()
        
        self.timer_running = False
        
        # Show result
        result_message = f"🎯 Your Score: {percentage:.1f}%\n\n"
        result_message += f"📊 Status: {status.upper()}\n"
        result_message += f"⭐ Grade: {grade}\n\n"
        result_message += f"✅ Correct Answers: {obtained_marks}/{total_marks}\n"
        
        if status == 'pass':
            result_message += "\n🎉 Congratulations! You passed the assessment!"
        else:
            result_message += f"\n📚 A support request has been automatically created. Your teacher will contact you soon."
        
        messagebox.showinfo("Quiz Submitted", result_message)
        
        self.window.destroy()
        self.refresh_callback()
    
    def on_close(self):
        """Handle window close button"""
        if messagebox.askyesno("Exit Quiz", "Are you sure you want to exit? Your progress will be saved and you can resume later."):
            # Save current answer
            if self.option_var and self.option_var.get():
                self.answers[str(self.questions[self.current_q][0])] = self.option_var.get()
            
            # Save answers to database
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            for q in self.questions:
                qid = q[0]
                selected = self.answers.get(str(qid), '')
                if selected:
                    cursor.execute('''
                        INSERT OR REPLACE INTO student_answers (attempt_id, question_id, selected_option)
                        VALUES (?, ?, ?)
                    ''', (self.attempt_id, qid, selected))
            
            conn.commit()
            conn.close()
            
            self.timer_running = False
            self.window.destroy()
            self.refresh_callback()