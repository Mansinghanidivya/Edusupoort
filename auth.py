import tkinter as tk
from tkinter import ttk, messagebox
import re
import sqlite3
from database import Database

class LoginWindow:
    def __init__(self, parent, db, callback):
        self.parent = parent
        self.db = db
        self.callback = callback
        
        # Main frame
        self.frame = tk.Frame(parent, bg='#f0f2f5')
        self.frame.pack(expand=True, fill='both')
        
        # Login Card
        card = tk.Frame(self.frame, bg='white', relief='raised', bd=2)
        card.place(relx=0.5, rely=0.5, anchor='center', width=400, height=450)
        
        # Title
        title = tk.Label(card, text="EduSupport Login", font=('Arial', 24, 'bold'), 
                         bg='white', fg='#667eea')
        title.pack(pady=30)
        
        # Email
        tk.Label(card, text="Email", font=('Arial', 12), bg='white').pack(anchor='w', padx=40, pady=(10,5))
        self.email_entry = tk.Entry(card, font=('Arial', 12), relief='solid', bd=1)
        self.email_entry.pack(fill='x', padx=40, pady=(0,15))
        self.email_entry.insert(0, "student@college.edu")
        
        # Password
        tk.Label(card, text="Password", font=('Arial', 12), bg='white').pack(anchor='w', padx=40, pady=(5,5))
        self.password_entry = tk.Entry(card, font=('Arial', 12), relief='solid', bd=1, show='*')
        self.password_entry.pack(fill='x', padx=40, pady=(0,15))
        self.password_entry.insert(0, "student123")
        
        # Login Button
        login_btn = tk.Button(card, text="Login", font=('Arial', 14, 'bold'),
                             bg='#667eea', fg='white', activebackground='#764ba2',
                             relief='flat', cursor='hand2', command=self.login)
        login_btn.pack(fill='x', padx=40, pady=20)
        
        # Register Link
        register_btn = tk.Button(card, text="Don't have an account? Register", 
                                font=('Arial', 10), bg='white', fg='#667eea',
                                relief='flat', cursor='hand2', command=self.register)
        register_btn.pack(pady=10)
        
        # # Demo Credentials
        # demo_frame = tk.Frame(card, bg='#e8f0fe', relief='solid', bd=1)
        # demo_frame.pack(fill='x', padx=40, pady=20)
        
        # tk.Label(demo_frame, text="Demo Credentials:", font=('Arial', 10, 'bold'), 
        #         bg='#e8f0fe').pack(pady=5)
        # tk.Label(demo_frame, text="Admin: admin@edusupport.com / admin123", 
        #         font=('Arial', 9), bg='#e8f0fe').pack()
        # tk.Label(demo_frame, text="Teacher: teacher@college.edu / teacher123", 
        #         font=('Arial', 9), bg='#e8f0fe').pack()
        # tk.Label(demo_frame, text="Student: student@college.edu / student123", 
        #         font=('Arial', 9), bg='#e8f0fe').pack(pady=5)
    
    def login(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get()
        
        if not email or not password:
            messagebox.showerror("Error", "Please fill all fields")
            return
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        hashed = self.db.hash_password(password)
        cursor.execute("SELECT * FROM users WHERE email = ? AND password = ?", (email, hashed))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            user_dict = {
                'user_id': user[0],
                'name': user[1],
                'email': user[2],
                'role': user[4],
                'status': user[7]
            }
            self.callback(user_dict)
        else:
            messagebox.showerror("Error", "Invalid email or password")
    
    def register(self):
        self.frame.destroy()
        RegisterWindow(self.parent, self.db, self.callback)

class RegisterWindow:
    def __init__(self, parent, db, callback):
        self.parent = parent
        self.db = db
        self.callback = callback
        
        self.frame = tk.Frame(parent, bg='#f0f2f5')
        self.frame.pack(expand=True, fill='both')
        
        # Registration Card
        card = tk.Frame(self.frame, bg='white', relief='raised', bd=2)
        card.place(relx=0.5, rely=0.5, anchor='center', width=450, height=550)
        
        # Title
        tk.Label(card, text="Create Account", font=('Arial', 24, 'bold'), 
                bg='white', fg='#48bb78').pack(pady=20)
        
        # Name
        tk.Label(card, text="Full Name", font=('Arial', 11), bg='white').pack(anchor='w', padx=40, pady=(10,5))
        self.name_entry = tk.Entry(card, font=('Arial', 11), relief='solid', bd=1)
        self.name_entry.pack(fill='x', padx=40, pady=(0,10))
        
        # Email
        tk.Label(card, text="Email", font=('Arial', 11), bg='white').pack(anchor='w', padx=40, pady=(5,5))
        self.email_entry = tk.Entry(card, font=('Arial', 11), relief='solid', bd=1)
        self.email_entry.pack(fill='x', padx=40, pady=(0,10))
        
        # Password
        tk.Label(card, text="Password", font=('Arial', 11), bg='white').pack(anchor='w', padx=40, pady=(5,5))
        self.password_entry = tk.Entry(card, font=('Arial', 11), relief='solid', bd=1, show='*')
        self.password_entry.pack(fill='x', padx=40, pady=(0,10))
        
        # Confirm Password
        tk.Label(card, text="Confirm Password", font=('Arial', 11), bg='white').pack(anchor='w', padx=40, pady=(5,5))
        self.confirm_entry = tk.Entry(card, font=('Arial', 11), relief='solid', bd=1, show='*')
        self.confirm_entry.pack(fill='x', padx=40, pady=(0,10))
        
        # Role
        tk.Label(card, text="Register as", font=('Arial', 11), bg='white').pack(anchor='w', padx=40, pady=(5,5))
        self.role_var = tk.StringVar(value="student")
        role_frame = tk.Frame(card, bg='white')
        role_frame.pack(fill='x', padx=40, pady=(0,10))
        tk.Radiobutton(role_frame, text="Student", variable=self.role_var, value="student", 
                      bg='white').pack(side='left', padx=10)
        tk.Radiobutton(role_frame, text="Teacher", variable=self.role_var, value="teacher", 
                      bg='white').pack(side='left', padx=10)
        
        # Register Button
        register_btn = tk.Button(card, text="Register", font=('Arial', 14, 'bold'),
                                bg='#48bb78', fg='white', activebackground='#38a169',
                                relief='flat', cursor='hand2', command=self.register)
        register_btn.pack(fill='x', padx=40, pady=20)
        
        # Login Link
        login_btn = tk.Button(card, text="Already have an account? Login", 
                             font=('Arial', 10), bg='white', fg='#48bb78',
                             relief='flat', cursor='hand2', command=self.go_back)
        login_btn.pack(pady=10)
    
    def register(self):
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()
        role = self.role_var.get()
        
        # Validation
        if not all([name, email, password, confirm]):
            messagebox.showerror("Error", "Please fill all fields")
            return
        
        if len(password) < 6:
            messagebox.showerror("Error", "Password must be at least 6 characters")
            return
        
        if password != confirm:
            messagebox.showerror("Error", "Passwords do not match")
            return
        
        if not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$', email):
            messagebox.showerror("Error", "Invalid email format")
            return
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            hashed = self.db.hash_password(password)
            cursor.execute('''
                INSERT INTO users (name, email, password, role, status)
                VALUES (?, ?, ?, ?, 'active')
            ''', (name, email, hashed, role))
            conn.commit()
            messagebox.showinfo("Success", "Registration successful! Please login.")
            self.go_back()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Email already exists")
        finally:
            conn.close()
    
    def go_back(self):
        self.frame.destroy()
        LoginWindow(self.parent, self.db, self.callback)