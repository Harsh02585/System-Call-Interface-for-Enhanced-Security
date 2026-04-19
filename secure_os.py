import tkinter as tk
from tkinter import messagebox, filedialog
import hashlib
import datetime
import os
import json

THEME = {
    'bg': '#0a0e27',
    'fg': '#e2e8f0',
    'accent': '#6366f1',
    'secondary': '#1e293b',
    'danger': '#ef4444',
    'success': '#22c55e',
    'warning': '#f59e0b',
    'card_bg': '#0f172a'
}

FONT_FAMILY = "Segoe UI"
LOG_FILE = "logs.txt"
USERS_FILE = "users.json"

if os.path.exists(USERS_FILE):
    os.remove(USERS_FILE)

if os.path.exists(LOG_FILE):
    os.remove(LOG_FILE)

users = {
    "admin": {
        "password": hashlib.sha256("admin123".encode()).hexdigest(),
        "role": "admin",
        "last_login": None
    },
    "user1": {
        "password": hashlib.sha256("user1".encode()).hexdigest(),
        "role": "user",
        "last_login": None
    }
}

def save_users():
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=4)

save_users()

current_user = None
current_role = None
recent_files = []
stats = {"open": 0, "save": 0}

def add_log(user, action, status, details=""):
    with open(LOG_FILE, "a") as f:
        f.write(f"{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | {user} | {action} | {status} | {details}\n")

def modern_input(parent, prompt, password=False):
    win = tk.Toplevel(parent)
    win.title("Input")
    win.geometry("400x200")
    win.configure(bg=THEME['bg'])
    win.transient(parent)
    win.grab_set()
    
    tk.Label(win, text=prompt, font=(FONT_FAMILY, 11), bg=THEME['bg'], fg=THEME['fg']).pack(pady=20)
    entry = tk.Entry(win, font=(FONT_FAMILY, 11), bg=THEME['secondary'], fg=THEME['fg'], width=30, show="*" if password else "")
    entry.pack(pady=10)
    entry.bind('<Return>', lambda e: win.destroy())
    
    result = []
    def submit():
        result.append(entry.get())
        win.destroy()
    
    tk.Button(win, text="Submit", command=submit, bg=THEME['accent'], fg='white', padx=20, pady=5, font=(FONT_FAMILY, 10)).pack(pady=10)
    
    entry.focus()
    win.wait_window()
    return result[0] if result else None

def open_file():
    file = filedialog.askopenfilename()
    if file:
        try:
            with open(file, "r", encoding='utf-8') as f:
                data = f.read()
            recent_files.append(file)
            stats["open"] += 1
            add_log(current_user, "OPEN", "SUCCESS", file)
            
            win = tk.Toplevel()
            win.title(f"Editor - {os.path.basename(file)}")
            win.geometry("800x600")
            win.configure(bg=THEME['bg'])
            
            text = tk.Text(win, font=("Consolas", 11), bg=THEME['secondary'], fg=THEME['fg'], insertbackground='white', wrap='word')
            text.pack(fill="both", expand=True, padx=10, pady=10)
            text.insert(tk.END, data)
            
            def save():
                try:
                    with open(file, "w", encoding='utf-8') as f:
                        f.write(text.get("1.0", tk.END))
                    stats["save"] += 1
                    add_log(current_user, "SAVE", "SUCCESS", file)
                    messagebox.showinfo("Success", "File saved!")
                except Exception as e:
                    messagebox.showerror("Error", str(e))
            
            tk.Button(win, text="💾 Save", command=save, bg=THEME['success'], fg='white', padx=20, pady=5, font=(FONT_FAMILY, 10)).pack(pady=10)
        except Exception as e:
            messagebox.showerror("Error", f"Cannot open file: {str(e)}")

def search_file():
    query = modern_input(root, "Enter text to search:")
    if not query:
        return
    file = filedialog.askopenfilename()
    if file:
        try:
            with open(file, 'r', encoding='utf-8', errors='ignore') as f:
                if query.lower() in f.read().lower():
                    messagebox.showinfo("Found", f"'{query}' found in file!")
                else:
                    messagebox.showerror("Not Found", f"'{query}' not found")
        except Exception as e:
            messagebox.showerror("Error", str(e))

def file_info():
    file = filedialog.askopenfilename()
    if file:
        try:
            stat = os.stat(file)
            info = f"📁 {os.path.basename(file)}\nSize: {stat.st_size} bytes\nModified: {datetime.datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')}"
            messagebox.showinfo("File Info", info)
        except Exception as e:
            messagebox.showerror("Error", str(e))

def show_recent():
    if recent_files:
        msg = "\n".join([f"{i+1}. {os.path.basename(f)}" for i, f in enumerate(recent_files[-5:])])
        messagebox.showinfo("Recent Files", msg)
    else:
        messagebox.showinfo("Recent Files", "No files opened")

def show_stats():
    messagebox.showinfo("Statistics", f"📊 Session Stats\nFiles Opened: {stats['open']}\nFiles Saved: {stats['save']}")

def change_password():
    new_pass = modern_input(root, "Enter new password (min 4 chars):", password=True)
    if new_pass:
        if len(new_pass) >= 4:
            users[current_user]["password"] = hashlib.sha256(new_pass.encode()).hexdigest()
            save_users()
            add_log(current_user, "PASSWORD_CHANGE", "SUCCESS")
            messagebox.showinfo("Success", "Password changed successfully!")
        else:
            messagebox.showerror("Error", "Password must be at least 4 characters!")

def create_user():
    if current_role != "admin":
        messagebox.showerror("Access Denied", "Admin only!")
        return
    
    win = tk.Toplevel()
    win.title("Create User")
    win.geometry("400x400")
    win.configure(bg=THEME['bg'])
    
    tk.Label(win, text="Create New User", font=(FONT_FAMILY, 14, "bold"), bg=THEME['bg'], fg=THEME['accent']).pack(pady=20)
    
    tk.Label(win, text="Username:", font=(FONT_FAMILY, 10), bg=THEME['bg'], fg=THEME['fg']).pack()
    u_entry = tk.Entry(win, font=(FONT_FAMILY, 10), bg=THEME['secondary'], fg=THEME['fg'])
    u_entry.pack(pady=5)
    
    tk.Label(win, text="Password:", font=(FONT_FAMILY, 10), bg=THEME['bg'], fg=THEME['fg']).pack()
    p_entry = tk.Entry(win, show="*", font=(FONT_FAMILY, 10), bg=THEME['secondary'], fg=THEME['fg'])
    p_entry.pack(pady=5)
    
    tk.Label(win, text="Role:", font=(FONT_FAMILY, 10), bg=THEME['bg'], fg=THEME['fg']).pack()
    role_var = tk.StringVar(value="user")
    tk.Radiobutton(win, text="User", variable=role_var, value="user", bg=THEME['bg'], fg=THEME['fg'], selectcolor=THEME['bg'], font=(FONT_FAMILY, 10)).pack()
    tk.Radiobutton(win, text="Admin", variable=role_var, value="admin", bg=THEME['bg'], fg=THEME['fg'], selectcolor=THEME['bg'], font=(FONT_FAMILY, 10)).pack()
    
    def submit():
        username = u_entry.get().strip()
        password = p_entry.get()
        role = role_var.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Username and password cannot be empty!")
            return
        
        if len(password) < 4:
            messagebox.showerror("Error", "Password must be at least 4 characters!")
            return
        
        if username in users:
            messagebox.showerror("Error", "Username already exists!")
            return
        
        users[username] = {
            "password": hashlib.sha256(password.encode()).hexdigest(),
            "role": role,
            "last_login": None
        }
        save_users()
        add_log(current_user, "CREATE_USER", "SUCCESS", username)
        messagebox.showinfo("Success", f"User '{username}' created successfully!")
        win.destroy()
    
    tk.Button(win, text="Create", command=submit, bg=THEME['success'], fg='white', padx=20, pady=5, font=(FONT_FAMILY, 10)).pack(pady=20)

def delete_file():
    if current_role != "admin":
        messagebox.showerror("Access Denied", "Admin only!")
        return
    file = filedialog.askopenfilename()
    if file and messagebox.askyesno("Confirm", f"Delete {file}?"):
        try:
            os.remove(file)
            add_log(current_user, "DELETE", "SUCCESS", file)
            messagebox.showinfo("Deleted", "File deleted successfully!")
        except Exception as e:
            messagebox.showerror("Error", str(e))

def view_logs():
    if current_role != "admin":
        messagebox.showerror("Access Denied", "Admin only!")
        return
    win = tk.Toplevel()
    win.title("System Logs")
    win.geometry("800x500")
    win.configure(bg=THEME['bg'])
    
    text = tk.Text(win, bg=THEME['secondary'], fg=THEME['fg'], font=("Consolas", 10))
    text.pack(fill="both", expand=True, padx=10, pady=10)
    
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            text.insert(tk.END, f.read())
    else:
        text.insert(tk.END, "No logs available.")

def logout():
    """Common logout function for both user and admin"""
    if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
        global current_user, current_role, recent_files, stats
        if current_user:
            add_log(current_user, "LOGOUT", "SUCCESS")
        # Reset globals
        current_user = None
        current_role = None
        recent_files = []
        stats = {"open": 0, "save": 0}
        # Go back to login screen
        login_screen()

def dashboard():
    for widget in root.winfo_children():
        widget.destroy()
    
    root.geometry("1000x600")
    root.configure(bg=THEME['bg'])
    root.title(f"SecureOS - {current_user}")
    
    main_container = tk.Frame(root, bg=THEME['bg'])
    main_container.pack(fill="both", expand=True)
    
    
    sidebar = tk.Frame(main_container, bg=THEME['card_bg'], width=280)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)
    
    
    canvas = tk.Canvas(sidebar, bg=THEME['card_bg'], highlightthickness=0)
    scrollbar = tk.Scrollbar(sidebar, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg=THEME['card_bg'])
    
    scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=280)
    canvas.configure(yscrollcommand=scrollbar.set)
    
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    
    def on_mousewheel(event):
        canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    canvas.bind_all("<MouseWheel>", on_mousewheel)
    
    tk.Label(scrollable_frame, text=f"👤 {current_user.upper()}", font=(FONT_FAMILY, 14, "bold"), bg=THEME['card_bg'], fg=THEME['accent']).pack(pady=20)
    tk.Label(scrollable_frame, text=f"Role: {current_role.upper()}", font=(FONT_FAMILY, 11), bg=THEME['card_bg'], fg=THEME['success']).pack()
    
    clock = tk.Label(scrollable_frame, font=(FONT_FAMILY, 11), bg=THEME['card_bg'], fg="#38bdf8")
    clock.pack(pady=15)
    
    def update_clock():
        clock.config(text=datetime.datetime.now().strftime("%H:%M:%S\n%d-%b-%y"))
        clock.after(1000, update_clock)
    
    update_clock()
    
    tk.Frame(scrollable_frame, bg=THEME['secondary'], height=2).pack(fill='x', padx=15, pady=10)
    
    logout_btn = tk.Button(scrollable_frame, text="🚪 LOGOUT", command=logout, bg=THEME['danger'], fg='white',
                           font=(FONT_FAMILY, 12, "bold"), relief='flat', pady=10)
    logout_btn.pack(fill='x', padx=15, pady=(10, 10))
    logout_btn.bind("<Enter>", lambda e: logout_btn.configure(bg='#dc2626'))
    logout_btn.bind("<Leave>", lambda e: logout_btn.configure(bg=THEME['danger']))
    
    tk.Frame(scrollable_frame, bg=THEME['secondary'], height=2).pack(fill='x', padx=15, pady=10)
    
    buttons = [
        ("📁 Open File", open_file),
        ("🔍 Search", search_file),
        ("ℹ️ File Info", file_info),
        ("🕐 Recent", show_recent),
        ("📊 Stats", show_stats),
        ("🔑 Change Password", change_password)
    ]
    
    for text, cmd in buttons:
        btn = tk.Button(scrollable_frame, text=text, command=cmd, bg=THEME['secondary'], fg=THEME['fg'], 
                       font=(FONT_FAMILY, 11), relief='flat', pady=8, anchor='w')
        btn.pack(fill='x', padx=15, pady=5)
        btn.bind("<Enter>", lambda e, b=btn: b.configure(bg=THEME['accent']))
        btn.bind("<Leave>", lambda e, b=btn: b.configure(bg=THEME['secondary']))
    
    tk.Frame(scrollable_frame, bg=THEME['secondary'], height=2).pack(fill='x', padx=15, pady=10)
    
    if current_role == "admin":
        tk.Label(scrollable_frame, text="⚙️ ADMIN TOOLS", font=(FONT_FAMILY, 11, "bold"), bg=THEME['card_bg'], fg=THEME['warning']).pack(pady=(10, 5))
        admin_buttons = [
            ("👥 Create User", create_user),
            ("🗑️ Delete File", delete_file),
            ("📜 View Logs", view_logs)
        ]
        for text, cmd in admin_buttons:
            btn = tk.Button(scrollable_frame, text=text, command=cmd, bg='#4c1d95', fg=THEME['fg'],
                           font=(FONT_FAMILY, 11), relief='flat', pady=8, anchor='w')
            btn.pack(fill='x', padx=15, pady=5)
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg='#6d28d9'))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(bg='#4c1d95'))
    
    main = tk.Frame(main_container, bg=THEME['bg'])
    main.pack(fill="both", expand=True)
    
    welcome_card = tk.Frame(main, bg=THEME['card_bg'], relief='flat')
    welcome_card.pack(expand=True, fill='both', padx=40, pady=40)
    
    tk.Label(welcome_card, text="🛡️ SECURE OS", font=(FONT_FAMILY, 24, "bold"), 
             bg=THEME['card_bg'], fg=THEME['accent']).pack(expand=True)
    tk.Label(welcome_card, text="System Call Interface with Enhanced Security", 
             font=(FONT_FAMILY, 12), bg=THEME['card_bg'], fg=THEME['fg']).pack(pady=10)
    
    stats_frame = tk.Frame(welcome_card, bg=THEME['card_bg'])
    stats_frame.pack(pady=20)
    
    for value, label in [(stats['open'], "Files Opened"), (stats['save'], "Files Saved")]:
        frame = tk.Frame(stats_frame, bg=THEME['secondary'], relief='flat')
        frame.pack(side='left', padx=15)
        tk.Label(frame, text=str(value), font=(FONT_FAMILY, 20, "bold"),
                bg=THEME['secondary'], fg=THEME['accent']).pack(padx=20, pady=(10, 0))
        tk.Label(frame, text=label, font=(FONT_FAMILY, 10),
                bg=THEME['secondary'], fg=THEME['fg']).pack(padx=20, pady=(0, 10))

def login_screen():
    for widget in root.winfo_children():
        widget.destroy()
    
    root.geometry("500x550")
    root.configure(bg=THEME['bg'])
    root.title("SecureOS - Login")
    
    main_container = tk.Frame(root, bg=THEME['bg'])
    main_container.pack(expand=True, fill="both")
    
    center_frame = tk.Frame(main_container, bg=THEME['bg'])
    center_frame.pack(expand=True)
    
    login_card = tk.Frame(center_frame, bg=THEME['card_bg'], relief='flat', bd=0)
    login_card.pack(padx=40, pady=40)
    
    tk.Label(login_card, text="🔐 SECURE OS", font=(FONT_FAMILY, 24, "bold"), 
             bg=THEME['card_bg'], fg=THEME['accent']).pack(pady=(30, 10))
    tk.Label(login_card, text="System Call Interface", font=(FONT_FAMILY, 12), 
             bg=THEME['card_bg'], fg=THEME['fg']).pack(pady=(0, 30))
    
    tk.Label(login_card, text="Username", font=(FONT_FAMILY, 11), bg=THEME['card_bg'], fg=THEME['fg']).pack(anchor='w', padx=40)
    user_entry = tk.Entry(login_card, font=(FONT_FAMILY, 12), bg=THEME['secondary'], fg=THEME['fg'], relief='flat')
    user_entry.pack(pady=(5, 15), padx=40, fill='x')
    
    tk.Label(login_card, text="Password", font=(FONT_FAMILY, 11), bg=THEME['card_bg'], fg=THEME['fg']).pack(anchor='w', padx=40)
    pass_entry = tk.Entry(login_card, show="*", font=(FONT_FAMILY, 12), bg=THEME['secondary'], fg=THEME['fg'], relief='flat')
    pass_entry.pack(pady=(5, 25), padx=40, fill='x')
    
    attempts = 0
    
    def login(role):
        nonlocal attempts
        user = user_entry.get().strip()
        password = pass_entry.get()
        
        if not user or not password:
            messagebox.showerror("Error", "Please enter username and password!")
            return
        
        pwd_hash = hashlib.sha256(password.encode()).hexdigest()
        
        if user in users and users[user]["password"] == pwd_hash and users[user]["role"] == role:
            global current_user, current_role
            current_user = user
            current_role = role
            users[user]["last_login"] = datetime.datetime.now().isoformat()
            save_users()
            add_log(user, "LOGIN", "SUCCESS", role)
            dashboard()
        else:
            attempts += 1
            add_log(user, "LOGIN", "FAILED", f"Attempt {attempts}")
            remaining = 3 - attempts
            messagebox.showerror("Error", f"Invalid credentials! {remaining} attempts left")
            
            if attempts >= 3:
                messagebox.showwarning("Security Alert", "Too many failed attempts!")
                user_entry.delete(0, tk.END)
                pass_entry.delete(0, tk.END)
                attempts = 0
    
    btn_frame = tk.Frame(login_card, bg=THEME['card_bg'])
    btn_frame.pack(pady=10)
    
    user_btn = tk.Button(btn_frame, text="👤 User Login", command=lambda: login("user"), 
                        bg=THEME['success'], fg='white', font=(FONT_FAMILY, 11, "bold"), 
                        padx=25, pady=8, relief='flat')
    user_btn.pack(side='left', padx=10)
    
    admin_btn = tk.Button(btn_frame, text="👑 Admin Login", command=lambda: login("admin"), 
                         bg=THEME['danger'], fg='white', font=(FONT_FAMILY, 11, "bold"), 
                         padx=25, pady=8, relief='flat')
    admin_btn.pack(side='left', padx=10)
   
    user_entry.bind('<Return>', lambda e: login("user"))
    pass_entry.bind('<Return>', lambda e: login("user"))


root = tk.Tk()
login_screen()
root.mainloop()