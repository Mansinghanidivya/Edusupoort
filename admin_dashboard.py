import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3

class AdminDashboard:
    def __init__(self, parent, db, user, logout_callback):
        self.parent = parent
        self.db = db
        self.user = user
        self.logout_callback = logout_callback
        
        self.create_widgets()
        self.load_dashboard()
    
    def create_widgets(self):
        # Navbar
        self.navbar = tk.Frame(self.parent, bg='#1a1a2e', height=70)
        self.navbar.pack(fill='x')
        
        tk.Label(self.navbar, text="🎓 EduSupport - Admin Portal", font=('Arial', 18, 'bold'),
                bg='#1a1a2e', fg='white').pack(side='left', padx=20, pady=15)
        
        # User info
        user_frame = tk.Frame(self.navbar, bg='#1a1a2e')
        user_frame.pack(side='right', padx=20, pady=15)
        
        tk.Label(user_frame, text=f"👑 {self.user['name']}", 
                font=('Arial', 12), bg='#1a1a2e', fg='#bdc3c7').pack(side='left', padx=10)
        
        logout_btn = tk.Button(user_frame, text="🚪 Logout", font=('Arial', 10, 'bold'),
                              bg='#e74c3c', fg='white', relief='flat', cursor='hand2',
                              command=self.logout)
        logout_btn.pack(side='left', padx=10)
        
        # Content frame
        self.content = tk.Frame(self.parent, bg='#f0f2f5')
        self.content.pack(fill='both', expand=True, padx=20, pady=20)
    
    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()
    
    def load_dashboard(self):
        self.clear_content()
        
        # Header
        header_frame = tk.Frame(self.content, bg='#f0f2f5')
        header_frame.pack(fill='x', pady=(0, 20))
        
        tk.Label(header_frame, text="📊 Admin Dashboard", font=('Arial', 28, 'bold'),
                bg='#f0f2f5', fg='#1a1a2e').pack()
        
        tk.Label(header_frame, text="System Overview & Management", font=('Arial', 12),
                bg='#f0f2f5', fg='#7f8c8d').pack(pady=(5,0))
        
        # Stats
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'student'")
        total_students = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'teacher'")
        total_teachers = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT COUNT(*) FROM subjects")
        total_subjects = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT COUNT(*) FROM questions")
        total_questions = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT COUNT(*) FROM support_requests WHERE status = 'pending'")
        pending_support = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT COUNT(*) FROM quiz_attempts WHERE status = 'completed'")
        total_quizzes = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT AVG(percentage) FROM results")
        avg_score = cursor.fetchone()[0] or 0
        
        conn.close()
        
        # Stats cards
        stats_frame = tk.Frame(self.content, bg='#f0f2f5')
        stats_frame.pack(fill='x', pady=20)
        
        stats = [
            ("👥 Students", total_students, "#3498db", "Registered students"),
            ("👨‍🏫 Teachers", total_teachers, "#2ecc71", "Registered teachers"),
            ("📚 Subjects", total_subjects, "#e67e22", "Available subjects"),
            ("❓ Questions", total_questions, "#9b59b6", "Total questions in bank"),
            ("📝 Quizzes", total_quizzes, "#1abc9c", "Completed quizzes"),
            ("📊 Avg Score", f"{avg_score:.1f}%", "#f39c12", "Overall average score"),
            ("🆘 Pending", pending_support, "#e74c3c", "Pending support requests")
        ]
        
        for i, (label, value, color, tooltip) in enumerate(stats):
            card = tk.Frame(stats_frame, bg='white', relief='raised', bd=1)
            card.grid(row=i//4, column=i%4, padx=10, pady=10, sticky='nsew')
            stats_frame.grid_columnconfigure(i%4, weight=1)
            
            tk.Label(card, text=label, font=('Arial', 11, 'bold'), 
                    bg='white', fg='#7f8c8d').pack(pady=(15,5))
            tk.Label(card, text=str(value), font=('Arial', 28, 'bold'), 
                    bg='white', fg=color).pack(pady=(0,5))
            tk.Label(card, text=tooltip, font=('Arial', 8), 
                    bg='white', fg='#95a5a6').pack(pady=(0,15))
        
        # Management Buttons
        buttons_frame = tk.LabelFrame(self.content, text="⚡ System Management", 
                                      font=('Arial', 14, 'bold'), bg='white')
        buttons_frame.pack(fill='x', pady=20)
        
        button_container = tk.Frame(buttons_frame, bg='white')
        button_container.pack(pady=20)
        
        buttons = [
            ("👥 Manage Students", self.manage_students, "#3498db"),
            ("👨‍🏫 Manage Teachers", self.manage_teachers, "#2ecc71"),
            ("📚 Manage Subjects", self.manage_subjects, "#e67e22"),
            ("🔗 Assign Subjects to Teachers", self.assign_subjects_to_teachers, "#9b59b6"),
            ("❓ Manage Questions", self.manage_questions, "#1abc9c"),
            ("📊 View Reports", self.view_reports, "#e74c3c")
        ]
        
        for i, (text, command, color) in enumerate(buttons):
            btn = tk.Button(button_container, text=text, font=('Arial', 11, 'bold'),
                           bg=color, fg='white', width=22, height=2,
                           relief='flat', cursor='hand2', command=command)
            btn.grid(row=i//3, column=i%3, padx=10, pady=8)
    
    def manage_students(self):
        self.clear_content()
        
        tk.Label(self.content, text="👥 Manage Students", font=('Arial', 24, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=10)
        
        # Add Student Button
        add_frame = tk.Frame(self.content, bg='#f0f2f5')
        add_frame.pack(fill='x', pady=10)
        
        tk.Button(add_frame, text="+ Add New Student", font=('Arial', 12, 'bold'),
                 bg='#2ecc71', fg='white', relief='flat', cursor='hand2',
                 command=self.add_student).pack(side='right', padx=20)
        
        # Search frame
        search_frame = tk.Frame(self.content, bg='#f0f2f5')
        search_frame.pack(fill='x', pady=10)
        
        tk.Label(search_frame, text="🔍 Search:", font=('Arial', 11),
                bg='#f0f2f5').pack(side='left', padx=10)
        
        search_entry = tk.Entry(search_frame, font=('Arial', 11), width=30)
        search_entry.pack(side='left', padx=10)
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT user_id, name, email, phone, status, created_at FROM users WHERE role = 'student' ORDER BY name")
        students = cursor.fetchall()
        conn.close()
        
        # Treeview frame
        tree_frame = tk.Frame(self.content, bg='white')
        tree_frame.pack(fill='both', expand=True, pady=10)
        
        columns = ('ID', 'Name', 'Email', 'Phone', 'Status', 'Joined', 'Actions')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            if col == 'Actions':
                tree.column(col, width=80)
            elif col == 'Name':
                tree.column(col, width=150)
            elif col == 'Email':
                tree.column(col, width=180)
            else:
                tree.column(col, width=100)
        
        self.populate_student_tree(tree, students)
        
        # Search functionality
        def search_students():
            search_term = search_entry.get().lower()
            filtered = [s for s in students if search_term in s[1].lower() or search_term in s[2].lower()]
            self.populate_student_tree(tree, filtered)
        
        search_entry.bind('<KeyRelease>', lambda e: search_students())
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient='horizontal', command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Double-click to edit
        def on_double_click(event):
            selection = tree.selection()
            if selection:
                item = tree.item(selection[0])
                values = item['values']
                self.edit_student(values[0], values[1], values[2], values[3])
        
        tree.bind('<Double-Button-1>', on_double_click)
        
        tk.Label(self.content, text="💡 Double-click on a student to edit", 
                font=('Arial', 10, 'italic'), bg='#f0f2f5', fg='#7f8c8d').pack(pady=5)
        
        back_btn = tk.Button(self.content, text="← Back to Dashboard", font=('Arial', 12, 'bold'),
                            bg='#7f8c8d', fg='white', relief='flat', cursor='hand2',
                            command=self.load_dashboard)
        back_btn.pack(pady=20)
    
    def populate_student_tree(self, tree, students):
        for item in tree.get_children():
            tree.delete(item)
        
        for student in students:
            status_color = "🟢 Active" if student[4] == 'active' else "🔴 Inactive"
            tree.insert('', 'end', values=(
                student[0], student[1], student[2], student[3] or '-', 
                status_color, (student[5][:10] if student[5] else 'N/A'), 
                "✏️ Edit"
            ))
    
    def add_student(self):
        dialog = tk.Toplevel(self.parent)
        dialog.title("Add Student")
        dialog.geometry="width=450,height=550"
        dialog.configure(bg='white')
        dialog.transient(self.parent)
        dialog.grab_set()
        
        tk.Label(dialog, text="Add New Student", font=('Arial', 20, 'bold'),
                bg='white', fg='#2c3e50').pack(pady=20)
        
        fields = {}
        
        fields['name'] = self.create_form_field(dialog, "Full Name:", 0)
        fields['email'] = self.create_form_field(dialog, "Email:", 1)
        fields['password'] = self.create_form_field(dialog, "Password:", 2, show='*')
        fields['phone'] = self.create_form_field(dialog, "Phone (Optional):", 3)
        fields['address'] = self.create_form_field(dialog, "Address (Optional):", 4, is_text=True)
        
        def save():
            name = fields['name'].get().strip()
            email = fields['email'].get().strip()
            password = fields['password'].get()
            phone = fields['phone'].get().strip()
            address = fields['address'].get("1.0", tk.END).strip()
            
            if not all([name, email, password]):
                messagebox.showerror("Error", "Name, Email and Password are required")
                return
            
            if len(password) < 6:
                messagebox.showerror("Error", "Password must be at least 6 characters")
                return
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            hashed = self.db.hash_password(password)
            
            try:
                cursor.execute('''
                    INSERT INTO users (name, email, password, role, phone, address, status)
                    VALUES (?, ?, ?, 'student', ?, ?, 'active')
                ''', (name, email, hashed, phone, address))
                conn.commit()
                messagebox.showinfo("Success", f"Student {name} added successfully!")
                dialog.destroy()
                self.manage_students()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Email already exists!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add student: {e}")
            finally:
                conn.close()
        
        btn_frame = tk.Frame(dialog, bg='white')
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="Save Student", font=('Arial', 12, 'bold'),
                 bg='#2ecc71', fg='white', relief='flat', cursor='hand2',
                 command=save).pack(side='left', padx=10)
        
        tk.Button(btn_frame, text="Cancel", font=('Arial', 12, 'bold'),
                 bg='#95a5a6', fg='white', relief='flat', cursor='hand2',
                 command=dialog.destroy).pack(side='left', padx=10)
    
    def create_form_field(self, parent, label, row, show=None, is_text=False):
        tk.Label(parent, text=label, font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(15,5))
        if is_text:
            widget = tk.Text(parent, height=3, width=45, font=('Arial', 11))
            widget.pack(padx=30, pady=(0,10))
        else:
            widget = tk.Entry(parent, font=('Arial', 11), width=45, show=show if show else '')
            widget.pack(padx=30, pady=(0,10))
        return widget
    
    def edit_student(self, student_id, name, email, phone):
        dialog = tk.Toplevel(self.parent)
        dialog.title("Edit Student")
        dialog.geometry="width=450,height=550"
        dialog.configure(bg='white')
        dialog.transient(self.parent)
        dialog.grab_set()
        
        tk.Label(dialog, text="Edit Student", font=('Arial', 20, 'bold'),
                bg='white', fg='#2c3e50').pack(pady=20)
        
        # Get full student data
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name, email, phone, address, status FROM users WHERE user_id = ?", (student_id,))
        student_data = cursor.fetchone()
        conn.close()
        
        if not student_data:
            dialog.destroy()
            return
        
        tk.Label(dialog, text="Name:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(10,5))
        name_entry = tk.Entry(dialog, font=('Arial', 11), width=45)
        name_entry.insert(0, student_data[0])
        name_entry.pack(padx=30, pady=(0,10))
        
        tk.Label(dialog, text="Email:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(5,5))
        email_entry = tk.Entry(dialog, font=('Arial', 11), width=45)
        email_entry.insert(0, student_data[1])
        email_entry.pack(padx=30, pady=(0,10))
        
        tk.Label(dialog, text="Phone:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(5,5))
        phone_entry = tk.Entry(dialog, font=('Arial', 11), width=45)
        phone_entry.insert(0, student_data[2] or '')
        phone_entry.pack(padx=30, pady=(0,10))
        
        tk.Label(dialog, text="Address:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(5,5))
        address_text = tk.Text(dialog, height=3, width=45, font=('Arial', 11))
        address_text.insert('1.0', student_data[3] or '')
        address_text.pack(padx=30, pady=(0,10))
        
        tk.Label(dialog, text="Status:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(5,5))
        status_var = tk.StringVar(value=student_data[4])
        status_frame = tk.Frame(dialog, bg='white')
        status_frame.pack(anchor='w', padx=30, pady=(0,10))
        tk.Radiobutton(status_frame, text="Active", variable=status_var, value="active", bg='white').pack(side='left', padx=5)
        tk.Radiobutton(status_frame, text="Inactive", variable=status_var, value="inactive", bg='white').pack(side='left', padx=5)
        
        tk.Label(dialog, text="New Password (leave blank to keep current):", 
                font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(15,5))
        password_entry = tk.Entry(dialog, font=('Arial', 11), width=45, show='*')
        password_entry.pack(padx=30, pady=(0,10))
        
        def save():
            new_name = name_entry.get().strip()
            new_email = email_entry.get().strip()
            new_phone = phone_entry.get().strip()
            new_address = address_text.get("1.0", tk.END).strip()
            new_status = status_var.get()
            new_password = password_entry.get()
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            try:
                if new_password:
                    hashed = self.db.hash_password(new_password)
                    cursor.execute('''
                        UPDATE users SET name = ?, email = ?, phone = ?, address = ?, status = ?, password = ?
                        WHERE user_id = ?
                    ''', (new_name, new_email, new_phone, new_address, new_status, hashed, student_id))
                else:
                    cursor.execute('''
                        UPDATE users SET name = ?, email = ?, phone = ?, address = ?, status = ?
                        WHERE user_id = ?
                    ''', (new_name, new_email, new_phone, new_address, new_status, student_id))
                
                conn.commit()
                messagebox.showinfo("Success", "Student updated successfully!")
                dialog.destroy()
                self.manage_students()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Email already exists!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update: {e}")
            finally:
                conn.close()
        
        btn_frame = tk.Frame(dialog, bg='white')
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="Save Changes", font=('Arial', 12, 'bold'),
                 bg='#2ecc71', fg='white', relief='flat', cursor='hand2',
                 command=save).pack(side='left', padx=10)
        
        tk.Button(btn_frame, text="Cancel", font=('Arial', 12, 'bold'),
                 bg='#95a5a6', fg='white', relief='flat', cursor='hand2',
                 command=dialog.destroy).pack(side='left', padx=10)
    
    def manage_teachers(self):
        self.clear_content()
        
        tk.Label(self.content, text="👨‍🏫 Manage Teachers", font=('Arial', 24, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=10)
        
        add_frame = tk.Frame(self.content, bg='#f0f2f5')
        add_frame.pack(fill='x', pady=10)
        
        tk.Button(add_frame, text="+ Add New Teacher", font=('Arial', 12, 'bold'),
                 bg='#2ecc71', fg='white', relief='flat', cursor='hand2',
                 command=self.add_teacher).pack(side='right', padx=20)
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT user_id, name, email, phone, status, created_at FROM users WHERE role = 'teacher' ORDER BY name")
        teachers = cursor.fetchall()
        conn.close()
        
        if teachers:
            tree_frame = tk.Frame(self.content, bg='white')
            tree_frame.pack(fill='both', expand=True, pady=10)
            
            columns = ('ID', 'Name', 'Email', 'Phone', 'Status', 'Joined', 'Actions')
            tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
            
            for col in columns:
                tree.heading(col, text=col)
                if col == 'Actions':
                    tree.column(col, width=150)
                elif col == 'Name':
                    tree.column(col, width=150)
                elif col == 'Email':
                    tree.column(col, width=180)
                else:
                    tree.column(col, width=100)
            
            for teacher in teachers:
                status_text = "🟢 Active" if teacher[4] == 'active' else "🔴 Inactive"
                tree.insert('', 'end', values=(
                    teacher[0], teacher[1], teacher[2], teacher[3] or '-', 
                    status_text, (teacher[5][:10] if teacher[5] else 'N/A'),
                    "✏️ Edit | 🔗 Assign Subjects"
                ))
            
            # Scrollbars
            vsb = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
            hsb = ttk.Scrollbar(tree_frame, orient='horizontal', command=tree.xview)
            tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
            
            tree.grid(row=0, column=0, sticky='nsew')
            vsb.grid(row=0, column=1, sticky='ns')
            hsb.grid(row=1, column=0, sticky='ew')
            
            tree_frame.grid_rowconfigure(0, weight=1)
            tree_frame.grid_columnconfigure(0, weight=1)
            
            def on_action(event):
                selection = tree.selection()
                if selection:
                    item = tree.item(selection[0])
                    values = item['values']
                    teacher_id = values[0]
                    
                    action = simpledialog.askstring("Action", "Enter 'edit', 'assign', or 'delete':", parent=self.content)
                    if action == 'edit':
                        self.edit_teacher(teacher_id, values[1], values[2], values[3])
                    elif action == 'assign':
                        self.assign_subjects_to_teacher(teacher_id, values[1])
                    elif action == 'delete':
                        if messagebox.askyesno("Confirm", f"Delete teacher {values[1]}?"):
                            conn = self.db.get_connection()
                            cursor = conn.cursor()
                            cursor.execute("DELETE FROM users WHERE user_id = ?", (teacher_id,))
                            conn.commit()
                            conn.close()
                            self.manage_teachers()
            
            tree.bind('<Double-1>', on_action)
            
            tk.Label(self.content, text="💡 Double-click on a teacher to edit, assign subjects, or delete", 
                    font=('Arial', 10, 'italic'), bg='#f0f2f5', fg='#7f8c8d').pack(pady=5)
        
        back_btn = tk.Button(self.content, text="← Back to Dashboard", font=('Arial', 12, 'bold'),
                            bg='#7f8c8d', fg='white', relief='flat', cursor='hand2',
                            command=self.load_dashboard)
        back_btn.pack(pady=20)
    
    def add_teacher(self):
        dialog = tk.Toplevel(self.parent)
        dialog.title("Add Teacher")
        dialog.geometry="width=450,height=500"
        dialog.configure(bg='white')
        dialog.transient(self.parent)
        dialog.grab_set()
        
        tk.Label(dialog, text="Add New Teacher", font=('Arial', 20, 'bold'),
                bg='white', fg='#2c3e50').pack(pady=20)
        
        fields = {}
        
        fields['name'] = self.create_form_field(dialog, "Full Name:", 0)
        fields['email'] = self.create_form_field(dialog, "Email:", 1)
        fields['password'] = self.create_form_field(dialog, "Password:", 2, show='*')
        fields['phone'] = self.create_form_field(dialog, "Phone (Optional):", 3)
        fields['address'] = self.create_form_field(dialog, "Address (Optional):", 4, is_text=True)
        
        def save():
            name = fields['name'].get().strip()
            email = fields['email'].get().strip()
            password = fields['password'].get()
            phone = fields['phone'].get().strip()
            address = fields['address'].get("1.0", tk.END).strip()
            
            if not all([name, email, password]):
                messagebox.showerror("Error", "Name, Email and Password are required")
                return
            
            if len(password) < 6:
                messagebox.showerror("Error", "Password must be at least 6 characters")
                return
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            hashed = self.db.hash_password(password)
            
            try:
                cursor.execute('''
                    INSERT INTO users (name, email, password, role, phone, address, status)
                    VALUES (?, ?, ?, 'teacher', ?, ?, 'active')
                ''', (name, email, hashed, phone, address))
                conn.commit()
                messagebox.showinfo("Success", f"Teacher {name} added successfully!")
                dialog.destroy()
                self.manage_teachers()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Email already exists!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add teacher: {e}")
            finally:
                conn.close()
        
        btn_frame = tk.Frame(dialog, bg='white')
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="Save Teacher", font=('Arial', 12, 'bold'),
                 bg='#2ecc71', fg='white', relief='flat', cursor='hand2',
                 command=save).pack(side='left', padx=10)
        
        tk.Button(btn_frame, text="Cancel", font=('Arial', 12, 'bold'),
                 bg='#95a5a6', fg='white', relief='flat', cursor='hand2',
                 command=dialog.destroy).pack(side='left', padx=10)
    
    def edit_teacher(self, teacher_id, name, email, phone):
        dialog = tk.Toplevel(self.parent)
        dialog.title("Edit Teacher")
        dialog.geometry="width=450,height=500"
        dialog.configure(bg='white')
        dialog.transient(self.parent)
        dialog.grab_set()
        
        tk.Label(dialog, text="Edit Teacher", font=('Arial', 20, 'bold'),
                bg='white', fg='#2c3e50').pack(pady=20)
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name, email, phone, address, status FROM users WHERE user_id = ?", (teacher_id,))
        teacher_data = cursor.fetchone()
        conn.close()
        
        if not teacher_data:
            dialog.destroy()
            return
        
        tk.Label(dialog, text="Name:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(10,5))
        name_entry = tk.Entry(dialog, font=('Arial', 11), width=45)
        name_entry.insert(0, teacher_data[0])
        name_entry.pack(padx=30, pady=(0,10))
        
        tk.Label(dialog, text="Email:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(5,5))
        email_entry = tk.Entry(dialog, font=('Arial', 11), width=45)
        email_entry.insert(0, teacher_data[1])
        email_entry.pack(padx=30, pady=(0,10))
        
        tk.Label(dialog, text="Phone:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(5,5))
        phone_entry = tk.Entry(dialog, font=('Arial', 11), width=45)
        phone_entry.insert(0, teacher_data[2] or '')
        phone_entry.pack(padx=30, pady=(0,10))
        
        tk.Label(dialog, text="Address:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(5,5))
        address_text = tk.Text(dialog, height=3, width=45, font=('Arial', 11))
        address_text.insert('1.0', teacher_data[3] or '')
        address_text.pack(padx=30, pady=(0,10))
        
        tk.Label(dialog, text="Status:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(5,5))
        status_var = tk.StringVar(value=teacher_data[4])
        status_frame = tk.Frame(dialog, bg='white')
        status_frame.pack(anchor='w', padx=30, pady=(0,10))
        tk.Radiobutton(status_frame, text="Active", variable=status_var, value="active", bg='white').pack(side='left', padx=5)
        tk.Radiobutton(status_frame, text="Inactive", variable=status_var, value="inactive", bg='white').pack(side='left', padx=5)
        
        tk.Label(dialog, text="New Password (leave blank to keep current):", 
                font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(15,5))
        password_entry = tk.Entry(dialog, font=('Arial', 11), width=45, show='*')
        password_entry.pack(padx=30, pady=(0,10))
        
        def save():
            new_name = name_entry.get().strip()
            new_email = email_entry.get().strip()
            new_phone = phone_entry.get().strip()
            new_address = address_text.get("1.0", tk.END).strip()
            new_status = status_var.get()
            new_password = password_entry.get()
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            try:
                if new_password:
                    hashed = self.db.hash_password(new_password)
                    cursor.execute('''
                        UPDATE users SET name = ?, email = ?, phone = ?, address = ?, status = ?, password = ?
                        WHERE user_id = ?
                    ''', (new_name, new_email, new_phone, new_address, new_status, hashed, teacher_id))
                else:
                    cursor.execute('''
                        UPDATE users SET name = ?, email = ?, phone = ?, address = ?, status = ?
                        WHERE user_id = ?
                    ''', (new_name, new_email, new_phone, new_address, new_status, teacher_id))
                
                conn.commit()
                messagebox.showinfo("Success", "Teacher updated successfully!")
                dialog.destroy()
                self.manage_teachers()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Email already exists!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update: {e}")
            finally:
                conn.close()
        
        btn_frame = tk.Frame(dialog, bg='white')
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="Save Changes", font=('Arial', 12, 'bold'),
                 bg='#2ecc71', fg='white', relief='flat', cursor='hand2',
                 command=save).pack(side='left', padx=10)
        
        tk.Button(btn_frame, text="Cancel", font=('Arial', 12, 'bold'),
                 bg='#95a5a6', fg='white', relief='flat', cursor='hand2',
                 command=dialog.destroy).pack(side='left', padx=10)
    
    # ============================================
    # TEACHER-SUBJECT ASSIGNMENT (NEW FEATURE)
    # ============================================
    
    def assign_subjects_to_teachers(self):
        """Main method to assign subjects to teachers"""
        self.clear_content()
        
        tk.Label(self.content, text="🔗 Assign Subjects to Teachers", font=('Arial', 24, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=10)
        
        tk.Label(self.content, text="Select a teacher and assign subjects they will teach",
                font=('Arial', 12), bg='#f0f2f5', fg='#7f8c8d').pack(pady=(0,20))
        
        # Main container
        main_frame = tk.Frame(self.content, bg='#f0f2f5')
        main_frame.pack(fill='both', expand=True)
        
        # Left side - Teachers list
        left_frame = tk.LabelFrame(main_frame, text="👨‍🏫 Teachers", font=('Arial', 12, 'bold'), bg='white')
        left_frame.pack(side='left', fill='both', expand=True, padx=10, pady=10)
        
        teacher_listbox = tk.Listbox(left_frame, font=('Arial', 11), height=15)
        teacher_listbox.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Right side - Subjects
        right_frame = tk.LabelFrame(main_frame, text="📚 Subjects", font=('Arial', 12, 'bold'), bg='white')
        right_frame.pack(side='right', fill='both', expand=True, padx=10, pady=10)
        
        # Search for subjects
        search_frame = tk.Frame(right_frame, bg='white')
        search_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(search_frame, text="🔍 Search:", font=('Arial', 10), bg='white').pack(side='left', padx=5)
        search_entry = tk.Entry(search_frame, font=('Arial', 10), width=20)
        search_entry.pack(side='left', padx=5)
        
        # Subject listbox with scrollbar
        subject_frame = tk.Frame(right_frame, bg='white')
        subject_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        subject_scroll = tk.Scrollbar(subject_frame)
        subject_scroll.pack(side='right', fill='y')
        
        subject_listbox = tk.Listbox(subject_frame, font=('Arial', 11), 
                                      yscrollcommand=subject_scroll.set, selectmode='multiple')
        subject_listbox.pack(fill='both', expand=True)
        subject_scroll.config(command=subject_listbox.yview)
        
        # Current assignments display
        bottom_frame = tk.LabelFrame(self.content, text="📋 Current Assignments", 
                                      font=('Arial', 12, 'bold'), bg='white')
        bottom_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        assignments_tree = ttk.Treeview(bottom_frame, columns=('Teacher', 'Subject'), show='headings', height=6)
        assignments_tree.heading('Teacher', text='Teacher')
        assignments_tree.heading('Subject', text='Subject')
        assignments_tree.column('Teacher', width=200)
        assignments_tree.column('Subject', width=300)
        assignments_tree.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Load data
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Load teachers
        cursor.execute("SELECT user_id, name FROM users WHERE role = 'teacher' AND status = 'active' ORDER BY name")
        teachers = cursor.fetchall()
        
        teacher_dict = {}
        for teacher in teachers:
            teacher_listbox.insert(tk.END, teacher[1])
            teacher_dict[teacher[1]] = teacher[0]
        
        # Load subjects
        cursor.execute("SELECT subject_id, subject_name, subject_code FROM subjects WHERE status = 'active' ORDER BY subject_name")
        subjects = cursor.fetchall()
        
        subject_dict = {}
        for subject in subjects:
            subject_listbox.insert(tk.END, f"{subject[1]} ({subject[2]})")
            subject_dict[f"{subject[1]} ({subject[2]})"] = subject[0]
        
        conn.close()
        
        # Search function
        def search_subjects():
            search_term = search_entry.get().lower()
            subject_listbox.delete(0, tk.END)
            
            for subject in subjects:
                if search_term in subject[1].lower() or search_term in subject[2].lower():
                    subject_listbox.insert(tk.END, f"{subject[1]} ({subject[2]})")
        
        search_entry.bind('<KeyRelease>', lambda e: search_subjects())
        
        # Load current assignments when teacher is selected
        def on_teacher_select(event):
            selection = teacher_listbox.curselection()
            if not selection:
                return
            
            teacher_name = teacher_listbox.get(selection[0])
            teacher_id = teacher_dict[teacher_name]
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT s.subject_name, s.subject_code
                FROM teacher_subjects ts
                JOIN subjects s ON ts.subject_id = s.subject_id
                WHERE ts.teacher_id = ?
                ORDER BY s.subject_name
            ''', (teacher_id,))
            
            assignments = cursor.fetchall()
            conn.close()
            
            # Clear treeview
            for item in assignments_tree.get_children():
                assignments_tree.delete(item)
            
            # Insert assignments
            for assignment in assignments:
                assignments_tree.insert('', 'end', values=(teacher_name, f"{assignment[0]} ({assignment[1]})"))
        
        teacher_listbox.bind('<<ListboxSelect>>', on_teacher_select)
        
        # Buttons for assignment
        button_frame = tk.Frame(self.content, bg='#f0f2f5')
        button_frame.pack(pady=20)
        
        def assign_subjects():
            selection = teacher_listbox.curselection()
            if not selection:
                messagebox.showerror("Error", "Please select a teacher first!")
                return
            
            subject_indices = subject_listbox.curselection()
            if not subject_indices:
                messagebox.showerror("Error", "Please select subjects to assign!")
                return
            
            teacher_name = teacher_listbox.get(selection[0])
            teacher_id = teacher_dict[teacher_name]
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            assigned = 0
            already_assigned = []
            
            for idx in subject_indices:
                subject_display = subject_listbox.get(idx)
                subject_id = subject_dict[subject_display]
                
                # Check if already assigned
                cursor.execute('''
                    SELECT id FROM teacher_subjects 
                    WHERE teacher_id = ? AND subject_id = ?
                ''', (teacher_id, subject_id))
                
                if cursor.fetchone():
                    already_assigned.append(subject_display)
                else:
                    cursor.execute('''
                        INSERT INTO teacher_subjects (teacher_id, subject_id)
                        VALUES (?, ?)
                    ''', (teacher_id, subject_id))
                    assigned += 1
            
            conn.commit()
            conn.close()
            
            if assigned > 0:
                messagebox.showinfo("Success", f"Assigned {assigned} subject(s) to {teacher_name}")
                on_teacher_select(None)  # Refresh assignments
            
            if already_assigned:
                messagebox.showwarning("Already Assigned", 
                                      f"These subjects were already assigned:\n{', '.join(already_assigned)}")
        
        def remove_subjects():
            selection = teacher_listbox.curselection()
            if not selection:
                messagebox.showerror("Error", "Please select a teacher first!")
                return
            
            selected_items = assignments_tree.selection()
            if not selected_items:
                messagebox.showerror("Error", "Please select assignments to remove!")
                return
            
            teacher_name = teacher_listbox.get(selection[0])
            teacher_id = teacher_dict[teacher_name]
            
            if not messagebox.askyesno("Confirm", f"Remove selected subjects from {teacher_name}?"):
                return
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            removed = 0
            for item in selected_items:
                values = assignments_tree.item(item)['values']
                subject_name = values[1].split(' (')[0]
                
                cursor.execute('''
                    DELETE FROM teacher_subjects 
                    WHERE teacher_id = ? AND subject_id IN (
                        SELECT subject_id FROM subjects WHERE subject_name = ?
                    )
                ''', (teacher_id, subject_name))
                removed += cursor.rowcount
            
            conn.commit()
            conn.close()
            
            if removed > 0:
                messagebox.showinfo("Success", f"Removed {removed} subject(s) from {teacher_name}")
                on_teacher_select(None)
        
        tk.Button(button_frame, text="📌 Assign Selected Subjects", font=('Arial', 11, 'bold'),
                 bg='#2ecc71', fg='white', relief='flat', cursor='hand2',
                 command=assign_subjects).pack(side='left', padx=10)
        
        tk.Button(button_frame, text="❌ Remove Selected", font=('Arial', 11, 'bold'),
                 bg='#e74c3c', fg='white', relief='flat', cursor='hand2',
                 command=remove_subjects).pack(side='left', padx=10)
        
        back_btn = tk.Button(self.content, text="← Back to Dashboard", font=('Arial', 12, 'bold'),
                            bg='#7f8c8d', fg='white', relief='flat', cursor='hand2',
                            command=self.load_dashboard)
        back_btn.pack(pady=20)
    
    def assign_subjects_to_teacher(self, teacher_id, teacher_name):
        """Quick assign subjects to a specific teacher"""
        dialog = tk.Toplevel(self.parent)
        dialog.title(f"Assign Subjects to {teacher_name}")
        dialog.geometry="width=500,height=500"
        dialog.configure(bg='white')
        dialog.transient(self.parent)
        dialog.grab_set()
        
        tk.Label(dialog, text=f"Assign Subjects to {teacher_name}", font=('Arial', 16, 'bold'),
                bg='white', fg='#2c3e50').pack(pady=20)
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Get all subjects
        cursor.execute("SELECT subject_id, subject_name, subject_code FROM subjects WHERE status = 'active' ORDER BY subject_name")
        all_subjects = cursor.fetchall()
        
        # Get currently assigned subjects
        cursor.execute('''
            SELECT subject_id FROM teacher_subjects WHERE teacher_id = ?
        ''', (teacher_id,))
        assigned_ids = [row[0] for row in cursor.fetchall()]
        
        conn.close()
        
        # Create checkboxes for each subject
        frame = tk.Frame(dialog, bg='white')
        frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        canvas = tk.Canvas(frame, bg='white')
        scrollbar = tk.Scrollbar(frame, orient='vertical', command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        subject_vars = {}
        for subject in all_subjects:
            var = tk.BooleanVar(value=subject[0] in assigned_ids)
            cb = tk.Checkbutton(scrollable_frame, text=f"{subject[1]} ({subject[2]})", 
                               variable=var, bg='white', anchor='w', font=('Arial', 11))
            cb.pack(fill='x', padx=10, pady=5)
            subject_vars[subject[0]] = (var, subject[1])
        
        def save_assignments():
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Remove all current assignments
            cursor.execute("DELETE FROM teacher_subjects WHERE teacher_id = ?", (teacher_id,))
            
            # Add selected assignments
            added = 0
            for subject_id, (var, subject_name) in subject_vars.items():
                if var.get():
                    cursor.execute('''
                        INSERT INTO teacher_subjects (teacher_id, subject_id)
                        VALUES (?, ?)
                    ''', (teacher_id, subject_id))
                    added += 1
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Success", f"Assigned {added} subject(s) to {teacher_name}")
            dialog.destroy()
            self.manage_teachers()
        
        btn_frame = tk.Frame(dialog, bg='white')
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="Save Assignments", font=('Arial', 12, 'bold'),
                 bg='#2ecc71', fg='white', relief='flat', cursor='hand2',
                 command=save_assignments).pack(side='left', padx=10)
        
        tk.Button(btn_frame, text="Cancel", font=('Arial', 12, 'bold'),
                 bg='#95a5a6', fg='white', relief='flat', cursor='hand2',
                 command=dialog.destroy).pack(side='left', padx=10)
    
    def manage_subjects(self):
        self.clear_content()
        
        tk.Label(self.content, text="📚 Manage Subjects", font=('Arial', 24, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=10)
        
        add_frame = tk.Frame(self.content, bg='#f0f2f5')
        add_frame.pack(fill='x', pady=10)
        
        tk.Button(add_frame, text="+ Add New Subject", font=('Arial', 12, 'bold'),
                 bg='#2ecc71', fg='white', relief='flat', cursor='hand2',
                 command=self.add_subject).pack(side='right', padx=20)
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT subject_id, subject_name, subject_code, description, credit_hours, status FROM subjects")
        subjects = cursor.fetchall()
        conn.close()
        
        if subjects:
            tree_frame = tk.Frame(self.content, bg='white')
            tree_frame.pack(fill='both', expand=True, pady=10)
            
            columns = ('ID', 'Subject Name', 'Code', 'Description', 'Credit Hours', 'Status')
            tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
            
            for col in columns:
                tree.heading(col, text=col)
                if col == 'Description':
                    tree.column(col, width=300)
                elif col == 'Subject Name':
                    tree.column(col, width=150)
                else:
                    tree.column(col, width=100)
            
            for subject in subjects:
                status_text = "🟢 Active" if subject[5] == 'active' else "🔴 Inactive"
                desc = (subject[3][:60] + '...') if len(subject[3] or '') > 60 else (subject[3] or '-')
                tree.insert('', 'end', values=(subject[0], subject[1], subject[2], desc, subject[4], status_text))
            
            # Scrollbars
            vsb = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
            hsb = ttk.Scrollbar(tree_frame, orient='horizontal', command=tree.xview)
            tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
            
            tree.grid(row=0, column=0, sticky='nsew')
            vsb.grid(row=0, column=1, sticky='ns')
            hsb.grid(row=1, column=0, sticky='ew')
            
            tree_frame.grid_rowconfigure(0, weight=1)
            tree_frame.grid_columnconfigure(0, weight=1)
            
            def on_double_click(event):
                selection = tree.selection()
                if selection:
                    item = tree.item(selection[0])
                    values = item['values']
                    self.edit_subject(values[0], values[1], values[2], values[3], values[4])
            
            tree.bind('<Double-Button-1>', on_double_click)
            
            tk.Label(self.content, text="💡 Double-click on a subject to edit", 
                    font=('Arial', 10, 'italic'), bg='#f0f2f5', fg='#7f8c8d').pack(pady=5)
        
        back_btn = tk.Button(self.content, text="← Back to Dashboard", font=('Arial', 12, 'bold'),
                            bg='#7f8c8d', fg='white', relief='flat', cursor='hand2',
                            command=self.load_dashboard)
        back_btn.pack(pady=20)
    
    def add_subject(self):
        dialog = tk.Toplevel(self.parent)
        dialog.title("Add Subject")
        dialog.geometry="width=600,height=500"
        dialog.configure(bg='white')
        dialog.transient(self.parent)
        dialog.grab_set()
        
        tk.Label(dialog, text="Add New Subject", font=('Arial', 20, 'bold'),
                bg='white', fg='#2c3e50').pack(pady=20)
        
        tk.Label(dialog, text="Subject Name:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(10,5))
        name_entry = tk.Entry(dialog, font=('Arial', 11), width=50)
        name_entry.pack(padx=30, pady=(0,10))
        
        tk.Label(dialog, text="Subject Code:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(5,5))
        code_entry = tk.Entry(dialog, font=('Arial', 11), width=50)
        code_entry.pack(padx=30, pady=(0,10))
        
        tk.Label(dialog, text="Description:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(5,5))
        desc_text = tk.Text(dialog, height=5, width=50, font=('Arial', 11))
        desc_text.pack(padx=30, pady=(0,10))
        
        tk.Label(dialog, text="Credit Hours:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(5,5))
        hours_spin = tk.Spinbox(dialog, from_=1, to=6, width=10, font=('Arial', 11))
        hours_spin.pack(anchor='w', padx=30, pady=(0,10))
        hours_spin.delete(0, tk.END)
        hours_spin.insert(0, "3")
        
        def save():
            name = name_entry.get().strip()
            code = code_entry.get().strip().upper()
            desc = desc_text.get("1.0", tk.END).strip()
            hours = int(hours_spin.get())
            
            if not all([name, code]):
                messagebox.showerror("Error", "Subject Name and Code are required")
                return
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute('''
                    INSERT INTO subjects (subject_name, subject_code, description, credit_hours, status)
                    VALUES (?, ?, ?, ?, 'active')
                ''', (name, code, desc, hours))
                conn.commit()
                messagebox.showinfo("Success", f"Subject {name} added successfully!")
                dialog.destroy()
                self.manage_subjects()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Subject code already exists!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add subject: {e}")
            finally:
                conn.close()
        
        btn_frame = tk.Frame(dialog, bg='white')
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="Save Subject", font=('Arial', 12, 'bold'),
                 bg='#2ecc71', fg='white', relief='flat', cursor='hand2',
                 command=save).pack(side='left', padx=10)
        
        tk.Button(btn_frame, text="Cancel", font=('Arial', 12, 'bold'),
                 bg='#95a5a6', fg='white', relief='flat', cursor='hand2',
                 command=dialog.destroy).pack(side='left', padx=10)
    
    def edit_subject(self, subject_id, name, code, desc, hours):
        dialog = tk.Toplevel(self.parent)
        dialog.title("Edit Subject")
        dialog.geometry="width=600,height=500"
        dialog.configure(bg='white')
        dialog.transient(self.parent)
        dialog.grab_set()
        
        tk.Label(dialog, text="Edit Subject", font=('Arial', 20, 'bold'),
                bg='white', fg='#2c3e50').pack(pady=20)
        
        tk.Label(dialog, text="Subject Name:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(10,5))
        name_entry = tk.Entry(dialog, font=('Arial', 11), width=50)
        name_entry.insert(0, name)
        name_entry.pack(padx=30, pady=(0,10))
        
        tk.Label(dialog, text="Subject Code:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(5,5))
        code_entry = tk.Entry(dialog, font=('Arial', 11), width=50)
        code_entry.insert(0, code)
        code_entry.pack(padx=30, pady=(0,10))
        
        tk.Label(dialog, text="Description:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(5,5))
        desc_text = tk.Text(dialog, height=5, width=50, font=('Arial', 11))
        desc_text.insert('1.0', desc if desc != '-' else '')
        desc_text.pack(padx=30, pady=(0,10))
        
        tk.Label(dialog, text="Credit Hours:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(5,5))
        hours_spin = tk.Spinbox(dialog, from_=1, to=6, width=10, font=('Arial', 11))
        hours_spin.pack(anchor='w', padx=30, pady=(0,10))
        hours_spin.delete(0, tk.END)
        hours_spin.insert(0, str(hours))
        
        def save():
            new_name = name_entry.get().strip()
            new_code = code_entry.get().strip().upper()
            new_desc = desc_text.get("1.0", tk.END).strip()
            new_hours = int(hours_spin.get())
            
            if not all([new_name, new_code]):
                messagebox.showerror("Error", "Subject Name and Code are required")
                return
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute('''
                    UPDATE subjects 
                    SET subject_name = ?, subject_code = ?, description = ?, credit_hours = ?
                    WHERE subject_id = ?
                ''', (new_name, new_code, new_desc, new_hours, subject_id))
                conn.commit()
                messagebox.showinfo("Success", "Subject updated successfully!")
                dialog.destroy()
                self.manage_subjects()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Subject code already exists!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update: {e}")
            finally:
                conn.close()
        
        btn_frame = tk.Frame(dialog, bg='white')
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="Save Changes", font=('Arial', 12, 'bold'),
                 bg='#2ecc71', fg='white', relief='flat', cursor='hand2',
                 command=save).pack(side='left', padx=10)
        
        tk.Button(btn_frame, text="Cancel", font=('Arial', 12, 'bold'),
                 bg='#95a5a6', fg='white', relief='flat', cursor='hand2',
                 command=dialog.destroy).pack(side='left', padx=10)
    
    def manage_questions(self):
        self.clear_content()
        
        tk.Label(self.content, text="❓ Manage Questions", font=('Arial', 24, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=10)
        
        add_frame = tk.Frame(self.content, bg='#f0f2f5')
        add_frame.pack(fill='x', pady=10)
        
        tk.Button(add_frame, text="+ Add New Question", font=('Arial', 12, 'bold'),
                 bg='#2ecc71', fg='white', relief='flat', cursor='hand2',
                 command=self.add_question).pack(side='right', padx=20)
        
        # Filter frame
        filter_frame = tk.Frame(self.content, bg='#f0f2f5')
        filter_frame.pack(fill='x', pady=10)
        
        tk.Label(filter_frame, text="Filter by Subject:", font=('Arial', 11),
                bg='#f0f2f5').pack(side='left', padx=10)
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT subject_id, subject_name FROM subjects ORDER BY subject_name")
        subjects = cursor.fetchall()
        conn.close()
        
        subject_filter = ttk.Combobox(filter_frame, values=[s[1] for s in subjects], width=20)
        subject_filter.pack(side='left', padx=10)
        subject_filter.set("All Subjects")
        
        tree_frame = tk.Frame(self.content, bg='white')
        tree_frame.pack(fill='both', expand=True, pady=10)
        
        columns = ('ID', 'Subject', 'Question', 'Difficulty', 'Marks')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            if col == 'Question':
                tree.column(col, width=450)
            elif col == 'Subject':
                tree.column(col, width=120)
            else:
                tree.column(col, width=80)
        
        def load_questions():
            for item in tree.get_children():
                tree.delete(item)
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            if subject_filter.get() != "All Subjects":
                cursor.execute('''
                    SELECT q.question_id, s.subject_name, q.question_text, q.difficulty, q.marks
                    FROM questions q
                    JOIN subjects s ON q.subject_id = s.subject_id
                    WHERE s.subject_name = ?
                    ORDER BY s.subject_name
                ''', (subject_filter.get(),))
            else:
                cursor.execute('''
                    SELECT q.question_id, s.subject_name, q.question_text, q.difficulty, q.marks
                    FROM questions q
                    JOIN subjects s ON q.subject_id = s.subject_id
                    ORDER BY s.subject_name
                ''')
            
            questions = cursor.fetchall()
            conn.close()
            
            for q in questions:
                text = (q[2][:70] + '...') if len(q[2]) > 70 else q[2]
                tree.insert('', 'end', values=(q[0], q[1], text, q[3], q[4]))
        
        subject_filter.bind('<<ComboboxSelected>>', lambda e: load_questions())
        load_questions()
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient='horizontal', command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Delete button
        def delete_question():
            selection = tree.selection()
            if not selection:
                messagebox.showerror("Error", "Please select a question to delete")
                return
            
            item = tree.item(selection[0])
            question_id = item['values'][0]
            question_text = item['values'][2]
            
            if messagebox.askyesno("Confirm", f"Delete question:\n\n{question_text}?"):
                conn = self.db.get_connection()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM questions WHERE question_id = ?", (question_id,))
                conn.commit()
                conn.close()
                load_questions()
                messagebox.showinfo("Success", "Question deleted successfully!")
        
        delete_btn = tk.Button(self.content, text="🗑️ Delete Selected Question", font=('Arial', 11, 'bold'),
                              bg='#e74c3c', fg='white', relief='flat', cursor='hand2',
                              command=delete_question)
        delete_btn.pack(pady=10)
        
        back_btn = tk.Button(self.content, text="← Back to Dashboard", font=('Arial', 12, 'bold'),
                            bg='#7f8c8d', fg='white', relief='flat', cursor='hand2',
                            command=self.load_dashboard)
        back_btn.pack(pady=20)
    
    def add_question(self):
        dialog = tk.Toplevel(self.parent)
        dialog.title("Add Question")
        dialog.geometry="width=800,height=700"
        dialog.configure(bg='white')
        dialog.transient(self.parent)
        dialog.grab_set()
        
        tk.Label(dialog, text="Add New Question", font=('Arial', 20, 'bold'),
                bg='white', fg='#2c3e50').pack(pady=20)
        
        # Subject selection
        tk.Label(dialog, text="Subject:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(10,5))
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT subject_id, subject_name FROM subjects ORDER BY subject_name")
        subjects = cursor.fetchall()
        conn.close()
        
        subject_var = tk.StringVar()
        subject_combo = ttk.Combobox(dialog, textvariable=subject_var, width=50, font=('Arial', 11))
        subject_combo['values'] = [s[1] for s in subjects]
        subject_combo.pack(padx=30, pady=(0,10))
        
        # Question
        tk.Label(dialog, text="Question:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(5,5))
        question_text = tk.Text(dialog, height=4, width=70, font=('Arial', 11))
        question_text.pack(padx=30, pady=(0,10))
        
        # Options frame
        options_frame = tk.LabelFrame(dialog, text="Options", font=('Arial', 12, 'bold'), bg='white')
        options_frame.pack(fill='x', padx=30, pady=10)
        
        options = {}
        for opt in ['A', 'B', 'C', 'D']:
            frame = tk.Frame(options_frame, bg='white')
            frame.pack(fill='x', padx=20, pady=8)
            tk.Label(frame, text=f"Option {opt}:", font=('Arial', 11, 'bold'), 
                    bg='white', width=10, anchor='w').pack(side='left')
            options[opt] = tk.Entry(frame, font=('Arial', 11), width=55)
            options[opt].pack(side='left', padx=(5,0))
        
        # Correct answer
        tk.Label(dialog, text="Correct Option:", font=('Arial', 11), bg='white').pack(anchor='w', padx=30, pady=(10,5))
        correct_var = tk.StringVar()
        correct_frame = tk.Frame(dialog, bg='white')
        correct_frame.pack(anchor='w', padx=30, pady=(0,10))
        
        for opt in ['A', 'B', 'C', 'D']:
            tk.Radiobutton(correct_frame, text=opt, variable=correct_var, value=opt, 
                          bg='white', font=('Arial', 11)).pack(side='left', padx=15)
        
        # Marks and Difficulty
        meta_frame = tk.Frame(dialog, bg='white')
        meta_frame.pack(fill='x', padx=30, pady=10)
        
        tk.Label(meta_frame, text="Marks:", font=('Arial', 11), bg='white').pack(side='left', padx=(0,10))
        marks_spin = tk.Spinbox(meta_frame, from_=1, to=5, width=5, font=('Arial', 11))
        marks_spin.pack(side='left', padx=(0,20))
        marks_spin.delete(0, tk.END)
        marks_spin.insert(0, "1")
        
        tk.Label(meta_frame, text="Difficulty:", font=('Arial', 11), bg='white').pack(side='left', padx=(0,10))
        difficulty_var = tk.StringVar(value="medium")
        difficulty_combo = ttk.Combobox(meta_frame, textvariable=difficulty_var, width=10)
        difficulty_combo['values'] = ['easy', 'medium', 'hard']
        difficulty_combo.pack(side='left')
        
        def save():
            subject_name = subject_var.get()
            if not subject_name:
                messagebox.showerror("Error", "Please select a subject")
                return
            
            # Get subject_id
            for s in subjects:
                if s[1] == subject_name:
                    subject_id = s[0]
                    break
            
            question = question_text.get("1.0", tk.END).strip()
            if not question:
                messagebox.showerror("Error", "Question is required")
                return
            
            opt_values = {opt: options[opt].get().strip() for opt in options}
            for opt, value in opt_values.items():
                if not value:
                    messagebox.showerror("Error", f"Option {opt} is required")
                    return
            
            correct = correct_var.get()
            if not correct:
                messagebox.showerror("Error", "Please select the correct option")
                return
            
            marks = int(marks_spin.get())
            difficulty = difficulty_var.get()
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute('''
                    INSERT INTO questions (subject_id, question_text, option_a, option_b, option_c, option_d, 
                                           correct_option, marks, difficulty)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (subject_id, question, opt_values['A'], opt_values['B'], opt_values['C'], opt_values['D'], 
                      correct, marks, difficulty))
                conn.commit()
                messagebox.showinfo("Success", "Question added successfully!")
                dialog.destroy()
                self.manage_questions()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add question: {e}")
            finally:
                conn.close()
        
        btn_frame = tk.Frame(dialog, bg='white')
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="Save Question", font=('Arial', 12, 'bold'),
                 bg='#2ecc71', fg='white', relief='flat', cursor='hand2',
                 command=save).pack(side='left', padx=10)
        
        tk.Button(btn_frame, text="Cancel", font=('Arial', 12, 'bold'),
                 bg='#95a5a6', fg='white', relief='flat', cursor='hand2',
                 command=dialog.destroy).pack(side='left', padx=10)
    
    def view_reports(self):
        self.clear_content()
        
        # Create notebook for tabs
        notebook = ttk.Notebook(self.content)
        notebook.pack(fill='both', expand=True, pady=10)
        
        # Tab 1: Subject Performance
        subject_frame = tk.Frame(notebook, bg='#f0f2f5')
        notebook.add(subject_frame, text="📊 Subject Performance")
        
        # Tab 2: Student Performance
        student_frame = tk.Frame(notebook, bg='#f0f2f5')
        notebook.add(student_frame, text="👥 Student Performance")
        
        # Tab 3: Teacher Performance
        teacher_frame = tk.Frame(notebook, bg='#f0f2f5')
        notebook.add(teacher_frame, text="👨‍🏫 Teacher Performance")
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # ============================================
        # TAB 1: Subject Performance
        # ============================================
        tk.Label(subject_frame, text="Subject Performance Report", font=('Arial', 20, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=15)
        
        cursor.execute('''
            SELECT s.subject_name, 
                   COUNT(DISTINCT qa.attempt_id) as total_attempts,
                   COUNT(DISTINCT r.student_id) as total_students,
                   AVG(r.percentage) as avg_score,
                   SUM(CASE WHEN r.percentage >= 60 THEN 1 ELSE 0 END) as passes,
                   SUM(CASE WHEN r.percentage < 60 THEN 1 ELSE 0 END) as fails,
                   MAX(r.percentage) as best_score,
                   MIN(r.percentage) as worst_score
            FROM subjects s
            LEFT JOIN quiz_attempts qa ON s.subject_id = qa.subject_id AND qa.status = 'completed'
            LEFT JOIN results r ON qa.attempt_id = r.attempt_id
            GROUP BY s.subject_id
            ORDER BY avg_score DESC
        ''')
        
        subject_stats = cursor.fetchall()
        
        if subject_stats:
            tree_frame = tk.Frame(subject_frame, bg='white')
            tree_frame.pack(fill='both', expand=True, padx=20, pady=10)
            
            columns = ('Subject', 'Attempts', 'Students', 'Avg Score', 'Passed', 'Failed', 'Best', 'Worst')
            tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=12)
            
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=100)
            tree.column('Subject', width=150)
            
            for stat in subject_stats:
                avg = f"{stat[3]:.1f}%" if stat[3] else "N/A"
                best = f"{stat[6]:.1f}%" if stat[6] else "N/A"
                worst = f"{stat[7]:.1f}%" if stat[7] else "N/A"
                
                item_id = tree.insert('', 'end', values=(
                    stat[0], stat[1] or 0, stat[2] or 0, avg, stat[4] or 0, stat[5] or 0, best, worst
                ))
                
                if stat[3] and stat[3] >= 60:
                    tree.tag_configure('good', background='#d5f5e3')
                    tree.item(item_id, tags=('good',))
                elif stat[3] and stat[3] >= 40:
                    tree.tag_configure('average', background='#fdebd0')
                    tree.item(item_id, tags=('average',))
                elif stat[3]:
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
        
        # ============================================
        # TAB 2: Student Performance
        # ============================================
        tk.Label(student_frame, text="Top Performing Students", font=('Arial', 18, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=15)
        
        cursor.execute('''
            SELECT u.name, u.email, 
                   COUNT(r.result_id) as quizzes,
                   AVG(r.percentage) as avg_score,
                   SUM(CASE WHEN r.status = 'pass' THEN 1 ELSE 0 END) as passed,
                   SUM(CASE WHEN r.status = 'fail' THEN 1 ELSE 0 END) as failed
            FROM users u
            JOIN results r ON u.user_id = r.student_id
            WHERE u.role = 'student'
            GROUP BY u.user_id
            ORDER BY avg_score DESC
            LIMIT 10
        ''')
        
        top_students = cursor.fetchall()
        
        if top_students:
            tree_frame2 = tk.Frame(student_frame, bg='white')
            tree_frame2.pack(fill='both', expand=True, padx=20, pady=10)
            
            columns = ('Student', 'Email', 'Quizzes', 'Avg Score', 'Passed', 'Failed')
            tree2 = ttk.Treeview(tree_frame2, columns=columns, show='headings', height=8)
            
            for col in columns:
                tree2.heading(col, text=col)
                tree2.column(col, width=120)
            tree2.column('Student', width=150)
            tree2.column('Email', width=180)
            
            for student in top_students:
                avg = f"{student[3]:.1f}%" if student[3] else "N/A"
                tree2.insert('', 'end', values=(student[0], student[1], student[2] or 0, avg, student[4] or 0, student[5] or 0))
            
            tree2.pack(fill='both', expand=True)
            
            vsb2 = ttk.Scrollbar(tree_frame2, orient='vertical', command=tree2.yview)
            vsb2.pack(side='right', fill='y')
            tree2.configure(yscrollcommand=vsb2.set)
        
        # ============================================
        # TAB 3: Teacher Performance
        # ============================================
        tk.Label(teacher_frame, text="Teacher Performance Report", font=('Arial', 18, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=15)
        
        cursor.execute('''
            SELECT u.name, u.email,
                   COUNT(DISTINCT ts.subject_id) as subjects,
                   COUNT(DISTINCT r.student_id) as students,
                   COUNT(DISTINCT r.result_id) as quizzes_taken,
                   AVG(r.percentage) as avg_student_score
            FROM users u
            LEFT JOIN teacher_subjects ts ON u.user_id = ts.teacher_id
            LEFT JOIN results r ON ts.subject_id = r.subject_id
            WHERE u.role = 'teacher'
            GROUP BY u.user_id
            ORDER BY avg_student_score DESC
        ''')
        
        teacher_stats = cursor.fetchall()
        conn.close()
        
        if teacher_stats:
            tree_frame3 = tk.Frame(teacher_frame, bg='white')
            tree_frame3.pack(fill='both', expand=True, padx=20, pady=10)
            
            columns = ('Teacher', 'Email', 'Subjects', 'Students', 'Quizzes', 'Avg Student Score')
            tree3 = ttk.Treeview(tree_frame3, columns=columns, show='headings', height=10)
            
            for col in columns:
                tree3.heading(col, text=col)
                if col == 'Teacher':
                    tree3.column(col, width=150)
                elif col == 'Email':
                    tree3.column(col, width=180)
                else:
                    tree3.column(col, width=100)
            
            for teacher in teacher_stats:
                avg = f"{teacher[5]:.1f}%" if teacher[5] else "N/A"
                tree3.insert('', 'end', values=(
                    teacher[0], teacher[1], teacher[2] or 0, teacher[3] or 0, teacher[4] or 0, avg
                ))
            
            tree3.pack(fill='both', expand=True)
            
            vsb3 = ttk.Scrollbar(tree_frame3, orient='vertical', command=tree3.yview)
            vsb3.pack(side='right', fill='y')
            tree3.configure(yscrollcommand=vsb3.set)
        
        # Export button
        def export_report():
            from datetime import datetime
            filename = f"system_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            try:
                with open(filename, 'w') as f:
                    f.write("="*70 + "\n")
                    f.write(f"EDUSUPPORT - SYSTEM REPORT\n")
                    f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write("="*70 + "\n\n")
                    
                    f.write("SUBJECT PERFORMANCE\n")
                    f.write("-"*50 + "\n")
                    for stat in subject_stats:
                        f.write(f"{stat[0]}: Avg {stat[3]:.1f}% (Passed: {stat[4] or 0}, Failed: {stat[5] or 0})\n" if stat[3] else f"{stat[0]}: No data\n")
                    
                    f.write("\nTOP STUDENTS\n")
                    f.write("-"*50 + "\n")
                    for student in top_students:
                        f.write(f"{student[0]}: {student[3]:.1f}% avg over {student[2]} quizzes\n" if student[3] else f"{student[0]}: No data\n")
                    
                    f.write("\n" + "="*70 + "\n")
                    f.write("END OF REPORT\n")
                    f.write("="*70 + "\n")
                
                messagebox.showinfo("Export Successful", f"Report exported to:\n{filename}")
            except Exception as e:
                messagebox.showerror("Export Failed", f"Error: {str(e)}")
        
        export_btn = tk.Button(self.content, text="📎 Export Full Report", font=('Arial', 12, 'bold'),
                              bg='#3498db', fg='white', relief='flat', cursor='hand2',
                              command=export_report)
        export_btn.pack(pady=10)
        
        back_btn = tk.Button(self.content, text="← Back to Dashboard", font=('Arial', 12, 'bold'),
                            bg='#7f8c8d', fg='white', relief='flat', cursor='hand2',
                            command=self.load_dashboard)
        back_btn.pack(pady=10)
    
    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.logout_callback()