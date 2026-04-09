import tkinter as tk
from tkinter import ttk, messagebox
from quiz_window import QuizWindow
from result_window import ResultWindow
from support_window import SupportWindow

class StudentDashboard:
    def __init__(self, parent, db, user, logout_callback):
        self.parent = parent
        self.db = db
        self.user = user
        self.logout_callback = logout_callback
        
        self.create_widgets()
        self.load_dashboard()
    
    def create_widgets(self):
        # Top frame with navbar
        self.navbar = tk.Frame(self.parent, bg='#667eea', height=60)
        self.navbar.pack(fill='x')
        
        tk.Label(self.navbar, text="🎓 EduSupport", font=('Arial', 20, 'bold'),
                bg='#667eea', fg='white').pack(side='left', padx=20, pady=10)
        
        tk.Label(self.navbar, text=f"Welcome, {self.user['name']}", 
                font=('Arial', 12), bg='#667eea', fg='white').pack(side='right', padx=20, pady=10)
        
        logout_btn = tk.Button(self.navbar, text="🚪 Logout", font=('Arial', 10, 'bold'),
                              bg='#e74c3c', fg='white', relief='flat', cursor='hand2',
                              command=self.logout)
        logout_btn.pack(side='right', padx=10, pady=10)
        
        # Main content frame
        self.content = tk.Frame(self.parent, bg='#f0f2f5')
        self.content.pack(fill='both', expand=True, padx=20, pady=20)
    
    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()
    
    def load_dashboard(self):
        self.clear_content()
        
        # Header
        tk.Label(self.content, text="📊 Student Dashboard", font=('Arial', 28, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=10)
        
        tk.Label(self.content, text="Track your academic progress and manage your assessments",
                font=('Arial', 12), bg='#f0f2f5', fg='#7f8c8d').pack(pady=(0,20))
        
        # Stats Frame
        stats_frame = tk.Frame(self.content, bg='#f0f2f5')
        stats_frame.pack(fill='x', pady=20)
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Total quizzes taken
        cursor.execute("SELECT COUNT(*) FROM quiz_attempts WHERE student_id = ? AND status = 'completed'", 
                      (self.user['user_id'],))
        total_quizzes = cursor.fetchone()[0] or 0
        
        # Average score
        cursor.execute("SELECT AVG(percentage) FROM results WHERE student_id = ?", 
                      (self.user['user_id'],))
        avg_result = cursor.fetchone()[0]
        avg_score = avg_result if avg_result else 0
        
        # Subjects passed
        cursor.execute("SELECT COUNT(DISTINCT subject_id) FROM results WHERE student_id = ? AND status = 'pass'", 
                      (self.user['user_id'],))
        passed = cursor.fetchone()[0] or 0
        
        # Pending support
        cursor.execute("SELECT COUNT(*) FROM support_requests WHERE student_id = ? AND status IN ('pending', 'accepted')", 
                      (self.user['user_id'],))
        pending = cursor.fetchone()[0] or 0
        
        # Recent performance trend
        cursor.execute("""
            SELECT percentage, calculated_at FROM results 
            WHERE student_id = ? ORDER BY calculated_at DESC LIMIT 5
        """, (self.user['user_id'],))
        recent_results = cursor.fetchall()
        
        conn.close()
        
        # Stats cards
        stats = [
            ("📚 Total Quizzes", total_quizzes, "#3498db"),
            ("📊 Average Score", f"{avg_score:.1f}%", "#2ecc71"),
            ("✅ Subjects Passed", passed, "#e67e22"),
            ("🆘 Active Support", pending, "#e74c3c")
        ]
        
        for i, (label, value, color) in enumerate(stats):
            card = tk.Frame(stats_frame, bg='white', relief='raised', bd=1)
            card.grid(row=0, column=i, padx=10, pady=10, sticky='nsew')
            stats_frame.grid_columnconfigure(i, weight=1)
            
            tk.Label(card, text=label, font=('Arial', 12), bg='white', fg='#7f8c8d').pack(pady=(15,5))
            tk.Label(card, text=str(value), font=('Arial', 32, 'bold'), bg='white', fg=color).pack(pady=(0,15))
        
        # Quick Actions Buttons
        actions_frame = tk.LabelFrame(self.content, text="⚡ Quick Actions", 
                                      font=('Arial', 14, 'bold'), bg='white')
        actions_frame.pack(fill='x', pady=20)
        
        button_frame = tk.Frame(actions_frame, bg='white')
        button_frame.pack(pady=15)
        
        quick_buttons = [
            ("📝 Take New Quiz", self.take_quiz, "#3498db"),
            ("📈 My Results", self.view_results, "#2ecc71"),
            ("🤝 Request Support", self.request_support, "#e67e22"),
            ("👤 My Profile", self.view_profile, "#9b59b6")
        ]
        
        for i, (text, command, color) in enumerate(quick_buttons):
            btn = tk.Button(button_frame, text=text, font=('Arial', 11, 'bold'),
                           bg=color, fg='white', width=18, height=2,
                           relief='flat', cursor='hand2', command=command)
            btn.grid(row=0, column=i, padx=10)
        
        # Recent Performance Section
        if recent_results:
            recent_frame = tk.LabelFrame(self.content, text="📉 Recent Performance Trend", 
                                         font=('Arial', 14, 'bold'), bg='white')
            recent_frame.pack(fill='x', pady=20)
            
            for result in recent_results[:3]:
                percentage = result[0]
                date = result[1][:10] if result[1] else "Unknown"
                
                result_card = tk.Frame(recent_frame, bg='#f8f9fa', relief='solid', bd=1)
                result_card.pack(fill='x', padx=10, pady=5)
                
                # Color based on percentage
                if percentage >= 60:
                    color = "#2ecc71"
                    status = "✅ Passed"
                else:
                    color = "#e74c3c"
                    status = "❌ Failed"
                
                tk.Label(result_card, text=f"📅 {date}", font=('Arial', 10),
                        bg='#f8f9fa', fg='#7f8c8d').pack(side='left', padx=10, pady=8)
                
                tk.Label(result_card, text=f"Score: {percentage:.1f}%", font=('Arial', 12, 'bold'),
                        bg='#f8f9fa', fg=color).pack(side='left', padx=20, pady=8)
                
                tk.Label(result_card, text=status, font=('Arial', 11),
                        bg='#f8f9fa', fg=color).pack(side='left', padx=10, pady=8)
        
        # Available Subjects Section
        subjects_frame = tk.LabelFrame(self.content, text="📚 Available Subjects for Assessment", 
                                       font=('Arial', 14, 'bold'), bg='white')
        subjects_frame.pack(fill='both', expand=True, pady=20)
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT subject_id, subject_name, subject_code, description 
            FROM subjects WHERE status = 'active'
            ORDER BY subject_name
        """)
        subjects = cursor.fetchall()
        conn.close()
        
        if not subjects:
            tk.Label(subjects_frame, text="No subjects available at the moment.", 
                    font=('Arial', 12), bg='white', fg='red').pack(pady=20)
        else:
            # Create canvas with scrollbar for many subjects
            canvas = tk.Canvas(subjects_frame, bg='white', highlightthickness=0)
            scrollbar = tk.Scrollbar(subjects_frame, orient='vertical', command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg='white')
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor='nw', width=650)
            canvas.configure(yscrollcommand=scrollbar.set)
            
            for subject in subjects:
                subject_id, name, code, description = subject
                
                subject_card = tk.Frame(scrollable_frame, bg='white', relief='solid', bd=1)
                subject_card.pack(fill='x', padx=10, pady=8)
                
                # Check if student has already passed this subject
                conn = self.db.get_connection()
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT status, percentage FROM results 
                    WHERE student_id = ? AND subject_id = ? 
                    ORDER BY calculated_at DESC LIMIT 1
                """, (self.user['user_id'], subject_id))
                last_result = cursor.fetchone()
                conn.close()
                
                title_color = "#2c3e50"
                status_text = ""
                if last_result:
                    if last_result[0] == 'pass':
                        status_text = f"✅ Passed ({last_result[1]:.0f}%)"
                        title_color = "#27ae60"
                    else:
                        status_text = f"❌ Failed ({last_result[1]:.0f}%)"
                
                # Subject title
                title_frame = tk.Frame(subject_card, bg='white')
                title_frame.pack(fill='x', padx=15, pady=(10,0))
                
                tk.Label(title_frame, text=f"📖 {name}", font=('Arial', 14, 'bold'),
                        bg='white', fg=title_color).pack(side='left')
                
                if status_text:
                    tk.Label(title_frame, text=status_text, font=('Arial', 10, 'bold'),
                            bg='white', fg='#e74c3c' if 'Failed' in status_text else '#27ae60').pack(side='right')
                
                tk.Label(subject_card, text=f"Code: {code}", font=('Arial', 10),
                        bg='white', fg='#7f8c8d').pack(anchor='w', padx=15, pady=(5,0))
                
                if description:
                    desc_text = description[:100] + "..." if len(description) > 100 else description
                    tk.Label(subject_card, text=f"📝 {desc_text}", font=('Arial', 10),
                            bg='white', fg='#555', wraplength=600, justify='left').pack(anchor='w', padx=15, pady=(5,0))
                
                # Quiz info
                info_frame = tk.Frame(subject_card, bg='white')
                info_frame.pack(fill='x', padx=15, pady=(10,5))
                
                tk.Label(info_frame, text="⏱️ 10 questions | 10 minutes | MCQ format", 
                        font=('Arial', 9, 'italic'), bg='white', fg='#3498db').pack(side='left')
                
                # Check if already in progress
                conn = self.db.get_connection()
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT attempt_id FROM quiz_attempts 
                    WHERE student_id = ? AND subject_id = ? AND status = 'in_progress'
                """, (self.user['user_id'], subject_id))
                in_progress = cursor.fetchone()
                conn.close()
                
                if in_progress:
                    btn_text = "▶️ Resume Quiz"
                    btn_color = "#f39c12"
                else:
                    btn_text = "🚀 Start Quiz"
                    btn_color = "#2ecc71"
                
                start_btn = tk.Button(subject_card, text=btn_text, font=('Arial', 10, 'bold'),
                                     bg=btn_color, fg='white', relief='flat', cursor='hand2',
                                     command=lambda s=subject_id: self.start_quiz(s))
                start_btn.pack(side='right', padx=15, pady=10)
            
            canvas.pack(side='left', fill='both', expand=True, padx=5, pady=5)
            scrollbar.pack(side='right', fill='y')
    
    def take_quiz(self):
        """Show available subjects for taking quiz"""
        self.clear_content()
        
        tk.Label(self.content, text="📝 Take a Quiz", font=('Arial', 28, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=10)
        
        tk.Label(self.content, text="Select a subject below to start your assessment", 
                font=('Arial', 12), bg='#f0f2f5', fg='#7f8c8d').pack(pady=(0,20))
        
        # Search/filter frame
        search_frame = tk.Frame(self.content, bg='#f0f2f5')
        search_frame.pack(fill='x', pady=10)
        
        tk.Label(search_frame, text="🔍 Search Subject:", font=('Arial', 11),
                bg='#f0f2f5').pack(side='left', padx=10)
        
        search_entry = tk.Entry(search_frame, font=('Arial', 11), width=30)
        search_entry.pack(side='left', padx=10)
        
        subjects_listbox = tk.Listbox(self.content, font=('Arial', 12), height=10)
        subjects_listbox.pack(fill='both', expand=True, padx=50, pady=10)
        
        def search_subjects():
            search_term = search_entry.get().lower()
            subjects_listbox.delete(0, tk.END)
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            if search_term:
                cursor.execute("""
                    SELECT subject_id, subject_name, subject_code 
                    FROM subjects WHERE status = 'active' 
                    AND (LOWER(subject_name) LIKE ? OR LOWER(subject_code) LIKE ?)
                    ORDER BY subject_name
                """, (f'%{search_term}%', f'%{search_term}%'))
            else:
                cursor.execute("SELECT subject_id, subject_name, subject_code FROM subjects WHERE status = 'active' ORDER BY subject_name")
            
            subjects = cursor.fetchall()
            conn.close()
            
            for subject in subjects:
                subjects_listbox.insert(tk.END, f"{subject[1]} ({subject[2]})")
                subjects_listbox.bind('<Double-Button-1>', lambda e, s=subject[0]: self.start_quiz(s))
        
        search_entry.bind('<KeyRelease>', lambda e: search_subjects())
        search_subjects()
        
        tk.Label(self.content, text="💡 Tip: Double-click on any subject to start the quiz", 
                font=('Arial', 10, 'italic'), bg='#f0f2f5', fg='#7f8c8d').pack(pady=10)
        
        back_btn = tk.Button(self.content, text="← Back to Dashboard", font=('Arial', 11, 'bold'),
                            bg='#7f8c8d', fg='white', relief='flat', cursor='hand2',
                            command=self.load_dashboard)
        back_btn.pack(pady=20)
    
    def start_quiz(self, subject_id):
        """Start or resume a quiz for the selected subject"""
        # Check if student already has an in-progress quiz for this subject
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT attempt_id FROM quiz_attempts 
            WHERE student_id = ? AND subject_id = ? AND status = 'in_progress'
        """, (self.user['user_id'], subject_id))
        
        existing = cursor.fetchone()
        conn.close()
        
        if existing:
            if messagebox.askyesno("Resume Quiz", 
                                   "You have an unfinished quiz for this subject.\n\nDo you want to resume it?\n\nClick 'No' to start a new quiz (previous attempt will be lost)."):
                # TODO: Implement resume quiz functionality
                messagebox.showinfo("Info", "Resume quiz feature coming soon. Starting new quiz instead.")
        
        QuizWindow(self.parent, self.db, self.user, subject_id, self.load_dashboard)
    
    def view_results(self):
        ResultWindow(self.parent, self.db, self.user, self.load_dashboard)
    
    def request_support(self):
        SupportWindow(self.parent, self.db, self.user, self.load_dashboard)
    
    def view_profile(self):
        self.clear_content()
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE user_id = ?", (self.user['user_id'],))
        user_data = cursor.fetchone()
        
        # Get additional stats
        cursor.execute("SELECT COUNT(*) FROM quiz_attempts WHERE student_id = ? AND status = 'completed'", 
                      (self.user['user_id'],))
        total_quizzes = cursor.fetchone()[0]
        
        cursor.execute("SELECT AVG(percentage) FROM results WHERE student_id = ?", 
                      (self.user['user_id'],))
        avg_score = cursor.fetchone()[0] or 0
        
        conn.close()
        
        # Header
        tk.Label(self.content, text="👤 My Profile", font=('Arial', 28, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=10)
        
        # Main profile frame
        profile_frame = tk.Frame(self.content, bg='white', relief='raised', bd=2)
        profile_frame.pack(pady=20, padx=100, fill='both', expand=True)
        
        # Avatar/Icon
        avatar_frame = tk.Frame(profile_frame, bg='#667eea', height=100, width=100)
        avatar_frame.pack(pady=20)
        avatar_frame.pack_propagate(False)
        tk.Label(avatar_frame, text="👨‍🎓", font=('Arial', 48), bg='#667eea').pack(expand=True)
        
        # User details
        details_frame = tk.Frame(profile_frame, bg='white')
        details_frame.pack(pady=20, padx=40, fill='both')
        
        fields = [
            ("📛 Full Name", user_data[1]),
            ("📧 Email", user_data[2]),
            ("🎭 Role", user_data[4].capitalize()),
            ("📱 Phone", user_data[5] or "Not provided"),
            ("🏠 Address", user_data[6] or "Not provided"),
            ("📊 Status", user_data[7].capitalize()),
            ("📚 Total Quizzes", str(total_quizzes)),
            ("📈 Average Score", f"{avg_score:.1f}%")
        ]
        
        for i, (label, value) in enumerate(fields):
            row_frame = tk.Frame(details_frame, bg='white')
            row_frame.pack(fill='x', pady=8)
            
            tk.Label(row_frame, text=f"{label}:", font=('Arial', 12, 'bold'),
                    bg='white', width=18, anchor='w').pack(side='left')
            
            # Color coding for status and score
            if label == "📊 Status" and value == "Active":
                fg_color = "#2ecc71"
            elif label == "📈 Average Score":
                try:
                    score = float(value.replace('%', ''))
                    fg_color = "#2ecc71" if score >= 60 else "#e74c3c"
                except:
                    fg_color = "#2c3e50"
            else:
                fg_color = "#2c3e50"
            
            tk.Label(row_frame, text=value, font=('Arial', 12),
                    bg='white', fg=fg_color, anchor='w').pack(side='left', padx=(10,0))
        
        # Edit profile button (disabled for now)
        edit_btn = tk.Button(profile_frame, text="✏️ Edit Profile", font=('Arial', 11, 'bold'),
                            bg='#3498db', fg='white', relief='flat', cursor='hand2',
                            state='disabled')
        edit_btn.pack(pady=(10, 20))
        
        back_btn = tk.Button(profile_frame, text="← Back to Dashboard", font=('Arial', 11, 'bold'),
                            bg='#7f8c8d', fg='white', relief='flat', cursor='hand2',
                            command=self.load_dashboard)
        back_btn.pack(pady=(0, 20))
    
    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.logout_callback()