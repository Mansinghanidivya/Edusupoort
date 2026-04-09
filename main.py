import tkinter as tk
from tkinter import ttk, messagebox
from database import Database
from auth import LoginWindow, RegisterWindow

class EduSupportApp:
    def __init__(self):
        self.db = Database()
        self.root = tk.Tk()
        self.root.title("EduSupport - Academic Support System")
        self.root.geometry("900x600")
        self.root.configure(bg='#f0f2f5')
        
        # Center the window on screen
        self.center_window()
        
        self.current_user = None
        self.show_login()
    
    def center_window(self):
        """Center the window on the screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def show_login(self):
        self.clear_window()
        LoginWindow(self.root, self.db, self.login_success)
    
    def show_register(self):
        self.clear_window()
        RegisterWindow(self.root, self.db, self.show_login)
    
    def login_success(self, user):
        self.current_user = user
        self.show_dashboard()
    
    def show_dashboard(self):
        self.clear_window()
        
        if self.current_user['role'] == 'admin':
            from admin_dashboard import AdminDashboard
            AdminDashboard(self.root, self.db, self.current_user, self.logout)
        elif self.current_user['role'] == 'teacher':
            from teacher_dashboard import TeacherDashboard
            TeacherDashboard(self.root, self.db, self.current_user, self.logout)
        else:
            from student_dashboard import StudentDashboard
            StudentDashboard(self.root, self.db, self.current_user, self.logout)
    
    def logout(self):
        self.current_user = None
        self.show_login()
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = EduSupportApp()
    app.run()