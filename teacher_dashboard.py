import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

class TeacherDashboard:
    def __init__(self, parent, db, user, logout_callback):
        self.parent = parent
        self.db = db
        self.user = user
        self.logout_callback = logout_callback
        
        self.create_widgets()
        self.load_dashboard()
    
    def create_widgets(self):
        # Navbar
        self.navbar = tk.Frame(self.parent, bg='#2c3e50', height=70)
        self.navbar.pack(fill='x')
        
        # Left side - Logo
        tk.Label(self.navbar, text="🎓 EduSupport - Teacher Portal", font=('Arial', 18, 'bold'),
                bg='#2c3e50', fg='white').pack(side='left', padx=20, pady=15)
        
        # Right side - User info
        user_frame = tk.Frame(self.navbar, bg='#2c3e50')
        user_frame.pack(side='right', padx=20, pady=10)
        
        tk.Label(user_frame, text=f"👋 {self.user['name']}", 
                font=('Arial', 12), bg='#2c3e50', fg='#bdc3c7').pack(side='left', padx=10)
        
        logout_btn = tk.Button(user_frame, text="🚪 Logout", font=('Arial', 10, 'bold'),
                              bg='#e74c3c', fg='white', relief='flat', cursor='hand2',
                              command=self.logout)
        logout_btn.pack(side='left', padx=10)
        
        # Main content frame
        self.content = tk.Frame(self.parent, bg='#f0f2f5')
        self.content.pack(fill='both', expand=True, padx=20, pady=20)
    
    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()
    
    def load_dashboard(self):
        self.clear_content()
        
        # Welcome header
        header_frame = tk.Frame(self.content, bg='#f0f2f5')
        header_frame.pack(fill='x', pady=(0, 20))
        
        tk.Label(header_frame, text="📊 Teacher Dashboard", font=('Arial', 28, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack()
        
        tk.Label(header_frame, text=f"Welcome back, {self.user['name']}! Here's your teaching overview.",
                font=('Arial', 12), bg='#f0f2f5', fg='#7f8c8d').pack(pady=(5,0))
        
        # Get teacher stats
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Total subjects taught
        cursor.execute('''
            SELECT COUNT(*) FROM teacher_subjects WHERE teacher_id = ?
        ''', (self.user['user_id'],))
        total_subjects = cursor.fetchone()[0] or 0
        
        # Total unique students
        cursor.execute('''
            SELECT COUNT(DISTINCT r.student_id) 
            FROM results r
            JOIN teacher_subjects ts ON r.subject_id = ts.subject_id
            WHERE ts.teacher_id = ?
        ''', (self.user['user_id'],))
        total_students = cursor.fetchone()[0] or 0
        
        # Pending support requests
        cursor.execute('''
            SELECT COUNT(*) FROM support_requests sr
            JOIN teacher_subjects ts ON sr.subject_id = ts.subject_id
            WHERE ts.teacher_id = ? AND sr.status = 'pending'
        ''', (self.user['user_id'],))
        pending_requests = cursor.fetchone()[0] or 0
        
        # Weak students (below 60%)
        cursor.execute('''
            SELECT COUNT(DISTINCT r.student_id) 
            FROM results r
            JOIN teacher_subjects ts ON r.subject_id = ts.subject_id
            WHERE ts.teacher_id = ? AND r.percentage < 60
        ''', (self.user['user_id'],))
        weak_students = cursor.fetchone()[0] or 0
        
        # Completed support requests
        cursor.execute('''
            SELECT COUNT(*) FROM support_requests sr
            JOIN teacher_subjects ts ON sr.subject_id = ts.subject_id
            WHERE ts.teacher_id = ? AND sr.status = 'completed'
        ''', (self.user['user_id'],))
        completed_requests = cursor.fetchone()[0] or 0
        
        conn.close()
        
        # Stats cards
        stats_frame = tk.Frame(self.content, bg='#f0f2f5')
        stats_frame.pack(fill='x', pady=20)
        
        stats_data = [
            ("📚 My Subjects", total_subjects, "#3498db", "Subjects you teach"),
            ("👥 Total Students", total_students, "#2ecc71", "Students enrolled"),
            ("⚠️ Weak Students", weak_students, "#e74c3c", "Need attention (below 60%)"),
            ("⏳ Pending Requests", pending_requests, "#f39c12", "Awaiting your response"),
            ("✅ Completed", completed_requests, "#9b59b6", "Resolved requests")
        ]
        
        for i, (label, value, color, tooltip) in enumerate(stats_data):
            card = tk.Frame(stats_frame, bg='white', relief='raised', bd=1)
            card.grid(row=i//3, column=i%3, padx=10, pady=10, sticky='nsew')
            stats_frame.grid_columnconfigure(i%3, weight=1)
            
            tk.Label(card, text=label, font=('Arial', 11, 'bold'), 
                    bg='white', fg='#7f8c8d').pack(pady=(15,5))
            tk.Label(card, text=str(value), font=('Arial', 32, 'bold'), 
                    bg='white', fg=color).pack(pady=(0,5))
            tk.Label(card, text=tooltip, font=('Arial', 8), 
                    bg='white', fg='#95a5a6').pack(pady=(0,15))
        
        # Quick Actions Buttons
        actions_frame = tk.LabelFrame(self.content, text="⚡ Quick Actions", 
                                      font=('Arial', 14, 'bold'), bg='white')
        actions_frame.pack(fill='x', pady=20)
        
        button_frame = tk.Frame(actions_frame, bg='white')
        button_frame.pack(pady=20)
        
        quick_buttons = [
            ("👥 View All Students", self.view_students, "#3498db"),
            ("⚠️ Weak Students", self.view_weak_students, "#e74c3c"),
            ("🤝 Support Requests", self.view_support_requests, "#e67e22"),
            ("📚 My Subjects", self.view_subjects, "#9b59b6"),
            ("📊 Performance Report", self.view_report, "#1abc9c")
        ]
        
        for i, (text, command, color) in enumerate(quick_buttons):
            btn = tk.Button(button_frame, text=text, font=('Arial', 11, 'bold'),
                           bg=color, fg='white', width=18, height=2,
                           relief='flat', cursor='hand2', command=command)
            btn.grid(row=i//3, column=i%3, padx=10, pady=5)
        
        # Recent Support Requests Preview
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT sr.request_id, u.name, s.subject_name, r.percentage, sr.status, sr.requested_at
            FROM support_requests sr
            JOIN users u ON sr.student_id = u.user_id
            JOIN subjects s ON sr.subject_id = s.subject_id
            JOIN results r ON sr.result_id = r.result_id
            JOIN teacher_subjects ts ON sr.subject_id = ts.subject_id
            WHERE ts.teacher_id = ? AND sr.status = 'pending'
            ORDER BY sr.requested_at DESC
            LIMIT 5
        ''', (self.user['user_id'],))
        
        recent_requests = cursor.fetchall()
        conn.close()
        
        if recent_requests:
            recent_frame = tk.LabelFrame(self.content, text="📋 Recent Support Requests", 
                                         font=('Arial', 14, 'bold'), bg='white')
            recent_frame.pack(fill='x', pady=20)
            
            for req in recent_requests:
                req_frame = tk.Frame(recent_frame, bg='#f8f9fa', relief='solid', bd=1)
                req_frame.pack(fill='x', padx=10, pady=5)
                
                tk.Label(req_frame, text=f"👨‍🎓 {req[1]} - {req[2]}", font=('Arial', 11, 'bold'),
                        bg='#f8f9fa', fg='#2c3e50').pack(side='left', padx=15, pady=8)
                
                tk.Label(req_frame, text=f"Score: {req[3]:.1f}%", font=('Arial', 10),
                        bg='#f8f9fa', fg='#e74c3c').pack(side='left', padx=15, pady=8)
                
                tk.Label(req_frame, text=f"📅 {req[5][:10]}", font=('Arial', 9),
                        bg='#f8f9fa', fg='#7f8c8d').pack(side='right', padx=15, pady=8)
                
                respond_btn = tk.Button(req_frame, text="Respond", font=('Arial', 9, 'bold'),
                                       bg='#2ecc71', fg='white', relief='flat', cursor='hand2',
                                       command=lambda rid=req[0]: self.respond_to_request(rid))
                respond_btn.pack(side='right', padx=10, pady=5)
    
    def view_students(self):
        self.clear_content()
        
        tk.Label(self.content, text="👥 My Students", font=('Arial', 24, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=10)
        
        tk.Label(self.content, text="Students who have taken quizzes in your subjects",
                font=('Arial', 12), bg='#f0f2f5', fg='#7f8c8d').pack(pady=(0,20))
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT DISTINCT u.user_id, u.name, u.email, u.phone,
                   COUNT(DISTINCT r.subject_id) as subjects_taken,
                   COUNT(DISTINCT r.result_id) as quizzes_taken,
                   AVG(r.percentage) as avg_score,
                   MAX(r.percentage) as best_score,
                   MIN(r.percentage) as worst_score
            FROM users u
            JOIN results r ON u.user_id = r.student_id
            JOIN teacher_subjects ts ON r.subject_id = ts.subject_id
            WHERE ts.teacher_id = ?
            GROUP BY u.user_id
            ORDER BY avg_score DESC
        ''', (self.user['user_id'],))
        
        students = cursor.fetchall()
        conn.close()
        
        if students:
            # Create treeview with scrollbars
            tree_frame = tk.Frame(self.content, bg='white')
            tree_frame.pack(fill='both', expand=True, pady=10)
            
            columns = ('Name', 'Email', 'Phone', 'Subjects', 'Quizzes', 'Avg Score', 'Best', 'Worst')
            tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
            
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=120)
            
            tree.column('Name', width=150)
            tree.column('Email', width=180)
            
            for student in students:
                avg = f"{student[5]:.1f}%" if student[5] else "N/A"
                best = f"{student[6]:.1f}%" if student[6] else "N/A"
                worst = f"{student[7]:.1f}%" if student[7] else "N/A"
                
                item_id = tree.insert('', 'end', values=(
                    student[1], student[2], student[3] or "N/A", 
                    student[4], student[5] or 0, avg, best, worst
                ))
                
                # Color code based on average score
                if student[5] and student[5] >= 60:
                    tree.tag_configure('good', background='#d5f5e3')
                    tree.item(item_id, tags=('good',))
                elif student[5] and student[5] >= 40:
                    tree.tag_configure('average', background='#fdebd0')
                    tree.item(item_id, tags=('average',))
                elif student[5]:
                    tree.tag_configure('poor', background='#fadbd8')
                    tree.item(item_id, tags=('poor',))
            
            # Scrollbars
            vsb = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
            hsb = ttk.Scrollbar(tree_frame, orient='horizontal', command=tree.xview)
            tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
            
            tree.grid(row=0, column=0, sticky='nsew')
            vsb.grid(row=0, column=1, sticky='ns')
            hsb.grid(row=1, column=0, sticky='ew')
            
            tree_frame.grid_rowconfigure(0, weight=1)
            tree_frame.grid_columnconfigure(0, weight=1)
            
            # Double-click to view student details
            def on_double_click(event):
                selection = tree.selection()
                if selection:
                    item = tree.item(selection[0])
                    values = item['values']
                    for student in students:
                        if student[1] == values[0]:
                            self.view_student_details(student)
                            break
            
            tree.bind('<Double-Button-1>', on_double_click)
            
            tk.Label(self.content, text="💡 Double-click on a student to view detailed performance",
                    font=('Arial', 10, 'italic'), bg='#f0f2f5', fg='#7f8c8d').pack(pady=5)
        else:
            tk.Label(self.content, text="No students found for your subjects.", 
                    font=('Arial', 14), bg='#f0f2f5', fg='#7f8c8d').pack(pady=50)
        
        back_btn = tk.Button(self.content, text="← Back to Dashboard", font=('Arial', 12, 'bold'),
                            bg='#7f8c8d', fg='white', relief='flat', cursor='hand2',
                            command=self.load_dashboard)
        back_btn.pack(pady=20)
    
    def view_student_details(self, student):
        """View detailed performance of a specific student"""
        detail_window = tk.Toplevel(self.parent)
        detail_window.title(f"Student Details - {student[1]}")
        detail_window.geometry="width=800,height=600"
        detail_window.configure(bg='#f0f2f5')
        detail_window.transient(self.parent)
        detail_window.grab_set()
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Get student's quiz results
        cursor.execute('''
            SELECT s.subject_name, r.percentage, r.obtained_marks, r.total_marks, 
                   r.grade, r.status, r.calculated_at
            FROM results r
            JOIN subjects s ON r.subject_id = s.subject_id
            JOIN teacher_subjects ts ON r.subject_id = ts.subject_id
            WHERE r.student_id = ? AND ts.teacher_id = ?
            ORDER BY r.calculated_at DESC
        ''', (student[0], self.user['user_id']))
        
        results = cursor.fetchall()
        conn.close()
        
        # Header
        tk.Label(detail_window, text=f"📊 Student Performance: {student[1]}", 
                font=('Arial', 18, 'bold'), bg='#f0f2f5', fg='#2c3e50').pack(pady=15)
        
        tk.Label(detail_window, text=f"Email: {student[2]} | Phone: {student[3] or 'N/A'}",
                font=('Arial', 11), bg='#f0f2f5', fg='#7f8c8d').pack()
        
        # Stats
        stats_frame = tk.Frame(detail_window, bg='#f0f2f5')
        stats_frame.pack(fill='x', padx=20, pady=20)
        
        stats = [
            ("📚 Quizzes Taken", student[5], "#3498db"),
            ("📊 Avg Score", f"{student[6]:.1f}%" if student[6] else "N/A", "#2ecc71" if (student[6] and student[6] >= 60) else "#e74c3c"),
            ("🏆 Best Score", f"{student[7]:.1f}%" if student[7] else "N/A", "#f39c12"),
            ("⚠️ Worst Score", f"{student[8]:.1f}%" if student[8] else "N/A", "#e74c3c")
        ]
        
        for i, (label, value, color) in enumerate(stats):
            card = tk.Frame(stats_frame, bg='white', relief='raised', bd=1)
            card.grid(row=0, column=i, padx=10, pady=10, sticky='nsew')
            stats_frame.grid_columnconfigure(i, weight=1)
            
            tk.Label(card, text=label, font=('Arial', 11), bg='white', fg='#7f8c8d').pack(pady=(10,5))
            tk.Label(card, text=str(value), font=('Arial', 20, 'bold'), bg='white', fg=color).pack(pady=(0,10))
        
        # Results table
        if results:
            tk.Label(detail_window, text="Quiz History", font=('Arial', 14, 'bold'),
                    bg='#f0f2f5', fg='#2c3e50').pack(pady=10)
            
            tree_frame = tk.Frame(detail_window, bg='white')
            tree_frame.pack(fill='both', expand=True, padx=20, pady=10)
            
            columns = ('Subject', 'Score', 'Percentage', 'Grade', 'Status', 'Date')
            tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=8)
            
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=120)
            
            for result in results:
                status_text = '✅ Pass' if result[5] == 'pass' else '❌ Fail'
                item_id = tree.insert('', 'end', values=(
                    result[0], f"{result[2]}/{result[3]}", f"{result[1]:.1f}%", 
                    result[4], status_text, result[6][:10]
                ))
                
                if result[5] == 'pass':
                    tree.tag_configure('pass', background='#d5f5e3')
                    tree.item(item_id, tags=('pass',))
                else:
                    tree.tag_configure('fail', background='#fadbd8')
                    tree.item(item_id, tags=('fail',))
            
            tree.pack(fill='both', expand=True)
            
            scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
            scrollbar.pack(side='right', fill='y')
            tree.configure(yscrollcommand=scrollbar.set)
        
        close_btn = tk.Button(detail_window, text="Close", font=('Arial', 12),
                             bg='#7f8c8d', fg='white', command=detail_window.destroy)
        close_btn.pack(pady=20)
    
    def view_weak_students(self):
        self.clear_content()
        
        tk.Label(self.content, text="⚠️ Students Needing Academic Support", 
                font=('Arial', 22, 'bold'), bg='#f0f2f5', fg='#e74c3c').pack(pady=10)
        
        tk.Label(self.content, text="Students scoring below 60% - Priority for intervention",
                font=('Arial', 12), bg='#f0f2f5', fg='#7f8c8d').pack(pady=(0,20))
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT u.user_id, u.name, u.email, u.phone, s.subject_name, r.percentage, 
                   r.obtained_marks, r.total_marks, r.calculated_at, sr.status
            FROM results r
            JOIN users u ON r.student_id = u.user_id
            JOIN subjects s ON r.subject_id = s.subject_id
            JOIN teacher_subjects ts ON r.subject_id = ts.subject_id
            LEFT JOIN support_requests sr ON r.result_id = sr.result_id
            WHERE ts.teacher_id = ? AND r.percentage < 60
            ORDER BY r.percentage ASC, r.calculated_at DESC
        ''', (self.user['user_id'],))
        
        weak_students = cursor.fetchall()
        conn.close()
        
        if weak_students:
            # Create notebook for better organization
            notebook = ttk.Notebook(self.content)
            notebook.pack(fill='both', expand=True, pady=10)
            
            # Tab 1: Critical (below 40%)
            critical_frame = tk.Frame(notebook, bg='#f0f2f5')
            notebook.add(critical_frame, text="🔴 Critical (Below 40%)")
            
            # Tab 2: Needs Improvement (40-50%)
            improvement_frame = tk.Frame(notebook, bg='#f0f2f5')
            notebook.add(improvement_frame, text="🟡 Needs Improvement (40-50%)")
            
            # Tab 3: Close to Pass (50-60%)
            close_frame = tk.Frame(notebook, bg='#f0f2f5')
            notebook.add(close_frame, text="🟢 Close to Pass (50-60%)")
            
            for student in weak_students:
                user_id, name, email, phone, subject, percentage, obtained, total, date, support_status = student
                
                # Determine which tab to put this in
                if percentage < 40:
                    parent_frame = critical_frame
                    priority = "🔴 CRITICAL"
                    bg_color = "#fadbd8"
                elif percentage < 50:
                    parent_frame = improvement_frame
                    priority = "🟡 NEEDS IMPROVEMENT"
                    bg_color = "#fdebd0"
                else:
                    parent_frame = close_frame
                    priority = "🟢 CLOSE TO PASS"
                    bg_color = "#d5f5e3"
                
                # Create card
                card = tk.Frame(parent_frame, bg='white', relief='solid', bd=1)
                card.pack(fill='x', padx=10, pady=8)
                
                # Header
                header_frame = tk.Frame(card, bg=bg_color, height=35)
                header_frame.pack(fill='x')
                header_frame.pack_propagate(False)
                
                tk.Label(header_frame, text=f"{name} - {subject}", font=('Arial', 12, 'bold'),
                        bg=bg_color, fg='#2c3e50').pack(side='left', padx=15, pady=5)
                
                tk.Label(header_frame, text=priority, font=('Arial', 10, 'bold'),
                        bg=bg_color, fg='#e74c3c' if percentage < 40 else '#f39c12').pack(side='right', padx=15, pady=5)
                
                # Details
                details_frame = tk.Frame(card, bg='white')
                details_frame.pack(fill='x', padx=15, pady=10)
                
                tk.Label(details_frame, text=f"📧 {email}", font=('Arial', 10),
                        bg='white', fg='#7f8c8d').grid(row=0, column=0, sticky='w', pady=2)
                
                tk.Label(details_frame, text=f"📱 {phone or 'N/A'}", font=('Arial', 10),
                        bg='white', fg='#7f8c8d').grid(row=0, column=1, sticky='w', pady=2)
                
                tk.Label(details_frame, text=f"📊 Score: {obtained}/{total} ({percentage:.1f}%)", 
                        font=('Arial', 11, 'bold'), bg='white', 
                        fg='#e74c3c').grid(row=1, column=0, sticky='w', pady=5)
                
                tk.Label(details_frame, text=f"📅 Date: {date[:10]}", font=('Arial', 10),
                        bg='white', fg='#7f8c8d').grid(row=1, column=1, sticky='w', pady=5)
                
                # Support status
                if support_status:
                    status_text = f"Support: {support_status}"
                    status_color = "#2ecc71" if support_status == 'completed' else "#f39c12"
                    tk.Label(details_frame, text=status_text, font=('Arial', 10),
                            bg='white', fg=status_color).grid(row=2, column=0, sticky='w', pady=2)
                
                # Action buttons
                action_frame = tk.Frame(card, bg='white')
                action_frame.pack(fill='x', padx=15, pady=(0, 10))
                
                tk.Button(action_frame, text="Contact Student", font=('Arial', 9),
                         bg='#3498db', fg='white', relief='flat', cursor='hand2',
                         command=lambda e=email, n=name: self.contact_student(e, n)).pack(side='left', padx=5)
                
                if not support_status or support_status == 'pending':
                    tk.Button(action_frame, text="Create Support Plan", font=('Arial', 9),
                             bg='#e67e22', fg='white', relief='flat', cursor='hand2',
                             command=lambda uid=user_id, sid=student: self.create_support_plan(uid)).pack(side='left', padx=5)
        else:
            tk.Label(self.content, text="🎉 Excellent! No weak students found in your subjects!", 
                    font=('Arial', 16, 'bold'), bg='#f0f2f5', fg='#2ecc71').pack(pady=50)
            tk.Label(self.content, text="All your students are performing well above 60%.",
                    font=('Arial', 12), bg='#f0f2f5', fg='#7f8c8d').pack()
        
        back_btn = tk.Button(self.content, text="← Back to Dashboard", font=('Arial', 12, 'bold'),
                            bg='#7f8c8d', fg='white', relief='flat', cursor='hand2',
                            command=self.load_dashboard)
        back_btn.pack(pady=20)
    
    def view_support_requests(self):
        self.clear_content()
        
        tk.Label(self.content, text="🤝 Student Support Requests", font=('Arial', 24, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=10)
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT sr.request_id, u.name, u.email, s.subject_name, r.percentage, 
                   sr.request_message, sr.status, sr.priority, sr.requested_at,
                   sr.teacher_response
            FROM support_requests sr
            JOIN users u ON sr.student_id = u.user_id
            JOIN subjects s ON sr.subject_id = s.subject_id
            JOIN results r ON sr.result_id = r.result_id
            JOIN teacher_subjects ts ON sr.subject_id = ts.subject_id
            WHERE ts.teacher_id = ? OR sr.teacher_id = ?
            ORDER BY 
                CASE sr.status 
                    WHEN 'pending' THEN 1
                    WHEN 'accepted' THEN 2
                    ELSE 3
                END,
                sr.priority DESC,
                sr.requested_at ASC
        ''', (self.user['user_id'], self.user['user_id']))
        
        requests = cursor.fetchall()
        conn.close()
        
        if requests:
            # Create canvas for scrolling
            canvas = tk.Canvas(self.content, bg='#f0f2f5', highlightthickness=0)
            scrollbar = tk.Scrollbar(self.content, orient='vertical', command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg='#f0f2f5')
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor='nw')
            canvas.configure(yscrollcommand=scrollbar.set)
            
            canvas.pack(side='left', fill='both', expand=True)
            scrollbar.pack(side='right', fill='y')
            
            for req in requests:
                req_id, name, email, subject, percentage, message, status, priority, req_date, response = req
                
                # Color based on priority
                if priority == 'high':
                    header_color = "#fadbd8"
                    priority_text = "🔴 HIGH PRIORITY"
                elif priority == 'medium':
                    header_color = "#fdebd0"
                    priority_text = "🟡 MEDIUM PRIORITY"
                else:
                    header_color = "#d5f5e3"
                    priority_text = "🟢 LOW PRIORITY"
                
                card = tk.Frame(scrollable_frame, bg='white', relief='solid', bd=1)
                card.pack(fill='x', padx=10, pady=10)
                
                # Header
                header_frame = tk.Frame(card, bg=header_color, height=40)
                header_frame.pack(fill='x')
                header_frame.pack_propagate(False)
                
                tk.Label(header_frame, text=f"{name} - {subject}", font=('Arial', 12, 'bold'),
                        bg=header_color, fg='#2c3e50').pack(side='left', padx=15, pady=8)
                
                tk.Label(header_frame, text=priority_text, font=('Arial', 10, 'bold'),
                        bg=header_color, fg='#e74c3c' if priority == 'high' else '#f39c12').pack(side='right', padx=15, pady=8)
                
                # Status badge
                status_frame = tk.Frame(card, bg='white')
                status_frame.pack(fill='x', padx=15, pady=(10,5))
                
                status_text = f"Status: {status.upper()}"
                if status == 'pending':
                    status_bg = "#f39c12"
                elif status == 'accepted':
                    status_bg = "#3498db"
                elif status == 'completed':
                    status_bg = "#2ecc71"
                else:
                    status_bg = "#95a5a6"
                
                tk.Label(status_frame, text=status_text, font=('Arial', 10, 'bold'),
                        bg=status_bg, fg='white', padx=10, pady=2).pack(side='left')
                
                tk.Label(status_frame, text=f"Score: {percentage:.1f}%", font=('Arial', 10),
                        bg='white', fg='#e74c3c').pack(side='right')
                
                # Message
                msg_frame = tk.Frame(card, bg='#f8f9fa', relief='solid', bd=1)
                msg_frame.pack(fill='x', padx=15, pady=10)
                
                tk.Label(msg_frame, text="Student Message:", font=('Arial', 10, 'bold'),
                        bg='#f8f9fa').pack(anchor='w', padx=10, pady=(10,5))
                
                tk.Label(msg_frame, text=message or "No message provided", font=('Arial', 10),
                        bg='#f8f9fa', wraplength=700, justify='left').pack(anchor='w', padx=10, pady=(0,10))
                
                # Response area (if not completed)
                if status != 'completed':
                    response_frame = tk.Frame(card, bg='white')
                    response_frame.pack(fill='x', padx=15, pady=10)
                    
                    tk.Label(response_frame, text="Your Response:", font=('Arial', 10, 'bold'),
                            bg='white').pack(anchor='w')
                    
                    response_text = tk.Text(response_frame, height=4, width=80, font=('Arial', 10))
                    response_text.pack(fill='x', pady=(5,10))
                    
                    if response:
                        response_text.insert('1.0', response)
                    
                    def send_response(rid=req_id, text_widget=response_text):
                        resp = text_widget.get("1.0", tk.END).strip()
                        if not resp:
                            messagebox.showerror("Error", "Please enter a response")
                            return
                        
                        conn = self.db.get_connection()
                        cursor = conn.cursor()
                        cursor.execute('''
                            UPDATE support_requests 
                            SET teacher_response = ?, status = 'accepted', 
                                responded_at = datetime('now'), teacher_id = ?
                            WHERE request_id = ?
                        ''', (resp, self.user['user_id'], rid))
                        conn.commit()
                        conn.close()
                        
                        messagebox.showinfo("Success", "Response sent successfully!")
                        self.view_support_requests()
                    
                    tk.Button(response_frame, text="📤 Send Response", font=('Arial', 10, 'bold'),
                             bg='#2ecc71', fg='white', relief='flat', cursor='hand2',
                             command=send_response).pack(pady=(0,10))
                else:
                    # Show response if completed
                    if response:
                        resp_frame = tk.Frame(card, bg='#e8f8f5', relief='solid', bd=1)
                        resp_frame.pack(fill='x', padx=15, pady=10)
                        
                        tk.Label(resp_frame, text="Teacher Response:", font=('Arial', 10, 'bold'),
                                bg='#e8f8f5').pack(anchor='w', padx=10, pady=(10,5))
                        
                        tk.Label(resp_frame, text=response, font=('Arial', 10),
                                bg='#e8f8f5', wraplength=700, justify='left').pack(anchor='w', padx=10, pady=(0,10))
        else:
            tk.Label(self.content, text="No support requests found.", 
                    font=('Arial', 14), bg='#f0f2f5', fg='#7f8c8d').pack(pady=50)
        
        back_btn = tk.Button(self.content, text="← Back to Dashboard", font=('Arial', 12, 'bold'),
                            bg='#7f8c8d', fg='white', relief='flat', cursor='hand2',
                            command=self.load_dashboard)
        back_btn.pack(pady=20)
    
    def respond_to_request(self, request_id):
        """Quick response to a support request"""
        self.view_support_requests()
    
    def view_subjects(self):
        self.clear_content()
        
        tk.Label(self.content, text="📚 My Subjects", font=('Arial', 24, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=10)
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT s.subject_id, s.subject_name, s.subject_code, s.description, s.credit_hours,
                   COUNT(DISTINCT r.student_id) as total_students,
                   AVG(r.percentage) as avg_performance,
                   COUNT(DISTINCT r.result_id) as total_quizzes
            FROM subjects s
            JOIN teacher_subjects ts ON s.subject_id = ts.subject_id
            LEFT JOIN results r ON s.subject_id = r.subject_id
            WHERE ts.teacher_id = ?
            GROUP BY s.subject_id
        ''', (self.user['user_id'],))
        
        subjects = cursor.fetchall()
        conn.close()
        
        if subjects:
            for subject in subjects:
                subject_id, name, code, description, credits, students, avg_perf, quizzes = subject
                
                card = tk.Frame(self.content, bg='white', relief='raised', bd=1)
                card.pack(fill='x', padx=20, pady=10)
                
                # Header
                header_frame = tk.Frame(card, bg='#ecf0f1')
                header_frame.pack(fill='x')
                
                tk.Label(header_frame, text=f"📖 {name} ({code})", font=('Arial', 14, 'bold'),
                        bg='#ecf0f1', fg='#2c3e50').pack(side='left', padx=15, pady=10)
                
                tk.Label(header_frame, text=f"Credits: {credits}", font=('Arial', 11),
                        bg='#ecf0f1', fg='#7f8c8d').pack(side='right', padx=15, pady=10)
                
                # Body
                body_frame = tk.Frame(card, bg='white')
                body_frame.pack(fill='x', padx=15, pady=10)
                
                if description:
                    tk.Label(body_frame, text=description, font=('Arial', 11),
                            bg='white', wraplength=700, justify='left').pack(anchor='w', pady=(0,10))
                
                stats_frame = tk.Frame(body_frame, bg='white')
                stats_frame.pack(fill='x', pady=5)
                
                tk.Label(stats_frame, text=f"👥 Students: {students or 0}", font=('Arial', 11),
                        bg='white', fg='#3498db').pack(side='left', padx=20)
                
                tk.Label(stats_frame, text=f"📊 Quizzes: {quizzes or 0}", font=('Arial', 11),
                        bg='white', fg='#2ecc71').pack(side='left', padx=20)
                
                if avg_perf:
                    perf_color = "#2ecc71" if avg_perf >= 60 else "#e74c3c"
                    tk.Label(stats_frame, text=f"📈 Avg Performance: {avg_perf:.1f}%", 
                            font=('Arial', 11, 'bold'), bg='white', fg=perf_color).pack(side='left', padx=20)
                
                # View details button
                view_btn = tk.Button(card, text="View Subject Analytics", font=('Arial', 10),
                                    bg='#9b59b6', fg='white', relief='flat', cursor='hand2',
                                    command=lambda sid=subject_id: self.view_subject_analytics(sid))
                view_btn.pack(side='right', padx=15, pady=10)
        else:
            tk.Label(self.content, text="No subjects assigned to you yet.", 
                    font=('Arial', 14), bg='#f0f2f5', fg='#7f8c8d').pack(pady=50)
            tk.Label(self.content, text="Please contact the administrator to assign subjects.", 
                    font=('Arial', 11), bg='#f0f2f5', fg='#3498db').pack()
        
        back_btn = tk.Button(self.content, text="← Back to Dashboard", font=('Arial', 12, 'bold'),
                            bg='#7f8c8d', fg='white', relief='flat', cursor='hand2',
                            command=self.load_dashboard)
        back_btn.pack(pady=20)
    
    def view_subject_analytics(self, subject_id):
        """View detailed analytics for a specific subject"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT subject_name, subject_code FROM subjects WHERE subject_id = ?
        ''', (subject_id,))
        subject = cursor.fetchone()
        
        if not subject:
            return
        
        analytics_window = tk.Toplevel(self.parent)
        analytics_window.title(f"Subject Analytics - {subject[0]}")
        analytics_window.geometry="width=900,height=600"
        analytics_window.configure(bg='#f0f2f5')
        analytics_window.transient(self.parent)
        analytics_window.grab_set()
        
        tk.Label(analytics_window, text=f"📊 Subject Analytics: {subject[0]}", 
                font=('Arial', 18, 'bold'), bg='#f0f2f5', fg='#2c3e50').pack(pady=15)
        
        tk.Label(analytics_window, text=f"Code: {subject[1]}", 
                font=('Arial', 12), bg='#f0f2f5', fg='#7f8c8d').pack()
        
        # Get performance data
        cursor.execute('''
            SELECT 
                COUNT(DISTINCT student_id) as total_students,
                AVG(percentage) as avg_score,
                COUNT(*) as total_attempts,
                SUM(CASE WHEN status = 'pass' THEN 1 ELSE 0 END) as passed,
                SUM(CASE WHEN status = 'fail' THEN 1 ELSE 0 END) as failed,
                MAX(percentage) as best_score,
                MIN(percentage) as worst_score
            FROM results
            WHERE subject_id = ?
        ''', (subject_id,))
        
        stats = cursor.fetchone()
        
        # Stats cards
        stats_frame = tk.Frame(analytics_window, bg='#f0f2f5')
        stats_frame.pack(fill='x', padx=20, pady=20)
        
        stats_data = [
            ("👥 Students", stats[0] or 0, "#3498db"),
            ("📊 Average", f"{stats[1]:.1f}%" if stats[1] else "N/A", "#2ecc71"),
            ("📝 Attempts", stats[2] or 0, "#9b59b6"),
            ("✅ Passed", stats[3] or 0, "#2ecc71"),
            ("❌ Failed", stats[4] or 0, "#e74c3c"),
            ("🏆 Best", f"{stats[5]:.1f}%" if stats[5] else "N/A", "#f39c12"),
            ("⚠️ Worst", f"{stats[6]:.1f}%" if stats[6] else "N/A", "#e74c3c")
        ]
        
        for i, (label, value, color) in enumerate(stats_data):
            card = tk.Frame(stats_frame, bg='white', relief='raised', bd=1)
            card.grid(row=i//4, column=i%4, padx=10, pady=10, sticky='nsew')
            stats_frame.grid_columnconfigure(i%4, weight=1)
            
            tk.Label(card, text=label, font=('Arial', 11), bg='white', fg='#7f8c8d').pack(pady=(10,5))
            tk.Label(card, text=str(value), font=('Arial', 18, 'bold'), bg='white', fg=color).pack(pady=(0,10))
        
        # Student list for this subject
        cursor.execute('''
            SELECT u.name, u.email, r.percentage, r.status, r.calculated_at
            FROM results r
            JOIN users u ON r.student_id = u.user_id
            WHERE r.subject_id = ?
            ORDER BY r.percentage DESC
        ''', (subject_id,))
        
        students = cursor.fetchall()
        conn.close()
        
        if students:
            tk.Label(analytics_window, text="Student Performance", font=('Arial', 14, 'bold'),
                    bg='#f0f2f5', fg='#2c3e50').pack(pady=10)
            
            tree_frame = tk.Frame(analytics_window, bg='white')
            tree_frame.pack(fill='both', expand=True, padx=20, pady=10)
            
            columns = ('Student Name', 'Email', 'Score', 'Status', 'Date')
            tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=10)
            
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=150)
            
            for student in students:
                status_text = '✅ Pass' if student[3] == 'pass' else '❌ Fail'
                item_id = tree.insert('', 'end', values=(
                    student[0], student[1], f"{student[2]:.1f}%", status_text, student[4][:10]
                ))
                
                if student[3] == 'pass':
                    tree.tag_configure('pass', background='#d5f5e3')
                    tree.item(item_id, tags=('pass',))
                else:
                    tree.tag_configure('fail', background='#fadbd8')
                    tree.item(item_id, tags=('fail',))
            
            tree.pack(fill='both', expand=True)
            
            scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
            scrollbar.pack(side='right', fill='y')
            tree.configure(yscrollcommand=scrollbar.set)
        
        close_btn = tk.Button(analytics_window, text="Close", font=('Arial', 12),
                             bg='#7f8c8d', fg='white', command=analytics_window.destroy)
        close_btn.pack(pady=20)
    
    def view_report(self):
        """Generate and view performance report"""
        self.clear_content()
        
        tk.Label(self.content, text="📊 Performance Report", font=('Arial', 24, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=10)
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Overall statistics
        cursor.execute('''
            SELECT 
                COUNT(DISTINCT u.user_id) as total_students,
                AVG(r.percentage) as overall_avg,
                COUNT(DISTINCT r.subject_id) as total_subjects,
                COUNT(r.result_id) as total_quizzes,
                SUM(CASE WHEN r.status = 'pass' THEN 1 ELSE 0 END) as total_passed,
                SUM(CASE WHEN r.status = 'fail' THEN 1 ELSE 0 END) as total_failed
            FROM results r
            JOIN teacher_subjects ts ON r.subject_id = ts.subject_id
            JOIN users u ON r.student_id = u.user_id
            WHERE ts.teacher_id = ?
        ''', (self.user['user_id'],))
        
        stats = cursor.fetchone()
        
        # Stats cards
        stats_frame = tk.Frame(self.content, bg='#f0f2f5')
        stats_frame.pack(fill='x', pady=20)
        
        report_stats = [
            ("📊 Overall Average", f"{stats[1]:.1f}%" if stats[1] else "N/A", "#2ecc71" if (stats[1] and stats[1] >= 60) else "#e74c3c"),
            ("👥 Total Students", stats[0] or 0, "#3498db"),
            ("📚 Subjects", stats[2] or 0, "#9b59b6"),
            ("📝 Total Quizzes", stats[3] or 0, "#f39c12"),
            ("✅ Passed Quizzes", stats[4] or 0, "#2ecc71"),
            ("❌ Failed Quizzes", stats[5] or 0, "#e74c3c")
        ]
        
        for i, (label, value, color) in enumerate(report_stats):
            card = tk.Frame(stats_frame, bg='white', relief='raised', bd=1)
            card.grid(row=i//3, column=i%3, padx=10, pady=10, sticky='nsew')
            stats_frame.grid_columnconfigure(i%3, weight=1)
            
            tk.Label(card, text=label, font=('Arial', 11), bg='white', fg='#7f8c8d').pack(pady=(15,5))
            tk.Label(card, text=str(value), font=('Arial', 24, 'bold'), bg='white', fg=color).pack(pady=(0,15))
        
        # Success rate
        if stats[3] and stats[3] > 0:
            success_rate = (stats[4] / stats[3]) * 100
            tk.Label(self.content, text=f"🎯 Overall Success Rate: {success_rate:.1f}%", 
                    font=('Arial', 14, 'bold'), bg='#f0f2f5', 
                    fg='#2ecc71' if success_rate >= 60 else '#e74c3c').pack(pady=10)
        
        # Export button
        def export_report():
            from datetime import datetime
            filename = f"report_{self.user['name']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            try:
                with open(filename, 'w') as f:
                    f.write("="*60 + "\n")
                    f.write(f"EDUSUPPORT - TEACHER PERFORMANCE REPORT\n")
                    f.write(f"Teacher: {self.user['name']}\n")
                    f.write(f"Email: {self.user['email']}\n")
                    f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write("="*60 + "\n\n")
                    
                    f.write("OVERALL STATISTICS\n")
                    f.write("-"*40 + "\n")
                    f.write(f"Total Students: {stats[0] or 0}\n")
                    f.write(f"Overall Average: {stats[1]:.1f}%\n" if stats[1] else "Overall Average: N/A\n")
                    f.write(f"Total Subjects: {stats[2] or 0}\n")
                    f.write(f"Total Quizzes: {stats[3] or 0}\n")
                    f.write(f"Passed Quizzes: {stats[4] or 0}\n")
                    f.write(f"Failed Quizzes: {stats[5] or 0}\n")
                    f.write(f"Success Rate: {success_rate:.1f}%\n\n")
                    
                    f.write("="*60 + "\n")
                    f.write("END OF REPORT\n")
                    f.write("="*60 + "\n")
                
                messagebox.showinfo("Export Successful", f"Report exported to:\n{filename}")
            except Exception as e:
                messagebox.showerror("Export Failed", f"Error: {str(e)}")
        
        export_btn = tk.Button(self.content, text="📎 Export Report", font=('Arial', 12, 'bold'),
                              bg='#3498db', fg='white', relief='flat', cursor='hand2',
                              command=export_report)
        export_btn.pack(pady=20)
        
        back_btn = tk.Button(self.content, text="← Back to Dashboard", font=('Arial', 12, 'bold'),
                            bg='#7f8c8d', fg='white', relief='flat', cursor='hand2',
                            command=self.load_dashboard)
        back_btn.pack(pady=10)
    
    def contact_student(self, email, name):
        """Simulate contacting a student"""
        messagebox.showinfo("Contact Student", 
                           f"📧 Compose email to: {email}\n\n"
                           f"Student: {name}\n\n"
                           f"Note: In a full implementation, this would open your email client or send an in-app message.")
    
    def create_support_plan(self, student_id):
        """Create a support plan for a weak student"""
        messagebox.showinfo("Support Plan", 
                           "In a full implementation, this would allow you to:\n\n"
                           "• Create a personalized study plan\n"
                           "• Schedule extra classes\n"
                           "• Assign additional resources\n"
                           "• Track student progress\n\n"
                           "This feature is coming soon!")
    
    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.logout_callback()