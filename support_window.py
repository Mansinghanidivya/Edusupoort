import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

class SupportWindow:
    def __init__(self, parent, db, user, refresh_callback):
        self.parent = parent
        self.db = db
        self.user = user
        self.refresh_callback = refresh_callback
        
        self.window = tk.Toplevel(parent)
        self.window.title(f"Academic Support - {user['name']}")
        self.window.geometry="width=900,height=700"
        self.window.configure(bg='#f0f2f5')
        
        # Make window modal
        self.window.transient(parent)
        self.window.grab_set()
        
        self.load_support_requests()
    
    def load_support_requests(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Get failed results without support requests
        cursor.execute('''
            SELECT r.result_id, r.subject_id, s.subject_name, r.percentage, r.obtained_marks, r.total_marks, r.grade
            FROM results r
            JOIN subjects s ON r.subject_id = s.subject_id
            WHERE r.student_id = ? AND r.status = 'fail'
            AND NOT EXISTS (SELECT 1 FROM support_requests sr WHERE sr.result_id = r.result_id)
            ORDER BY r.calculated_at DESC
        ''', (self.user['user_id'],))
        
        failed_results = cursor.fetchall()
        
        # Get existing support requests with teacher info
        cursor.execute('''
            SELECT sr.request_id, s.subject_name, r.percentage, r.obtained_marks, r.total_marks,
                   sr.request_message, sr.teacher_response, sr.status, sr.priority, 
                   sr.requested_at, sr.responded_at,
                   u.name as teacher_name
            FROM support_requests sr
            JOIN subjects s ON sr.subject_id = s.subject_id
            JOIN results r ON sr.result_id = r.result_id
            LEFT JOIN users u ON sr.teacher_id = u.user_id
            WHERE sr.student_id = ?
            ORDER BY sr.requested_at DESC
        ''', (self.user['user_id'],))
        
        existing_requests = cursor.fetchall()
        
        # Get stats
        cursor.execute('''
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) as pending,
                SUM(CASE WHEN status = 'accepted' THEN 1 ELSE 0 END) as accepted,
                SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed
            FROM support_requests
            WHERE student_id = ?
        ''', (self.user['user_id'],))
        
        stats = cursor.fetchone()
        
        conn.close()
        
        # Create notebook for tabs
        notebook = ttk.Notebook(self.window)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Tab 1: My Support Requests
        requests_frame = tk.Frame(notebook, bg='#f0f2f5')
        notebook.add(requests_frame, text="📋 My Support Requests")
        
        # Tab 2: New Request
        new_frame = tk.Frame(notebook, bg='#f0f2f5')
        notebook.add(new_frame, text="➕ New Support Request")
        
        # ============================================
        # TAB 1: EXISTING REQUESTS
        # ============================================
        tk.Label(requests_frame, text="My Academic Support Requests", font=('Arial', 20, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=15)
        
        # Stats cards
        if stats and stats[0] > 0:
            stats_frame = tk.Frame(requests_frame, bg='#f0f2f5')
            stats_frame.pack(fill='x', padx=20, pady=10)
            
            stats_data = [
                ("📊 Total Requests", stats[0] or 0, "#3498db"),
                ("⏳ Pending", stats[1] or 0, "#f39c12"),
                ("✅ Accepted", stats[2] or 0, "#2ecc71"),
                ("🎉 Completed", stats[3] or 0, "#9b59b6")
            ]
            
            for i, (label, value, color) in enumerate(stats_data):
                card = tk.Frame(stats_frame, bg='white', relief='raised', bd=1)
                card.grid(row=0, column=i, padx=10, pady=10, sticky='nsew')
                stats_frame.grid_columnconfigure(i, weight=1)
                
                tk.Label(card, text=label, font=('Arial', 11), bg='white', fg='#7f8c8d').pack(pady=(10,5))
                tk.Label(card, text=str(value), font=('Arial', 24, 'bold'), bg='white', fg=color).pack(pady=(0,10))
        
        if existing_requests:
            # Create Treeview with scrollbars
            tree_frame = tk.Frame(requests_frame, bg='white')
            tree_frame.pack(fill='both', expand=True, padx=20, pady=10)
            
            columns = ('Subject', 'Score', 'Priority', 'Status', 'Teacher', 'Request Date', 'Response')
            tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=12)
            
            # Configure columns
            tree.column('Subject', width=120)
            tree.column('Score', width=80)
            tree.column('Priority', width=80)
            tree.column('Status', width=100)
            tree.column('Teacher', width=120)
            tree.column('Request Date', width=100)
            tree.column('Response', width=150)
            
            for col in columns:
                tree.heading(col, text=col)
            
            # Scrollbars
            vsb = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
            hsb = ttk.Scrollbar(tree_frame, orient='horizontal', command=tree.xview)
            tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
            
            tree.grid(row=0, column=0, sticky='nsew')
            vsb.grid(row=0, column=1, sticky='ns')
            hsb.grid(row=1, column=0, sticky='ew')
            
            tree_frame.grid_rowconfigure(0, weight=1)
            tree_frame.grid_columnconfigure(0, weight=1)
            
            # Priority and status colors
            priority_colors = {
                'low': '🟢 Low',
                'medium': '🟡 Medium',
                'high': '🔴 High'
            }
            
            status_colors = {
                'pending': '🟡 Pending',
                'accepted': '🔵 Accepted',
                'completed': '🟢 Completed',
                'rejected': '🔴 Rejected'
            }
            
            for req in existing_requests:
                req_id, subject, percentage, obtained, total, message, response, status, priority, req_date, resp_date, teacher = req
                
                priority_text = priority_colors.get(priority, priority)
                status_text = status_colors.get(status, status)
                teacher_name = teacher if teacher else "Not assigned"
                response_text = (response[:50] + '...') if response and len(response) > 50 else (response or "Awaiting response")
                
                item_id = tree.insert('', 'end', values=(
                    subject,
                    f"{percentage:.1f}%",
                    priority_text,
                    status_text,
                    teacher_name,
                    req_date[:10] if req_date else "N/A",
                    response_text
                ))
                
                # Color code based on status
                if status == 'completed':
                    tree.tag_configure('completed', background='#d5f5e3')
                    tree.item(item_id, tags=('completed',))
                elif status == 'accepted':
                    tree.tag_configure('accepted', background='#d4e6f1')
                    tree.item(item_id, tags=('accepted',))
                elif status == 'pending':
                    tree.tag_configure('pending', background='#fdebd0')
                    tree.item(item_id, tags=('pending',))
                elif status == 'rejected':
                    tree.tag_configure('rejected', background='#fadbd8')
                    tree.item(item_id, tags=('rejected',))
            
            # Double-click to view details
            def on_double_click(event):
                selection = tree.selection()
                if selection:
                    item = tree.item(selection[0])
                    values = item['values']
                    
                    # Find full request details
                    for req in existing_requests:
                        if req[1] == values[0] and f"{req[3]:.1f}%" == values[1]:
                            self.show_request_details(req)
                            break
            
            tree.bind('<Double-Button-1>', on_double_click)
            
            # Instructions
            tk.Label(requests_frame, text="💡 Double-click on any request to view full details", 
                    font=('Arial', 10, 'italic'), bg='#f0f2f5', fg='#7f8c8d').pack(pady=5)
        
        else:
            tk.Label(requests_frame, text="No support requests found.", 
                    font=('Arial', 14), bg='#f0f2f5', fg='#7f8c8d').pack(pady=50)
            tk.Label(requests_frame, text="Go to 'New Support Request' tab to request help for failed quizzes.", 
                    font=('Arial', 11), bg='#f0f2f5', fg='#3498db').pack()
        
        # ============================================
        # TAB 2: NEW SUPPORT REQUEST
        # ============================================
        tk.Label(new_frame, text="Request Academic Support", font=('Arial', 20, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=15)
        
        tk.Label(new_frame, text="Select a failed quiz to request help from your teacher", 
                font=('Arial', 11), bg='#f0f2f5', fg='#7f8c8d').pack(pady=(0,20))
        
        if failed_results:
            # Create scrollable frame for failed quizzes
            canvas = tk.Canvas(new_frame, bg='#f0f2f5', highlightthickness=0)
            scrollbar = tk.Scrollbar(new_frame, orient='vertical', command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg='#f0f2f5')
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor='nw')
            canvas.configure(yscrollcommand=scrollbar.set)
            
            canvas.pack(side='left', fill='both', expand=True, padx=20)
            scrollbar.pack(side='right', fill='y')
            
            # Variable to store selected result
            self.selected_result = tk.IntVar()
            
            for idx, result in enumerate(failed_results):
                result_id, subject_id, subject_name, percentage, obtained, total, grade = result
                
                # Create card for each failed quiz
                card = tk.Frame(scrollable_frame, bg='white', relief='solid', bd=1)
                card.pack(fill='x', pady=10, padx=10)
                
                # Radio button to select
                rb = tk.Radiobutton(card, variable=self.selected_result, value=idx,
                                   bg='white', command=lambda: None)
                rb.pack(side='left', padx=15, pady=15)
                
                # Quiz info
                info_frame = tk.Frame(card, bg='white')
                info_frame.pack(side='left', fill='x', expand=True, padx=10, pady=10)
                
                tk.Label(info_frame, text=f"📚 {subject_name}", font=('Arial', 14, 'bold'),
                        bg='white', fg='#e74c3c').pack(anchor='w')
                
                score_text = f"Score: {obtained}/{total} ({percentage:.1f}%) | Grade: {grade}"
                tk.Label(info_frame, text=score_text, font=('Arial', 11),
                        bg='white', fg='#7f8c8d').pack(anchor='w', pady=(5,0))
                
                # Message input (shown when selected)
                message_frame = tk.Frame(card, bg='white')
                message_frame.pack(side='right', padx=15, pady=10)
                
                def create_message_widget(frame, res_id=result_id, subj=subject_name, score=percentage):
                    msg_label = tk.Label(frame, text="Message (optional):", font=('Arial', 10),
                                        bg='white')
                    msg_label.pack(anchor='w')
                    
                    msg_text = tk.Text(frame, height=3, width=30)
                    msg_text.pack(pady=(5,0))
                    
                    # Store reference
                    if not hasattr(self, 'message_widgets'):
                        self.message_widgets = {}
                    self.message_widgets[res_id] = msg_text
                    
                    return msg_text
                
                # Initially create message widget but hide it
                msg_container = tk.Frame(card, bg='white')
                msg_container.pack(side='right', padx=15, pady=10)
                
                msg_text = tk.Text(msg_container, height=3, width=35, font=('Arial', 10))
                msg_text.pack()
                msg_text.insert('1.0', f"I need help with {subject_name}. I scored {percentage:.1f}% and would like additional guidance.")
                
                # Store reference
                if not hasattr(self, 'message_widgets'):
                    self.message_widgets = {}
                self.message_widgets[result_id] = msg_text
            
            # Submit button
            def submit_request():
                if not self.selected_result.get() and self.selected_result.get() != 0:
                    messagebox.showerror("Error", "Please select a quiz to request support for")
                    return
                
                idx = self.selected_result.get()
                result = failed_results[idx]
                result_id, subject_id, subject_name, percentage, obtained, total, grade = result
                
                # Get message
                message = self.message_widgets[result_id].get("1.0", tk.END).strip()
                if not message:
                    message = f"Need help with {subject_name} (Score: {percentage:.1f}%)"
                
                # Determine priority based on score
                if percentage < 40:
                    priority = 'high'
                elif percentage < 50:
                    priority = 'medium'
                else:
                    priority = 'low'
                
                conn = self.db.get_connection()
                cursor = conn.cursor()
                
                # Get teacher for this subject
                cursor.execute('''
                    SELECT teacher_id FROM teacher_subjects 
                    WHERE subject_id = ? LIMIT 1
                ''', (subject_id,))
                teacher = cursor.fetchone()
                teacher_id = teacher[0] if teacher else None
                
                cursor.execute('''
                    INSERT INTO support_requests (student_id, subject_id, result_id, teacher_id, request_message, priority, status)
                    VALUES (?, ?, ?, ?, ?, ?, 'pending')
                ''', (self.user['user_id'], subject_id, result_id, teacher_id, message, priority))
                
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Success", "Support request submitted successfully!\n\nYour teacher will review and respond soon.")
                self.window.destroy()
                self.refresh_callback()
            
            submit_btn = tk.Button(new_frame, text="📤 Submit Support Request", font=('Arial', 13, 'bold'),
                                  bg='#2ecc71', fg='white', relief='flat', cursor='hand2',
                                  command=submit_request)
            submit_btn.pack(pady=20)
            
        else:
            tk.Label(new_frame, text="✅ No failed quizzes found!", 
                    font=('Arial', 16, 'bold'), bg='#f0f2f5', fg='#2ecc71').pack(pady=50)
            tk.Label(new_frame, text="You have passed all your quizzes. Great job! Keep up the good work.", 
                    font=('Arial', 12), bg='#f0f2f5', fg='#7f8c8d').pack(pady=10)
        
        # Bottom buttons
        button_frame = tk.Frame(self.window, bg='#f0f2f5')
        button_frame.pack(pady=20)
        
        refresh_btn = tk.Button(button_frame, text="🔄 Refresh", font=('Arial', 11, 'bold'),
                               bg='#3498db', fg='white', relief='flat', cursor='hand2',
                               command=self.refresh_window)
        refresh_btn.pack(side='left', padx=10)
        
        close_btn = tk.Button(button_frame, text="✖ Close", font=('Arial', 11, 'bold'),
                             bg='#7f8c8d', fg='white', relief='flat', cursor='hand2',
                             command=self.window.destroy)
        close_btn.pack(side='left', padx=10)
    
    def show_request_details(self, request):
        """Show detailed view of a support request"""
        detail_window = tk.Toplevel(self.window)
        detail_window.title("Support Request Details")
        detail_window.geometry="width=600,height=500"
        detail_window.configure(bg='#f0f2f5')
        detail_window.transient(self.window)
        detail_window.grab_set()
        
        req_id, subject, percentage, obtained, total, message, response, status, priority, req_date, resp_date, teacher = request
        
        # Header
        tk.Label(detail_window, text="Support Request Details", font=('Arial', 18, 'bold'),
                bg='#f0f2f5', fg='#2c3e50').pack(pady=15)
        
        # Main frame
        main_frame = tk.Frame(detail_window, bg='white', relief='raised', bd=1)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Details
        details = [
            ("📚 Subject", subject),
            ("📊 Score", f"{percentage:.1f}% ({obtained}/{total})"),
            ("🎯 Priority", priority.upper()),
            ("📋 Status", status.upper()),
            ("👨‍🏫 Teacher", teacher if teacher else "Not assigned yet"),
            ("📅 Requested", req_date[:19] if req_date else "N/A"),
            ("📅 Responded", resp_date[:19] if resp_date else "Not responded yet")
        ]
        
        for i, (label, value) in enumerate(details):
            tk.Label(main_frame, text=f"{label}:", font=('Arial', 11, 'bold'),
                    bg='white').grid(row=i, column=0, sticky='e', padx=20, pady=10)
            tk.Label(main_frame, text=value, font=('Arial', 11),
                    bg='white', wraplength=300).grid(row=i, column=1, sticky='w', padx=20, pady=10)
        
        # Separator
        ttk.Separator(main_frame, orient='horizontal').grid(row=len(details), column=0, columnspan=2, sticky='ew', padx=20, pady=10)
        
        # Message
        tk.Label(main_frame, text="Your Message:", font=('Arial', 11, 'bold'),
                bg='white').grid(row=len(details)+1, column=0, sticky='ne', padx=20, pady=10)
        
        msg_frame = tk.Frame(main_frame, bg='#f8f9fa', relief='solid', bd=1)
        msg_frame.grid(row=len(details)+1, column=1, sticky='w', padx=20, pady=10)
        
        msg_label = tk.Label(msg_frame, text=message or "No message provided", 
                            font=('Arial', 10), bg='#f8f9fa', wraplength=350, justify='left')
        msg_label.pack(padx=10, pady=10)
        
        # Response
        row_offset = len(details)+2
        tk.Label(main_frame, text="Teacher Response:", font=('Arial', 11, 'bold'),
                bg='white').grid(row=row_offset, column=0, sticky='ne', padx=20, pady=10)
        
        resp_frame = tk.Frame(main_frame, bg='#e8f8f5', relief='solid', bd=1)
        resp_frame.grid(row=row_offset, column=1, sticky='w', padx=20, pady=10)
        
        resp_text = response if response else "Awaiting teacher response..."
        resp_color = "#2c3e50" if response else "#7f8c8d"
        
        resp_label = tk.Label(resp_frame, text=resp_text, font=('Arial', 10),
                             bg='#e8f8f5', fg=resp_color, wraplength=350, justify='left')
        resp_label.pack(padx=10, pady=10)
        
        # Close button
        close_btn = tk.Button(main_frame, text="Close", font=('Arial', 11, 'bold'),
                             bg='#7f8c8d', fg='white', relief='flat', cursor='hand2',
                             command=detail_window.destroy)
        close_btn.grid(row=row_offset+1, column=0, columnspan=2, pady=20)
    
    def refresh_window(self):
        """Refresh the support window"""
        self.window.destroy()
        SupportWindow(self.parent, self.db, self.user, self.refresh_callback)