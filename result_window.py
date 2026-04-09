import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class ResultWindow:
    def __init__(self, parent, db, user, refresh_callback):
        self.parent = parent
        self.db = db
        self.user = user
        self.refresh_callback = refresh_callback
        
        self.window = tk.Toplevel(parent)
        self.window.title(f"My Results - {user['name']}")
        self.window.geometry="width=1000,height=700"
        self.window.configure(bg='#f0f2f5')
        
        # Make window modal
        self.window.transient(parent)
        self.window.grab_set()
        
        self.load_results()
    
    def load_results(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT r.result_id, s.subject_name, r.percentage, r.obtained_marks, r.total_marks, 
                   r.status, r.grade, r.calculated_at
            FROM results r
            JOIN subjects s ON r.subject_id = s.subject_id
            WHERE r.student_id = ?
            ORDER BY r.calculated_at DESC
        ''', (self.user['user_id'],))
        
        results = cursor.fetchall()
        
        # Stats
        cursor.execute('''
            SELECT COUNT(*) as total, 
                   AVG(percentage) as avg,
                   SUM(CASE WHEN status = 'pass' THEN 1 ELSE 0 END) as passed,
                   MAX(percentage) as best,
                   MIN(percentage) as worst
            FROM results WHERE student_id = ?
        ''', (self.user['user_id'],))
        stats = cursor.fetchone()
        
        # Get subject-wise performance
        cursor.execute('''
            SELECT s.subject_name, 
                   AVG(r.percentage) as avg_score,
                   COUNT(r.result_id) as attempts,
                   MAX(r.percentage) as best_score
            FROM results r
            JOIN subjects s ON r.subject_id = s.subject_id
            WHERE r.student_id = ?
            GROUP BY r.subject_id
            ORDER BY avg_score DESC
        ''', (self.user['user_id'],))
        
        subject_performance = cursor.fetchall()
        
        conn.close()
        
        # Create notebook for tabs
        notebook = ttk.Notebook(self.window)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Tab 1: Summary & Stats
        summary_frame = tk.Frame(notebook, bg='#f0f2f5')
        notebook.add(summary_frame, text="📊 Summary")
        
        # Tab 2: Detailed Results
        details_frame = tk.Frame(notebook, bg='#f0f2f5')
        notebook.add(details_frame, text="📋 Detailed Results")
        
        # Tab 3: Subject-wise Analysis
        subject_frame = tk.Frame(notebook, bg='#f0f2f5')
        notebook.add(subject_frame, text="📚 Subject Analysis")
        
        # ============================================
        # TAB 1: SUMMARY & STATS
        # ============================================
        # Header
        tk.Label(summary_frame, text="📈 Performance Summary", font=('Arial', 24, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=15)
        
        tk.Label(summary_frame, text=f"Student: {self.user['name']} | Email: {self.user['email']}", 
                font=('Arial', 12), bg='#f0f2f5', fg='#7f8c8d').pack(pady=(0,20))
        
        # Stats Cards Frame
        stats_frame = tk.Frame(summary_frame, bg='#f0f2f5')
        stats_frame.pack(fill='x', padx=20, pady=10)
        
        stats_data = [
            ("📚 Total Quizzes", stats[0] or 0, "#3498db", "Total assessments completed"),
            ("📊 Average Score", f"{stats[1]:.1f}%" if stats[1] else "0%", "#2ecc71", "Overall average performance"),
            ("✅ Subjects Passed", f"{stats[2] or 0}/{stats[0] or 0}", "#e67e22", "Successfully passed subjects"),
            ("🏆 Best Score", f"{stats[3]:.1f}%" if stats[3] else "0%", "#f39c12", "Highest score achieved"),
            ("⚠️ Worst Score", f"{stats[4]:.1f}%" if stats[4] else "0%", "#e74c3c", "Lowest score recorded")
        ]
        
        for i, (label, value, color, tooltip) in enumerate(stats_data):
            card = tk.Frame(stats_frame, bg='white', relief='raised', bd=1)
            card.grid(row=i//3, column=i%3, padx=10, pady=10, sticky='nsew')
            stats_frame.grid_columnconfigure(i%3, weight=1)
            
            tk.Label(card, text=label, font=('Arial', 12, 'bold'), 
                    bg='white', fg='#7f8c8d').pack(pady=(15,5))
            tk.Label(card, text=str(value), font=('Arial', 28, 'bold'), 
                    bg='white', fg=color).pack(pady=(0,5))
            tk.Label(card, text=tooltip, font=('Arial', 8), 
                    bg='white', fg='#95a5a6').pack(pady=(0,15))
        
        # Performance Gauge (Circular progress indicator)
        if stats[1]:
            gauge_frame = tk.LabelFrame(summary_frame, text="Overall Performance", 
                                       font=('Arial', 14, 'bold'), bg='white')
            gauge_frame.pack(pady=20, padx=50, fill='x')
            
            avg_score = stats[1]
            gauge_canvas = tk.Canvas(gauge_frame, width=200, height=200, bg='white', highlightthickness=0)
            gauge_canvas.pack(pady=20)
            
            # Draw gauge
            angle = (avg_score / 100) * 180  # Half circle
            import math
            center_x, center_y = 100, 150
            radius = 80
            
            # Background arc
            gauge_canvas.create_arc(center_x - radius, center_y - radius,
                                    center_x + radius, center_y + radius,
                                    start=180, extent=180, fill='#ecf0f1', outline='')
            
            # Colored arc based on score
            if avg_score >= 60:
                color = '#2ecc71'
            elif avg_score >= 40:
                color = '#f39c12'
            else:
                color = '#e74c3c'
            
            gauge_canvas.create_arc(center_x - radius, center_y - radius,
                                    center_x + radius, center_y + radius,
                                    start=180, extent=angle, fill=color, outline='')
            
            # Center text
            gauge_canvas.create_text(center_x, center_y, text=f"{avg_score:.1f}%",
                                     font=('Arial', 24, 'bold'), fill='#2c3e50')
            gauge_canvas.create_text(center_x, center_y + 40, text="Overall Score",
                                     font=('Arial', 12), fill='#7f8c8d')
        
        # ============================================
        # TAB 2: DETAILED RESULTS TABLE
        # ============================================
        tk.Label(details_frame, text="📋 All Quiz Results", font=('Arial', 20, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=15)
        
        # Filter frame
        filter_frame = tk.Frame(details_frame, bg='#f0f2f5')
        filter_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(filter_frame, text="Filter by Status:", font=('Arial', 11),
                bg='#f0f2f5').pack(side='left', padx=5)
        
        filter_var = tk.StringVar(value="All")
        filter_combo = ttk.Combobox(filter_frame, textvariable=filter_var, 
                                    values=['All', 'Pass', 'Fail'], width=15)
        filter_combo.pack(side='left', padx=5)
        
        # Search box
        tk.Label(filter_frame, text="Search Subject:", font=('Arial', 11),
                bg='#f0f2f5').pack(side='left', padx=20)
        
        search_entry = tk.Entry(filter_frame, font=('Arial', 11), width=20)
        search_entry.pack(side='left', padx=5)
        
        # Results Table Frame
        table_container = tk.Frame(details_frame, bg='white')
        table_container.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Treeview with scrollbars
        columns = ('Subject', 'Score', 'Percentage', 'Grade', 'Status', 'Date')
        tree = ttk.Treeview(table_container, columns=columns, show='headings', height=15)
        
        # Configure columns
        tree.column('Subject', width=180)
        tree.column('Score', width=100)
        tree.column('Percentage', width=100)
        tree.column('Grade', width=80)
        tree.column('Status', width=100)
        tree.column('Date', width=120)
        
        for col in columns:
            tree.heading(col, text=col)
        
        # Scrollbars
        vsb = ttk.Scrollbar(table_container, orient='vertical', command=tree.yview)
        hsb = ttk.Scrollbar(table_container, orient='horizontal', command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        table_container.grid_rowconfigure(0, weight=1)
        table_container.grid_columnconfigure(0, weight=1)
        
        # Function to update table
        def update_table():
            # Clear existing items
            for item in tree.get_children():
                tree.delete(item)
            
            for result in results:
                # Apply filter
                if filter_var.get() != 'All' and result[5] != filter_var.get().lower():
                    continue
                
                # Apply search
                if search_entry.get().lower() not in result[1].lower():
                    continue
                
                status_text = '✅ Pass' if result[5] == 'pass' else '❌ Fail'
                status_color = '#d5f5e3' if result[5] == 'pass' else '#fadbd8'
                
                item_id = tree.insert('', 'end', values=(
                    result[1],
                    f"{result[3]}/{result[4]}",
                    f"{result[2]:.1f}%",
                    result[6],
                    status_text,
                    result[7][:10] if result[7] else "N/A"
                ))
                
                # Color row based on status
                tree.tag_configure('pass_row', background='#d5f5e3')
                tree.tag_configure('fail_row', background='#fadbd8')
                
                if result[5] == 'pass':
                    tree.item(item_id, tags=('pass_row',))
                else:
                    tree.item(item_id, tags=('fail_row',))
        
        # Bind filter events
        filter_var.trace('w', lambda *args: update_table())
        search_entry.bind('<KeyRelease>', lambda e: update_table())
        
        update_table()
        
        # Export button
        export_btn = tk.Button(details_frame, text="📎 Export Results", font=('Arial', 11),
                              bg='#3498db', fg='white', relief='flat', cursor='hand2',
                              command=lambda: self.export_results(results))
        export_btn.pack(pady=10)
        
        # ============================================
        # TAB 3: SUBJECT-WISE ANALYSIS
        # ============================================
        tk.Label(subject_frame, text="📚 Subject-wise Performance Analysis", font=('Arial', 20, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=15)
        
        if subject_performance:
            # Create treeview for subject performance
            subject_columns = ('Subject', 'Average Score', 'Best Score', 'Attempts', 'Status')
            subject_tree = ttk.Treeview(subject_frame, columns=subject_columns, show='headings', height=8)
            
            for col in subject_columns:
                subject_tree.heading(col, text=col)
                subject_tree.column(col, width=150)
            
            subject_tree.pack(fill='x', padx=50, pady=20)
            
            for perf in subject_performance:
                subject_name, avg_score, attempts, best_score = perf
                status = '✅ Good' if avg_score >= 60 else '⚠️ Needs Improvement'
                status_color = '#2ecc71' if avg_score >= 60 else '#e74c3c'
                
                item_id = subject_tree.insert('', 'end', values=(
                    subject_name,
                    f"{avg_score:.1f}%",
                    f"{best_score:.1f}%",
                    attempts,
                    status
                ))
                
                if avg_score >= 60:
                    subject_tree.tag_configure('good', background='#d5f5e3')
                    subject_tree.item(item_id, tags=('good',))
                else:
                    subject_tree.tag_configure('needs', background='#fadbd8')
                    subject_tree.item(item_id, tags=('needs',))
            
            # Recommendations based on performance
            rec_frame = tk.LabelFrame(subject_frame, text="📝 Recommendations", 
                                     font=('Arial', 14, 'bold'), bg='white')
            rec_frame.pack(fill='x', padx=50, pady=20)
            
            weak_subjects = [p for p in subject_performance if p[1] < 60]
            
            if weak_subjects:
                tk.Label(rec_frame, text="Consider focusing more on these subjects:", 
                        font=('Arial', 12), bg='white', fg='#e74c3c').pack(anchor='w', padx=20, pady=10)
                
                for subject in weak_subjects[:3]:
                    tk.Label(rec_frame, text=f"• {subject[0]} (Average: {subject[1]:.1f}%)", 
                            font=('Arial', 11), bg='white', fg='#7f8c8d').pack(anchor='w', padx=40, pady=2)
            else:
                tk.Label(rec_frame, text="🎉 Excellent work! You're performing well in all subjects!", 
                        font=('Arial', 12, 'bold'), bg='white', fg='#2ecc71').pack(pady=20)
            
            # Add retake quiz button for weak subjects
            if weak_subjects:
                retake_frame = tk.Frame(rec_frame, bg='white')
                retake_frame.pack(pady=10)
                
                tk.Label(retake_frame, text="Want to improve? ", font=('Arial', 11),
                        bg='white').pack(side='left')
                
                def retake_quiz():
                    # Close this window and open quiz for selected subject
                    self.window.destroy()
                    from quiz_window import QuizWindow
                    QuizWindow(self.parent, self.db, self.user, weak_subjects[0][0], self.refresh_callback)
                
                retake_btn = tk.Button(retake_frame, text="Retake Quiz", font=('Arial', 11, 'bold'),
                                      bg='#f39c12', fg='white', relief='flat', cursor='hand2',
                                      command=retake_quiz)
                retake_btn.pack(side='left', padx=10)
        else:
            tk.Label(subject_frame, text="No results available yet. Take a quiz to see your performance!",
                    font=('Arial', 14), bg='#f0f2f5', fg='#7f8c8d').pack(pady=50)
        
        # Bottom buttons
        button_frame = tk.Frame(self.window, bg='#f0f2f5')
        button_frame.pack(pady=20)
        
        refresh_btn = tk.Button(button_frame, text="🔄 Refresh", font=('Arial', 11, 'bold'),
                               bg='#3498db', fg='white', relief='flat', cursor='hand2',
                               command=self.refresh_results)
        refresh_btn.pack(side='left', padx=10)
        
        close_btn = tk.Button(button_frame, text="✖ Close", font=('Arial', 11, 'bold'),
                             bg='#7f8c8d', fg='white', relief='flat', cursor='hand2',
                             command=self.window.destroy)
        close_btn.pack(side='left', padx=10)
    
    def export_results(self, results):
        """Export results to a text file"""
        if not results:
            messagebox.showwarning("No Data", "No results to export!")
            return
        
        from datetime import datetime
        filename = f"results_{self.user['name']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        try:
            with open(filename, 'w') as f:
                f.write("="*60 + "\n")
                f.write(f"EDUSUPPORT - QUIZ RESULTS\n")
                f.write(f"Student: {self.user['name']}\n")
                f.write(f"Email: {self.user['email']}\n")
                f.write(f"Export Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("="*60 + "\n\n")
                
                for result in results:
                    f.write(f"Subject: {result[1]}\n")
                    f.write(f"Score: {result[3]}/{result[4]}\n")
                    f.write(f"Percentage: {result[2]:.1f}%\n")
                    f.write(f"Grade: {result[6]}\n")
                    f.write(f"Status: {result[5].upper()}\n")
                    f.write(f"Date: {result[7]}\n")
                    f.write("-"*40 + "\n")
                
                f.write("\n" + "="*60 + "\n")
                f.write("END OF REPORT\n")
                f.write("="*60 + "\n")
            
            messagebox.showinfo("Export Successful", f"Results exported to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Export Failed", f"Error exporting results: {str(e)}")
    
    def refresh_results(self):
        """Refresh the results window"""
        self.window.destroy()
        ResultWindow(self.parent, self.db, self.user, self.refresh_callback)