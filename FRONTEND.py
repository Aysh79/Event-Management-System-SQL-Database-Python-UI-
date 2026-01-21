import re
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import pyodbc
from datetime import datetime, timedelta

# Database connection configuration for Windows Authentication
DB_CONFIG = {
    'server': 'AR\\SQLEXPRESS',  # Change to your SQL Server instance name
    'database': 'ems_db',
    'trusted_connection': 'yes',  # Windows Authentication
    'driver': '{ODBC Driver 17 for SQL Server}'
}

class EventManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Event Management System")
        self.root.geometry("1400x800")
        self.current_user = None
        self.user_roles = []
        
        # Apply pastel theme colors
        self.setup_theme()
        
        # Database connection
        self.conn = None
        self.connect_db()
        
        # Setup GUI
        self.setup_gui()
        
    def setup_theme(self):
        """Define pastel color theme"""
        self.colors = {
            'bg': '#FFF8F0',  # Soft beige background
            'sidebar': '#E6E6FA',  # Lavender
            'header': '#DDA0DD',  # Plum
            'accent': '#98FB98',  # Mint
            'accent2': '#FFDAB9',  # Peach
            'text': '#4A4A4A',
            'button': '#D8BFD8',  # Thistle
            'button_hover': '#E6E6FA',
            'entry_bg': '#FFFFFF',
            'listbox_bg': '#FFFFFF',
            'tree_bg': '#FFFFFF'
        }
        
        # Configure styles
        self.root.configure(bg=self.colors['bg'])

    # -----------------
    # Validation Helpers
    # -----------------
    def _is_valid_date(self, date_str: str) -> bool:
        return bool(re.match(r"^\d{4}-\d{2}-\d{2}$", date_str))

    def _is_valid_time(self, time_str: str) -> bool:
        return bool(re.match(r"^([01]\d|2[0-3]):[0-5]\d$", time_str))

    def _is_valid_email(self, email: str) -> bool:
        return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email))

    def _parse_datetime(self, date_str: str, time_str: str):
        """Parse date and time strings into a datetime object, or raise ValueError."""
        if not self._is_valid_date(date_str):
            raise ValueError("Invalid date format. Use YYYY-MM-DD")
        if not self._is_valid_time(time_str):
            raise ValueError("Invalid time format. Use HH:MM (24-hour)")
        return datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")

    def _format_date(self, dt):
        return dt.strftime("%Y-%m-%d") if hasattr(dt, 'strftime') else str(dt)

    def _format_time(self, dt):
        return dt.strftime("%H:%M") if hasattr(dt, 'strftime') else str(dt)

    def _format_currency(self, value):
        try:
            return f"${float(value):,.2f}"
        except Exception:
            return str(value)
        
    def connect_db(self):
        """Establish database connection with Windows Authentication"""
        try:
            if DB_CONFIG.get('trusted_connection', '').lower() == 'yes':
                # Windows Authentication connection string
                conn_str = (
                    f"DRIVER={DB_CONFIG['driver']};"
                    f"SERVER={DB_CONFIG['server']};"
                    f"DATABASE={DB_CONFIG['database']};"
                    "Trusted_Connection=yes;"
                )
            else:
                # SQL Server Authentication
                conn_str = (
                    f"DRIVER={DB_CONFIG['driver']};"
                    f"SERVER={DB_CONFIG['server']};"
                    f"DATABASE={DB_CONFIG['database']};"
                    f"UID={DB_CONFIG['username']};"
                    f"PWD={DB_CONFIG['password']}"
                )
            
            self.conn = pyodbc.connect(conn_str)
            self.cursor = self.conn.cursor()
            print("Database connected successfully with Windows Authentication")
        except pyodbc.InterfaceError as e:
            messagebox.showerror("Driver Error", 
                f"ODBC Driver not found. Please install 'ODBC Driver 17 for SQL Server'.\n\nError: {str(e)}")
            self.root.destroy()
        except pyodbc.OperationalError as e:
            messagebox.showerror("Connection Error", 
                f"Cannot connect to database. Please check:\n"
                f"1. SQL Server is running\n"
                f"2. Database 'ems_db' exists\n"
                f"3. Server name is correct\n\nError: {str(e)}")
            self.root.destroy()
        except Exception as e:
            messagebox.showerror("Database Error", f"Failed to connect to database: {str(e)}")
            self.root.destroy()
    
    def setup_gui(self):
        """Setup main GUI layout"""
        # Configure grid weights
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
        
        # Create sidebar
        self.create_sidebar()
        
        # Create main content area
        self.create_main_content()
        
        # Start with login screen
        self.show_login()
    
    def create_sidebar(self):
        """Create compact sidebar with logo/menu and logout button"""

        # 🔹 Control sidebar via grid column (PIXELS)
        self.root.grid_columnconfigure(0, minsize=200)   # ← adjust here (160–200 ideal)
        self.root.grid_columnconfigure(1, weight=1)

        # 🔹 Sidebar frame
        self.sidebar = tk.Frame(self.root, bg=self.colors['sidebar'])
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        # 🔹 Force pixel width
        self.sidebar.configure(width=200)

        # =========================
        # Logo / Title
        # =========================
        title_frame = tk.Frame(self.sidebar, bg=self.colors['sidebar'])
        title_frame.pack(fill="x", pady=(12, 12))

        logo_label = tk.Label(
            title_frame,
            text="🎉 EMS",
            font=("Segoe UI", 20, "bold"),   # smaller font
            bg=self.colors['sidebar'],
            fg="#6A5ACD"
        )
        logo_label.pack()

        title_label = tk.Label(
            title_frame,
            text="Event\nManagement",
            font=("Segoe UI", 11),
            bg=self.colors['sidebar'],
            fg=self.colors['text'],
            justify="center"
        )
        title_label.pack(pady=(6, 0))

        # =========================
        # Scrollable Menu
        # =========================
        menu_canvas = tk.Canvas(
            self.sidebar,
            bg=self.colors['sidebar'],
            highlightthickness=0,
            width=160          # 🔥 important
        )

        menu_scrollbar = ttk.Scrollbar(
            self.sidebar,
            orient="vertical",
            command=menu_canvas.yview
        )

        self.menu_frame = tk.Frame(menu_canvas, bg=self.colors['sidebar'])

        self.menu_frame.bind(
            "<Configure>",
            lambda e: menu_canvas.configure(scrollregion=menu_canvas.bbox("all"))
        )

        menu_canvas.create_window((0, 0), window=self.menu_frame, anchor="nw")
        menu_canvas.configure(yscrollcommand=menu_scrollbar.set)

        menu_canvas.pack(side="left", fill="both", expand=True, padx=6, pady=(0, 10))
        menu_scrollbar.pack(side="right", fill="y")

        # =========================
        # Menu buttons store
        # =========================
        self.menu_buttons = {}


        
    def create_main_content(self):
        """Create main content area"""
        # Header
        self.header = tk.Frame(
            self.root,
            bg=self.colors['header'],
            height=60
        )
        self.header.grid(row=0, column=1, sticky="ew")
        self.header.grid_propagate(False)
        
        # Title in header
        self.header_title = tk.Label(
            self.header,
            text="Event Management System",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors['header'],
            fg="white"
        )
        self.header_title.pack(side="left", padx=20, pady=10)
        
        # User info label
        self.user_label = tk.Label(
            self.header,
            text="Not logged in",
            font=("Segoe UI", 12),
            bg=self.colors['header'],
            fg="white"
        )
        self.user_label.pack(side="right", padx=20, pady=10)
        
        # Main content frame
        self.content_frame = tk.Frame(self.root, bg=self.colors['bg'])
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
    def show_login(self):
        """Show login screen"""
        self.clear_content()
        
        login_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        login_frame.pack(expand=True)
        
        # Title
        title = tk.Label(
            login_frame,
            text="Event Management System Login",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        title.pack(pady=(0, 40))
        
        # Login form
        form_frame = tk.Frame(login_frame, bg=self.colors['bg'])
        form_frame.pack()
        
        tk.Label(
            form_frame,
            text="Username:",
            font=("Segoe UI", 12),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).grid(row=0, column=0, pady=10, sticky="e")
        
        self.username_entry = tk.Entry(
            form_frame,
            font=("Segoe UI", 12),
            width=30,
            bg=self.colors['entry_bg']
        )
        self.username_entry.grid(row=0, column=1, pady=10, padx=(10, 0))
        
        tk.Label(
            form_frame,
            text="Password:",
            font=("Segoe UI", 12),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).grid(row=1, column=0, pady=10, sticky="e")
        
        self.password_entry = tk.Entry(
            form_frame,
            font=("Segoe UI", 12),
            width=30,
            show="*",
            bg=self.colors['entry_bg']
        )
        self.password_entry.grid(row=1, column=1, pady=10, padx=(10, 0))
        
        # Login button
        login_btn = tk.Button(
            form_frame,
            text="Login",
            command=self.login,
            font=("Segoe UI", 12, "bold"),
            bg=self.colors['button'],
            fg=self.colors['text'],
            padx=30,
            pady=10,
            relief="raised",
            cursor="hand2"
        )
        login_btn.grid(row=2, column=0, columnspan=2, pady=30)
        
        # Default credentials label
        cred_label = tk.Label(
            login_frame,
            #text="Default: admin / CHANGE_ME",
            font=("Segoe UI", 10, "italic"),
            bg=self.colors['bg'],
            fg="#666666"
        )
        cred_label.pack(pady=(20, 0))
        
        # Database connection status
        conn_status = "Connected" if self.conn else "Disconnected"
        status_label = tk.Label(
            login_frame,
            text=f"Database: {conn_status}",
            font=("Segoe UI", 10),
            bg=self.colors['bg'],
            fg="green" if self.conn else "red"
        )
        status_label.pack(pady=(10, 0))
        
        self.username_entry.focus()
        
    def login(self):
        """Handle user login"""
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showwarning("Input Error", "Please enter username and password")
            return
        
        try:
            # Call stored procedure
            self.cursor.execute("EXEC sp_login_user ?", (username,))
            user_data = self.cursor.fetchone()
            
            if user_data:
                user_id, db_username, stored_hash, salt, status = user_data
                
                # Simple password verification
                if status != 'Active':
                    messagebox.showerror("Login Failed", "Account is not active")
                    return
                
                # For demo - simple check
                if password == "CHANGE_ME" or self.verify_password(password, stored_hash, salt):
                    self.current_user = {
                        'id': user_id,
                        'username': db_username
                    }
                    self.load_user_roles(user_id)
                    self.update_menu()
                    self.show_dashboard()
                    self.load_upcoming_events()
                else:
                    messagebox.showerror("Login Failed", "Invalid password")
            else:
                messagebox.showerror("Login Failed", "User not found")
                
        except pyodbc.ProgrammingError as e:
            messagebox.showerror("Database Error", f"Stored procedure not found. Please run SQL scripts first.\n\nError: {str(e)}")
        except Exception as e:
            messagebox.showerror("Login Error", str(e))
    
    def verify_password(self, password, stored_hash, salt):
        """Verify password hash (simplified for demo)"""
        return True
    
    def load_user_roles(self, user_id):
        """Load roles for the current user"""
        try:
            self.cursor.execute("""
                SELECT r.role_name 
                FROM sec.user_role ur
                JOIN sec.role r ON ur.role_id = r.role_id
                WHERE ur.user_id = ?
            """, (user_id,))
            
            self.user_roles = [row[0] for row in self.cursor.fetchall()]
            
        except Exception as e:
            print(f"Error loading roles: {e}")
            self.user_roles = []
    
    def update_menu(self):
        """Update sidebar menu based on user roles"""
        # Clear existing menu
        for widget in self.menu_frame.winfo_children():
            widget.destroy()
        
        # Update user label
        self.user_label.config(text=f"User: {self.current_user['username']}")
        
        # Common menu items for all roles
        menu_items = [
            ("📊 Dashboard", self.show_dashboard),
            ("📅 Create Booking", self.show_create_booking),
            ("👥 Clients", self.show_clients),
            ("🏢 Venues", self.show_venues),
            ("🎪 Event Types", self.show_event_types),
            ("👨‍💼 Employees", self.show_employees),
            ("🛠️ Services", self.show_services),
            ("🏪 Vendors", self.show_vendors),
            ("📋 Assign Employees", self.show_assign_employees),
            ("📊 Reports", self.show_reports)
        ]
        
        
        # Logout button
        menu_items.append(("🚪 Logout", self.logout))
        
        # Create menu buttons
        for i, (text, command) in enumerate(menu_items):
            btn = tk.Button(
                self.menu_frame,
                text=text,
                command=command,
                font=("Segoe UI", 11),
                bg=self.colors['sidebar'],
                fg=self.colors['text'],
                anchor="w",
                padx=20,
                pady=12,
                relief="flat",
                cursor="hand2"
            )
            btn.pack(fill="x", pady=2)
            
            # Add hover effect
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=self.colors['button_hover']))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=self.colors['sidebar']))
    
    
    def show_dashboard(self):
        """Show dashboard"""
        self.clear_content()
        self.header_title.config(text="Dashboard")
        
        # Dashboard title
        title = tk.Label(
            self.content_frame,
            text="Dashboard Overview",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        title.pack(anchor="w", pady=(0, 20))
        
        # Stats frame
        stats_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        stats_frame.pack(fill="x", pady=10)
        
        try:
            # Get booking stats using views
            self.cursor.execute("SELECT COUNT(*) FROM vw_booking_summary WHERE is_cancelled = 0")
            total_bookings = self.cursor.fetchone()[0]
            
            self.cursor.execute("SELECT COUNT(DISTINCT client_id) FROM vw_client_booking_history")
            total_clients = self.cursor.fetchone()[0]
            
            self.cursor.execute("SELECT COUNT(*) FROM employee WHERE status = 'Active'")
            active_employees = self.cursor.fetchone()[0]
            
            self.cursor.execute("SELECT COUNT(DISTINCT event_name) FROM vw_revenue_per_event")
            active_events = self.cursor.fetchone()[0]
            
            # Create stat cards - Revenue only for Admin
            if 'Admin' in self.user_roles:
                self.cursor.execute("SELECT SUM(total_revenue) FROM vw_revenue_per_event")
                total_revenue = self.cursor.fetchone()[0] or 0
                
                stats = [
                    ("Total Bookings", total_bookings, "#DDA0DD"),
                    ("Total Clients", total_clients, "#98FB98"),
                    ("Active Employees", active_employees, "#FFDAB9"),
                    ("Total Revenue", f"${total_revenue:,.2f}", "#E6E6FA")
                ]
            else:
                stats = [
                    ("Total Bookings", total_bookings, "#DDA0DD"),
                    ("Total Clients", total_clients, "#98FB98"),
                    ("Active Employees", active_employees, "#FFDAB9"),
                    ("Event Types", active_events, "#E6E6FA")
                ]
            
            for i, (label, value, color) in enumerate(stats):
                card = tk.Frame(
                    stats_frame,
                    bg=color,
                    width=200,
                    height=120,
                    relief="raised",
                    borderwidth=2
                )
                card.grid(row=0, column=i, padx=10, pady=10)
                card.grid_propagate(False)
                
                tk.Label(
                    card,
                    text=label,
                    font=("Segoe UI", 12),
                    bg=color,
                    fg=self.colors['text']
                ).pack(pady=(20, 5))
                
                tk.Label(
                    card,
                    text=str(value),
                    font=("Segoe UI", 18, "bold"),
                    bg=color,
                    fg=self.colors['text']
                ).pack()
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load dashboard stats: {str(e)}")

        self.upcoming_events_btn = tk.Button(
            self.content_frame,
            text="Upcoming Events 🔔",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['accent2'],
            fg=self.colors['text'],
            command=self.show_upcoming_events_panel  # triggers panel
        )
        self.upcoming_events_btn.place(relx=0.85, rely=0.02, anchor="ne")  # adjust position

        
        # Recent bookings using view
        bookings_label = tk.Label(
            self.content_frame,
            text="Recent Bookings",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        bookings_label.pack(anchor="w", pady=(30, 10))
        
        
        # Create treeview for bookings
        columns = ("ID", "Client", "Event", "Venue", "Date", "Time", "Status", "Cost")
        tree_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        tree_frame.pack(fill="both", expand=True)
        
        self.dashboard_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=8
        )


        update_btn = tk.Button(
            tree_frame,
            text="Mark Payment Complete",
            command=self.update_selected_payment_dashboard,
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['accent'],
            fg=self.colors['text'],
            padx=20,
            pady=5
        )
        update_btn.pack(pady=10)


        # Configure scrollbar
        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.dashboard_tree.yview)
        self.dashboard_tree.configure(yscrollcommand=tree_scroll.set)
        
        # Configure style
        style = ttk.Style()
        style.configure("Treeview", background=self.colors['tree_bg'])
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        
        col_widths = [50, 120, 100, 120, 100, 80, 80, 80]
        for col, width in zip(columns, col_widths):
            self.dashboard_tree.heading(col, text=col)
            self.dashboard_tree.column(col, width=width)
        
        self.dashboard_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")
        
        # Load recent bookings using view
        try:
            self.cursor.execute("""
                SELECT TOP 10
                    booking_id, client_name, event_name, venue_name, booking_datetime, payment_status, total_cost
                FROM vw_booking_summary
                WHERE is_cancelled = 0
                ORDER BY booking_datetime DESC
            """)

            for row in self.cursor.fetchall():
                # row: booking_id, client_name, event_name, venue_name, booking_datetime, payment_status, total_cost
                booking_id, client_name, event_name, venue_name, booking_dt, payment_status, total_cost = row
                date_str = self._format_date(booking_dt)
                time_str = self._format_time(booking_dt)
                cost_str = self._format_currency(total_cost)
                self.dashboard_tree.insert("", "end", values=(booking_id, client_name, event_name, venue_name, date_str, time_str, payment_status, cost_str))
                
        except Exception as e:
            print(f"Error loading bookings: {e}")



# Add this as a normal method in your class, NOT inside show_dashboard
    def update_selected_payment_dashboard(self):
        """Update payment status of selected booking in dashboard using SP"""
        tree = self.dashboard_tree
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("Select", "Please select a booking first")
            return

        item = tree.item(selection[0])
        booking_id = item['values'][0]
        payment_status = item['values'][6]  # Ensure this matches Payment Status column

        if str(payment_status).lower() == "complete":
            messagebox.showinfo("Info", "Payment already complete")
            return

        confirm = messagebox.askyesno("Confirm", "Update payment status to Complete?")
        if not confirm:
            return

        try:
            self.cursor.execute("EXEC usp_update_payment_status ?", booking_id)
            self.conn.commit()
            messagebox.showinfo("Success", "Payment status updated ✅")

            # Refresh the dashboard Treeview
            for row in tree.get_children():
                tree.delete(row)

            # Re-fetch latest data
            self.cursor.execute("""
                SELECT TOP 10
                    booking_id, client_name, event_name, venue_name, booking_datetime, payment_status, total_cost
                FROM vw_booking_summary
                WHERE is_cancelled = 0
                ORDER BY booking_datetime DESC
            """)
            for row in self.cursor.fetchall():
                booking_id, client_name, event_name, venue_name, booking_dt, payment_status, total_cost = row
                date_str = self._format_date(booking_dt)
                time_str = self._format_time(booking_dt)
                cost_str = self._format_currency(total_cost)
                tree.insert("", "end", values=(booking_id, client_name, event_name, venue_name, date_str, time_str, payment_status, cost_str))

        except Exception as e:
            messagebox.showerror("Error", f"Failed to update payment: {str(e)}")


    def load_upcoming_events(self):
        """Fetch upcoming events using stored procedure and populate panel"""
        if not hasattr(self, 'dashboard_notification_text'):
            return  # safety check

        try:
            self.cursor.execute("EXEC usp_upcoming_events")
                
            # Fetch the first result set
            events = self.cursor.fetchall()

            # Clear the text widget
            self.dashboard_notification_text.config(state='normal')
            self.dashboard_notification_text.delete("1.0", tk.END)

            if not events:
                self.dashboard_notification_text.insert(tk.END, "No upcoming events.\n")
            else:
                for row in events:
                # Adjust according to your SP output: event_name, client_name, event_date
                    event_name, client_name, event_date = row
                    self.dashboard_notification_text.insert(
                        tk.END,
                    f"{event_date} - {event_name} ({client_name})\n"
                    )

                self.dashboard_notification_text.config(state='disabled')

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load upcoming events: {str(e)}")


    def show_upcoming_events_panel(self):
        """Show upcoming events panel on top-right of dashboard with close button"""
        # Remove old panel if exists
        if hasattr(self, 'dashboard_notification_frame') and self.dashboard_notification_frame:
            self.dashboard_notification_frame.destroy()

        # Panel frame
        self.dashboard_notification_frame = tk.Frame(
            self.content_frame,
            bg=self.colors['accent'],
            relief="groove",
            borderwidth=2
        )
        self.dashboard_notification_frame.place(relx=0.75, rely=0.08,relwidth=0.30, anchor="ne")

        # Top frame for title + close button
        top_frame = tk.Frame(self.dashboard_notification_frame, bg=self.colors['accent'])
        top_frame.pack(fill="x", pady=(5,0), padx=5)

        # Title
        tk.Label(
            top_frame,
            text="🔔 Upcoming Events",
            font=("Segoe UI", 12, "bold"),
            bg=self.colors['accent'],
            fg=self.colors['text']
        ).pack(side="left", anchor="w")

        # Close button
        close_btn = tk.Button(
            top_frame,
            text="✖",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors['accent'],
            fg="red",
            bd=0,
            command=self.dashboard_notification_frame.destroy
        )
        close_btn.pack(side="right")

        # ScrolledText to list events
        self.dashboard_notification_text = scrolledtext.ScrolledText(
            self.dashboard_notification_frame,
            height=8,
            font=("Segoe UI", 9),
            bg=self.colors['listbox_bg'],
            relief="flat",
            width=30
        )
        self.dashboard_notification_text.pack(fill="both", expand=True, padx=10, pady=(5, 10))
        self.dashboard_notification_text.config(state='disabled')

        # Populate from stored procedure
        self.load_upcoming_events()

    
    def show_create_booking(self):
        """Show create booking form with proper layout"""
        self.clear_content()
        self.header_title.config(text="Create New Booking")
        
        # Main container
        main_container = tk.Frame(self.content_frame, bg=self.colors['bg'])
        main_container.pack(fill="both", expand=True)
        
        # Create canvas and scrollbar
        canvas = tk.Canvas(main_container, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=(0, 10))
        scrollbar.pack(side="right", fill="y")
        
        # Form container
        form_container = tk.Frame(scrollable_frame, bg=self.colors['bg'])
        form_container.pack(fill="x", padx=20, pady=10)
        
        # Client Information
        client_frame = tk.LabelFrame(
            form_container,
            text="Client Information",
            font=("Segoe UI", 12, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text'],
            padx=20,
            pady=20
        )
        client_frame.pack(fill="x", pady=10)
        
        # Client Name
        tk.Label(
            client_frame,
            text="Client Name:",
            font=("Segoe UI", 11),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).grid(row=0, column=0, pady=10, sticky="e")
        
        self.client_name = tk.Entry(
            client_frame,
            font=("Segoe UI", 11),
            width=40,
            bg=self.colors['entry_bg']
        )
        self.client_name.grid(row=0, column=1, pady=10, padx=(10, 0), columnspan=2)
        
        # Contact
        tk.Label(
            client_frame,
            text="Contact:",
            font=("Segoe UI", 11),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).grid(row=1, column=0, pady=10, sticky="e")
        
        self.client_contact = tk.Entry(
            client_frame,
            font=("Segoe UI", 11),
            width=40,
            bg=self.colors['entry_bg']
        )
        self.client_contact.grid(row=1, column=1, pady=10, padx=(10, 0), columnspan=2)
        
        # Email
        tk.Label(
            client_frame,
            text="Email:",
            font=("Segoe UI", 11),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).grid(row=2, column=0, pady=10, sticky="e")
        
        self.client_email = tk.Entry(
            client_frame,
            font=("Segoe UI", 11),
            width=40,
            bg=self.colors['entry_bg']
        )
        self.client_email.grid(row=2, column=1, pady=10, padx=(10, 0), columnspan=2)
        
        # Event Details
        event_frame = tk.LabelFrame(
            form_container,
            text="Event Details",
            font=("Segoe UI", 12, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text'],
            padx=20,
            pady=20
        )
        event_frame.pack(fill="x", pady=10)
        
        # Event Type (Dropdown)
        tk.Label(
            event_frame,
            text="Event Type:",
            font=("Segoe UI", 11),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).grid(row=0, column=0, pady=10, sticky="e")
        
        self.event_type_var = tk.StringVar()
        self.event_type_combo = ttk.Combobox(
            event_frame,
            textvariable=self.event_type_var,
            font=("Segoe UI", 11),
            width=37,
            state="readonly"
        )
        self.event_type_combo.grid(row=0, column=1, pady=10, padx=(10, 0))
        
        # Venue (Dropdown)
        tk.Label(
            event_frame,
            text="Venue:",
            font=("Segoe UI", 11),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).grid(row=1, column=0, pady=10, sticky="e")
        
        self.venue_var = tk.StringVar()
        self.venue_combo = ttk.Combobox(
            event_frame,
            textvariable=self.venue_var,
            font=("Segoe UI", 11),
            width=37,
            state="readonly"
        )
        self.venue_combo.grid(row=1, column=1, pady=10, padx=(10, 0))
        
        # Date
        tk.Label(
            event_frame,
            text="Date (YYYY-MM-DD):",
            font=("Segoe UI", 11),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).grid(row=2, column=0, pady=10, sticky="e")
        
        self.event_date = tk.Entry(
            event_frame,
            font=("Segoe UI", 11),
            width=37,
            bg=self.colors['entry_bg']
        )
        self.event_date.grid(row=2, column=1, pady=10, padx=(10, 0))
        self.event_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # Time
        tk.Label(
            event_frame,
            text="Time (HH:MM):",
            font=("Segoe UI", 11),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).grid(row=3, column=0, pady=10, sticky="e")
        
        self.event_time = tk.Entry(
            event_frame,
            font=("Segoe UI", 11),
            width=37,
            bg=self.colors['entry_bg']
        )
        self.event_time.grid(row=3, column=1, pady=10, padx=(10, 0))
        self.event_time.insert(0, "19:00")
        
        # Check Availability Button
        check_btn = tk.Button(
            event_frame,
            text="Check Availability",
            command=self.check_availability,
            font=("Segoe UI", 10, "bold"),
            bg=self.colors['accent'],
            fg=self.colors['text'],
            padx=20
        )
        check_btn.grid(row=4, column=0, columnspan=2, pady=20)
        
        # Availability result label
        self.availability_label = tk.Label(
            event_frame,
            text="",
            font=("Segoe UI", 11),
            bg=self.colors['bg'],
            fg="red"
        )
        self.availability_label.grid(row=5, column=0, columnspan=2, pady=5)
        
        # Services
        services_frame = tk.LabelFrame(
            form_container,
            text="Services",
            font=("Segoe UI", 12, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text'],
            padx=20,
            pady=20
        )
        services_frame.pack(fill="x", pady=10)


        # Configure grid weights to make columns and rows expand properly
        services_frame.grid_columnconfigure(0, weight=1)
        services_frame.grid_columnconfigure(1, weight=2)
        services_frame.grid_columnconfigure(2, weight=1)
        services_frame.grid_columnconfigure(3, weight=1)
        services_frame.grid_columnconfigure(4, weight=1)

        services_frame.grid_rowconfigure(1, weight=1)

                
        # Service dropdown (only service names)
        tk.Label(
            services_frame,
            text="Select Service:",
            font=("Segoe UI", 11),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).grid(row=0, column=0, padx=(0, 10), pady=5)
        
        self.service_var = tk.StringVar()
        self.service_combo = ttk.Combobox(
            services_frame,
            textvariable=self.service_var,
            font=("Segoe UI", 11),
            width=25,
            state="readonly"
        )
        self.service_combo.grid(row=0, column=1, padx=(0, 10))
        
        # Quantity
        tk.Label(
            services_frame,
            text="Quantity:",
            font=("Segoe UI", 11),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).grid(row=0, column=2, padx=(10, 5))
        
        self.service_qty = tk.Spinbox(
            services_frame,
            from_=1,
            to=100,
            font=("Segoe UI", 11),
            width=10,
            bg=self.colors['entry_bg']
        )
        self.service_qty.grid(row=0, column=3)
        
        # Add service button
        add_service_btn = tk.Button(
            services_frame,
            text="Add Service",
            command=self.add_service_to_list,
            font=("Segoe UI", 10),
            bg=self.colors['button'],
            fg=self.colors['text'],
            padx=10
        )
        add_service_btn.grid(row=0, column=4, padx=(10, 0))
        
        # Services list frame with scrollbar
        list_frame = tk.Frame(services_frame, bg=self.colors['bg'])
        list_frame.grid(row=1, column=0, columnspan=5, pady=10, sticky="nsew")
        services_frame.grid_columnconfigure(0, weight=1)
        services_frame.grid_columnconfigure(1, weight=2)
        services_frame.grid_columnconfigure(2, weight=1)
        services_frame.grid_columnconfigure(3, weight=1)
        services_frame.grid_columnconfigure(4, weight=1)
        services_frame.grid_rowconfigure(1, weight=1)

        
        self.services_listbox = tk.Listbox(
        list_frame,
        height=8,  # increased height
        font=("Segoe UI", 10),
        bg=self.colors['listbox_bg']
    )

        self.services_listbox.pack(side="left", fill="both", expand=True)
        
        list_scrollbar = tk.Scrollbar(list_frame, orient="vertical")
        list_scrollbar.pack(side="right", fill="y")
        
        self.services_listbox.config(yscrollcommand=list_scrollbar.set)
        list_scrollbar.config(command=self.services_listbox.yview)
        
        # Remove service button
        remove_service_btn = tk.Button(
            services_frame,
            text="Remove Selected",
            command=self.remove_selected_service,
            font=("Segoe UI", 10),
            bg=self.colors['button'],
            fg=self.colors['text']
        )
        remove_service_btn.grid(row=2, column=0, pady=5)
        
        # Total cost label
        self.total_cost_label = tk.Label(
            services_frame,
            text="Total Cost: $0.00",
            font=("Segoe UI", 12, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        self.total_cost_label.grid(row=2, column=3, columnspan=2, pady=5)
        
        # Store selected services
        self.selected_services = []
        self.total_cost = 0.0
        
        # Load dropdown data
        self.load_booking_dropdowns()
        
        # Action buttons frame (fixed at bottom)
        action_frame = tk.Frame(main_container, bg=self.colors['bg'])
        action_frame.pack(fill="x", pady=10)

        clear_btn = tk.Button(
            action_frame,
            text="Clear Form",
            command=self.clear_booking_form,
            font=("Segoe UI", 12),
            bg="#FFB6C1",
            fg=self.colors['text'],
            padx=30,
            pady=10
        )
        clear_btn.pack(side="left", padx=10)

        confirm_btn = tk.Button(
            action_frame,
            text="Confirm Booking",
            command=self.confirm_booking,
            font=("Segoe UI", 14, "bold"),
            bg=self.colors['accent2'],
            fg=self.colors['text'],
            padx=40,
            pady=15
        )
        confirm_btn.pack(side="right", padx=10)

        
        # Force canvas update to show all content
        canvas.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))
    
    def clear_booking_form(self):
        """Clear the booking form"""
        self.client_name.delete(0, 'end')
        self.client_contact.delete(0, 'end')
        self.client_email.delete(0, 'end')
        self.services_listbox.delete(0, 'end')
        self.selected_services = []
        self.total_cost = 0.0
        self.total_cost_label.config(text="Total Cost: $0.00")
        self.availability_label.config(text="")
        
        # Reset dropdowns
        if hasattr(self, 'event_type_combo') and self.event_type_combo['values']:
            self.event_type_combo.current(0)
        if hasattr(self, 'venue_combo') and self.venue_combo['values']:
            self.venue_combo.current(0)
        if hasattr(self, 'service_combo') and self.service_combo['values']:
            self.service_combo.current(0)
        
        messagebox.showinfo("Form Cleared", "Booking form has been cleared.")
    
    def confirm_booking(self):
        """Confirm and create booking"""
        # Validate inputs
        required_fields = [
            self.client_name.get(),
            self.client_contact.get(),
            self.client_email.get(),
            self.event_type_var.get(),
            self.venue_var.get(),
            self.event_date.get(),
            self.event_time.get()
        ]
        
        if not all(required_fields):
            messagebox.showwarning("Input Error", "Please fill all required fields")
            return
        
        # Ask for confirmation
        response = messagebox.askyesno("Confirm Booking", 
            "Are you sure you want to create this booking?\n\n"
            f"Client: {self.client_name.get()}\n"
            f"Event: {self.event_type_var.get()}\n"
            f"Venue: {self.venue_var.get()}\n"
            f"Date: {self.event_date.get()} {self.event_time.get()}\n"
            f"Total Cost: ${self.total_cost:.2f}")
        
        if response:
            self.create_booking()
    
    def load_booking_dropdowns(self):
        """Load data for dropdowns in booking form"""
        try:
            # Load event types
            self.cursor.execute("SELECT event_name FROM event_type")
            event_types = [row[0] for row in self.cursor.fetchall()]
            self.event_type_combo['values'] = event_types
            if event_types:
                self.event_type_combo.current(0)
            
            # Load venues
            self.cursor.execute("SELECT name FROM venue WHERE is_active = 1")
            venues = [row[0] for row in self.cursor.fetchall()]
            self.venue_combo['values'] = venues
            if venues:
                self.venue_combo.current(0)
            
            # Load services (only service names)
            self.cursor.execute("SELECT DISTINCT service_name FROM service ORDER BY service_name")
            services = [row[0] for row in self.cursor.fetchall()]
            self.service_combo['values'] = services
            if services:
                self.service_combo.current(0)
            
            # Store service costs for calculation
            self.cursor.execute("SELECT service_name, cost FROM service")
            self.service_costs = {row[0]: float(row[1]) for row in self.cursor.fetchall()}
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load dropdown data: {str(e)}")
    
    def check_availability(self):
        """Check venue availability using stored procedure"""
        venue_name = self.venue_var.get()
        date_str = self.event_date.get()
        time_str = self.event_time.get()
        
        if not venue_name or not date_str or not time_str:
            messagebox.showwarning("Input Error", "Please select venue, date, and time")
            return
        
        try:
            # Get venue ID
            self.cursor.execute("SELECT venue_id FROM venue WHERE name = ?", (venue_name,))
            result = self.cursor.fetchone()
            if not result:
                self.availability_label.config(text="Venue not found", fg="red")
                return

            venue_id = result[0]

            # Parse date/time into a datetime object
            try:
                booking_dt = self._parse_datetime(date_str, time_str)
            except ValueError as ve:
                messagebox.showwarning("Input Error", str(ve))
                return

            # Call stored procedure
            self.cursor.execute("EXEC usp_check_availability ?, ?", (venue_id, booking_dt))
            result = self.cursor.fetchone()

            if result and result[0] == 1:
                self.availability_label.config(text="✅ Venue is available", fg="green")
            else:
                self.availability_label.config(text="❌ Venue is not available", fg="red")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to check availability: {str(e)}")

    def add_service_to_list(self):
        """Add selected service to list"""
        service_name = self.service_var.get()
        quantity = self.service_qty.get()
        
        if not service_name:
            messagebox.showwarning("Input Error", "Please select a service")
            return
        
        if not quantity.isdigit():
            messagebox.showwarning("Input Error", "Please enter valid quantity")
            return
        
        quantity = int(quantity)
        if quantity <= 0:
            messagebox.showwarning("Input Error", "Quantity must be greater than 0")
            return
        
        # Get service cost
        cost = self.service_costs.get(service_name, 0)
        total = cost * quantity
        
        # Add to listbox
        item_text = f"{service_name} x{quantity} = ${total:.2f}"
        self.services_listbox.insert("end", item_text)
        
        # Store in list
        self.selected_services.append({
            'name': service_name,
            'cost': cost,
            'quantity': quantity,
            'total': total
        })
        
        # Update total cost
        self.total_cost += total
        self.total_cost_label.config(text=f"Total Cost: ${self.total_cost:.2f}")
    
    def remove_selected_service(self):
        """Remove the selected service from the current form"""
        selection = self.services_listbox.curselection()
        if not selection:
            messagebox.showinfo("Info", "Please select a service to remove")
            return

        index = selection[0]
        service = self.selected_services.pop(index)  # remove from list
        self.services_listbox.delete(index)         # remove from Listbox

        # Update total cost
        self.total_cost -= service['total']
        self.total_cost_label.config(text=f"Total Cost: ${self.total_cost:.2f}")


    
    def create_booking(self):
        """Create new booking using stored procedure"""
        try:
            # Parse date and time into datetime object
            booking_dt = self._parse_datetime(self.event_date.get(), self.event_time.get())

            # Call stored procedure usp_create_booking - pass datetime object instead of varchar
            self.cursor.execute("EXEC usp_create_booking ?, ?, ?, ?, ?, ?",
                              (self.client_name.get(),
                               self.client_contact.get(),
                               self.client_email.get(),
                               self.get_event_type_id(self.event_type_var.get()),
                               self.get_venue_id(self.venue_var.get()),
                               booking_dt))
            
            self.conn.commit()
        
            # 🔥 REQUIRED
            while self.cursor.nextset():
                pass

            
            # Get the new booking ID
            self.cursor.execute("SELECT MAX(booking_id) FROM booking")
            booking_id = self.cursor.fetchone()[0]
            
            # Add services if any using stored procedure
            for service in self.selected_services:
                service_id = self.get_service_id(service['name'])
                if service_id:
                    # ensure quantity is int
                    qty = int(service.get('quantity', 1))
                    self.cursor.execute("EXEC usp_add_service_to_booking ?, ?, ?",
                                      (booking_id, service_id, qty))
            
            self.conn.commit()
            
            # Update booking total cost
            self.cursor.execute("""
                UPDATE booking 
                SET total_cost = ?
                WHERE booking_id = ?
            """, (self.total_cost, booking_id))
            self.conn.commit()
            
            messagebox.showinfo("Success", 
                f"Booking created successfully!\n"
                f"Booking ID: {booking_id}\n"
                f"Total Cost: ${self.total_cost:.2f}")
            
            # Show booking summary
            self.show_booking_summary(booking_id)
            
            # Clear form
            self.clear_booking_form()
            
            # Refresh upcoming events
            self.load_upcoming_events()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create booking: {str(e)}")
    
    def show_booking_summary(self, booking_id):
        """Show booking summary using stored procedure"""
        try:
            # Call stored procedure usp_get_event_summary
            self.cursor.execute("EXEC usp_get_event_summary ?", (booking_id,))
            summary = self.cursor.fetchone()
            
            if summary:
                # Create summary window
                summary_window = tk.Toplevel(self.root)
                summary_window.title(f"Booking Summary - ID: {booking_id}")
                summary_window.geometry("600x400")
                summary_window.configure(bg=self.colors['bg'])
                
                # Title
                tk.Label(
                    summary_window,
                    text=f"📋 Booking Summary - ID: {booking_id}",
                    font=("Segoe UI", 16, "bold"),
                    bg=self.colors['bg'],
                    fg=self.colors['text']
                ).pack(pady=20)
                
                # Details frame
                details_frame = tk.Frame(summary_window, bg=self.colors['bg'])
                details_frame.pack(fill="both", expand=True, padx=40, pady=10)
                
                details = [
                    ("Booking ID:", summary[0]),
                    ("Date/Time:", summary[1].strftime("%Y-%m-%d %H:%M") if hasattr(summary[1], 'strftime') else str(summary[1])),
                    ("Client:", summary[2]),
                    ("Event Type:", summary[3]),
                    ("Venue:", summary[4]),
                    ("Total Cost:", f"${summary[5]:,.2f}"),
                    ("Payment Status:", summary[6]),
                    ("Cancelled:", "Yes" if summary[7] else "No")
                ]
                
                for i, (label, value) in enumerate(details):
                    tk.Label(
                        details_frame,
                        text=label,
                        font=("Segoe UI", 11, "bold"),
                        bg=self.colors['bg'],
                        fg=self.colors['text'],
                        anchor="e"
                    ).grid(row=i, column=0, padx=10, pady=5, sticky="e")
                    
                    tk.Label(
                        details_frame,
                        text=value,
                        font=("Segoe UI", 11),
                        bg=self.colors['bg'],
                        fg=self.colors['text'],
                        anchor="w"
                    ).grid(row=i, column=1, padx=10, pady=5, sticky="w")
                
                # Close button
                tk.Button(
                    summary_window,
                    text="Close",
                    command=summary_window.destroy,
                    font=("Segoe UI", 11),
                    bg=self.colors['button'],
                    fg=self.colors['text'],
                    padx=30,
                    pady=10
                ).pack(pady=20)
            else:
                messagebox.showinfo("No Data", f"No summary found for booking ID: {booking_id}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load booking summary: {str(e)}")
    
    def get_event_type_id(self, event_name):
        """Get event type ID from name"""
        self.cursor.execute("SELECT event_type_id FROM event_type WHERE event_name = ?", (event_name,))
        result = self.cursor.fetchone()
        return result[0] if result else None
    
    def get_venue_id(self, venue_name):
        """Get venue ID from name"""
        self.cursor.execute("SELECT venue_id FROM venue WHERE name = ?", (venue_name,))
        result = self.cursor.fetchone()
        return result[0] if result else None
    
    def get_service_id(self, service_name):
        """Get service ID from name"""
        self.cursor.execute("SELECT service_id FROM service WHERE service_name = ?", (service_name,))
        result = self.cursor.fetchone()
        return result[0] if result else None
    
    def show_clients(self):
        """Show clients management"""
        self.clear_content()
        self.header_title.config(text="Client Management")

        title = tk.Label( 
            self.content_frame,
            text="Client List",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        title.pack(anchor="w", pady=(0, 20))

        # Frame for refresh button
        control_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        control_frame.pack(fill="x", pady=10)

        refresh_btn = tk.Button(
            control_frame,
            text="Refresh",
            command=lambda: self.load_clients(""),
            font=("Segoe UI", 10),
            bg=self.colors['accent'],
            fg=self.colors['text']
        )
        refresh_btn.pack(side="left", padx=(10, 0))

        # Clients table
        columns = ("ID", "Name", "Contact", "Email", "Created")
        tree_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        tree_frame.pack(fill="both", expand=True, pady=10)

        self.clients_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=15
        )

        # Configure scrollbar
        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.clients_tree.yview)
        self.clients_tree.configure(yscrollcommand=tree_scroll.set)

        for col in columns:
            self.clients_tree.heading(col, text=col)
            self.clients_tree.column(col, width=120)

        self.clients_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")

        # Load all clients initially
        self.load_clients("")


    
    def load_clients(self, search_term=""):
        """Load clients into treeview"""
        for item in self.clients_tree.get_children():
            self.clients_tree.delete(item)
        
        try:
            if search_term:
                self.cursor.execute("""
                    SELECT client_id, name, contact, email, created_at
                    FROM client
                    WHERE name LIKE ? OR email LIKE ? OR contact LIKE ?
                    ORDER BY name
                """, (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"))
            else:
                self.cursor.execute("""
                    SELECT client_id, name, contact, email, created_at
                    FROM client
                    ORDER BY name
                """)

            for row in self.cursor.fetchall():
                # row: client_id, name, contact, email, created_at
                client_id, name, contact, email, created_at = row
                created_str = self._format_date(created_at)
                self.clients_tree.insert("", "end", values=(client_id, name, contact, email, created_str))
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load clients: {str(e)}")
    
    def show_client_bookings_dialog(self):
        """Show dialog to get client ID for bookings"""
        dialog = tk.Toplevel(self.root)
        dialog.title("View Client Bookings")
        dialog.geometry("300x150")
        dialog.configure(bg=self.colors['bg'])
        
        tk.Label(
            dialog,
            text="Enter Client ID:",
            font=("Segoe UI", 12),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).pack(pady=20)
        
        client_id_entry = tk.Entry(
            dialog,
            font=("Segoe UI", 12),
            width=20,
            bg=self.colors['entry_bg']
        )
        client_id_entry.pack(pady=10)
        
        def show_bookings():
            client_id = client_id_entry.get()
            if not client_id.isdigit():
                messagebox.showwarning("Input Error", "Please enter a valid Client ID")
                return
            
            dialog.destroy()
            self.show_client_bookings(int(client_id))
        
        tk.Button(
            dialog,
            text="Show Bookings",
            command=show_bookings,
            font=("Segoe UI", 10),
            bg=self.colors['accent'],
            fg=self.colors['text']
        ).pack(pady=10)
    
    def show_client_bookings(self, client_id):
        """Show client bookings using stored procedure"""
        try:
            # Call stored procedure usp_get_client_bookings
            self.cursor.execute("EXEC usp_get_client_bookings ?", (client_id,))
            bookings = self.cursor.fetchall()
            
            # Create window
            bookings_window = tk.Toplevel(self.root)
            bookings_window.title(f"Client {client_id} Bookings")
            bookings_window.geometry("800x500")
            bookings_window.configure(bg=self.colors['bg'])
            
            # Title
            tk.Label(
                bookings_window,
                text=f"📋 Bookings for Client ID: {client_id}",
                font=("Segoe UI", 16, "bold"),
                bg=self.colors['bg'],
                fg=self.colors['text']
            ).pack(pady=20)
            
            # Create treeview
            columns = ("Booking ID", "Date", "Event", "Venue", "Total Cost", "Payment Status")
            tree_frame = tk.Frame(bookings_window, bg=self.colors['bg'])
            tree_frame.pack(fill="both", expand=True, padx=20, pady=10)
            
            tree = ttk.Treeview(
                tree_frame,
                columns=columns,
                show="headings",
                height=15
            )
            
            # Configure scrollbar
            tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
            tree.configure(yscrollcommand=tree_scroll.set)
            
            col_widths = [80, 120, 120, 150, 100, 100]
            for col, width in zip(columns, col_widths):
                tree.heading(col, text=col)
                tree.column(col, width=width)
            
            tree.pack(side="left", fill="both", expand=True)
            tree_scroll.pack(side="right", fill="y")
            
            # Load data
            if bookings:
                for row in bookings:
                    tree.insert("", "end", values=row)
            else:
                tk.Label(
                    bookings_window,
                    text="No bookings found for this client",
                    font=("Segoe UI", 12),
                    bg=self.colors['bg'],
                    fg=self.colors['text']
                ).pack(pady=20)
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load client bookings: {str(e)}")
    

    def load_bookings(self):
        """Load all bookings using view"""
        try:
            self.cursor.execute("SELECT * FROM vw_all_bookings")
            results = self.cursor.fetchall()

            self.bookings_tree.delete(*self.bookings_tree.get_children())

            for row in results:
                self.bookings_tree.insert("", "end", values=row)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load all bookings: {str(e)}")

    def load_pending_payments(self):
        try:
            self.cursor.execute("EXEC usp_get_pending_payments")  # stored procedure
            results = self.cursor.fetchall()

            self.pending_tree.delete(*self.pending_tree.get_children())

            for row in results:
                self.pending_tree.insert("", "end", values=row)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load pending payments: {str(e)}")

    
    def show_venues(self):
        """Show venues list"""
        self.clear_content()
        self.header_title.config(text="Venue Management")

        # 🔹 BUTTONS FRAME (ADDED)
        btn_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        btn_frame.pack(fill="x", pady=(0, 10))

        tk.Button(
            btn_frame,
            text="Add Venue",
            command=self.show_add_venue,
            bg=self.colors['accent'],
            fg=self.colors['text'],
            font=("Segoe UI", 10)
        ).pack(side="left", padx=5)

        tk.Button(
            btn_frame,
            text="Update Venue",
            command=self.update_venue,
            bg=self.colors['button'],
            fg=self.colors['text'],
            font=("Segoe UI", 10)
        ).pack(side="left", padx=5)

        tk.Button(
            btn_frame,
            text="Delete Venue",
            command=self.delete_venue,
            bg="#ff6b6b",
            fg="white",
            font=("Segoe UI", 10)
        ).pack(side="left", padx=5)

        # 🔹 TITLE
        title = tk.Label(
            self.content_frame,
            text="Venues",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        title.pack(anchor="w", pady=(0, 20))

        # 🔹 TABLE FRAME
        columns = ("ID", "Name", "Location", "Capacity", "Price", "Active", "Created")
        tree_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        tree_frame.pack(fill="both", expand=True)

        self.venue_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=20
        )

        tree_scroll = ttk.Scrollbar(
            tree_frame,
            orient="vertical",
            command=self.venue_tree.yview
        )
        self.venue_tree.configure(yscrollcommand=tree_scroll.set)

        for col in columns:
            self.venue_tree.heading(col, text=col)
            self.venue_tree.column(col, width=100)

        self.venue_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")

        # 🔹 LOAD DATA
        try:
            self.cursor.execute("""
                SELECT venue_id, name, location, capacity, price, is_active, created_at
                FROM venue
                ORDER BY venue_id
            """)

            for row in self.cursor.fetchall():
                self.venue_tree.insert(
                    "",
                    "end",
                    values=(
                        row[0],
                        row[1],
                        row[2],
                        row[3],
                        self._format_currency(row[4]),
                        "Yes" if row[5] else "No",
                        self._format_date(row[6])
                    )
                )

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load venues: {str(e)}")


    def show_add_venue(self):
        """Open Add Venue popup"""
        win = tk.Toplevel(self.root)
        win.title("Add New Venue")
        win.geometry("400x400")
        win.grab_set()  # focus on popup

        labels = ["Name", "Location", "Capacity", "Price"]
        entries = []

        for label in labels:
            tk.Label(win, text=label).pack(pady=5)
            e = tk.Entry(win)
            e.pack()
            entries.append(e)

        is_active = tk.IntVar(value=1)
        tk.Checkbutton(win, text="Active", variable=is_active).pack(pady=10)

        def save():
            try:
                # validate
                name = entries[0].get().strip()
                location = entries[1].get().strip()
                capacity = int(entries[2].get())
                price = float(entries[3].get())
                active = is_active.get()

                # call generic insert SP
                columns = "name, location, capacity, price, is_active, created_at"
                values = f"'{name}', '{location}', {capacity}, {price}, {active}, GETDATE()"
                self.db_insert("venue", columns, values)

                messagebox.showinfo("Success", "Venue added successfully!")
                win.destroy()
                self.show_venues()  # refresh table

            except Exception as e:
                messagebox.showerror("Error", f"Failed to add venue: {str(e)}")

        tk.Button(win, text="Save", command=save).pack(pady=15)



    def update_venue(self):
        selected = self.venue_tree.focus()
        if not selected:
            messagebox.showwarning("Select", "Select a venue first")
            return

        values = self.venue_tree.item(selected)['values']
        venue_id = values[0]

        win = tk.Toplevel(self.root)
        win.title("Update Venue")
        win.geometry("400x400")
        win.grab_set()

        labels = ["Name", "Location", "Capacity", "Price"]
        entries = []

        for i, label in enumerate(labels):
            tk.Label(win, text=label).pack(pady=5)
            e = tk.Entry(win)
            e.insert(0, values[i+1])
            e.pack()
            entries.append(e)

        is_active = tk.IntVar(value=1 if values[5] == "Yes" else 0)
        tk.Checkbutton(win, text="Active", variable=is_active).pack(pady=10)

        def save():
            try:
                name = entries[0].get().strip()
                location = entries[1].get().strip()
                capacity = int(entries[2].get())
                price = float(entries[3].get())
                active = is_active.get()

                set_clause = (
                    f"name='{name}',"
                    f"location='{location}',"
                    f"capacity={capacity},"
                    f"price={price},"
                    f"is_active={active}"
                )
                where_clause = f"venue_id={venue_id}"

                self.db_update("venue", set_clause, where_clause)  # generic SP

                messagebox.showinfo("Updated", "Venue updated successfully!")
                win.destroy()
                self.show_venues()

            except Exception as e:
                messagebox.showerror("Error", f"Failed to update venue: {str(e)}")

        tk.Button(win, text="Update", command=save).pack(pady=15)


    def delete_venue(self):
        selected = self.venue_tree.focus()
        if not selected:
            messagebox.showwarning("Select", "Select a venue")
            return

        venue_id = self.venue_tree.item(selected)['values'][0]

        if not messagebox.askyesno("Confirm", "Delete this venue?"):
            return

        self.db_delete("venue", f"venue_id={venue_id}")
        messagebox.showinfo("Deleted", "Venue deleted")
        self.show_venues()

    
    def show_event_types(self):
        """Show event types list with Add button"""
        self.clear_content()
        self.header_title.config(text="Event Types")
        
        # Button frame
        btn_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        btn_frame.pack(fill="x", pady=10)

        tk.Button(
            btn_frame,
            text="Add Event Type",
            command=self.add_event_type,
            bg=self.colors['accent'],
            fg=self.colors['text']
        ).pack(side="left", padx=5)

        title = tk.Label(
            self.content_frame,
            text="Event Types",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        title.pack(anchor="w", pady=(0, 20))
        
        # Treeview
        columns = ("ID", "Event Name")
        tree_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        tree_frame.pack(fill="both", expand=True)
        
        self.event_type_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=20
        )
        
        # Scrollbar
        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.event_type_tree.yview)
        self.event_type_tree.configure(yscrollcommand=tree_scroll.set)
        
        for col in columns:
            self.event_type_tree.heading(col, text=col)
            self.event_type_tree.column(col, width=200)
        
        self.event_type_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")
        
        # Load data
        self.load_event_types()

    def load_event_types(self):
        """Load event types into treeview"""
        try:
            self.cursor.execute("SELECT event_type_id, event_name FROM event_type ORDER BY event_type_id")
            rows = self.cursor.fetchall()
            self.event_type_tree.delete(*self.event_type_tree.get_children())
            for row in rows:
                self.event_type_tree.insert("", "end", values=row)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load event types: {str(e)}")

    def add_event_type(self):
        """Add new event type via popup"""
        win = tk.Toplevel(self.root)
        win.title("Add Event Type")
        win.geometry("400x200")
        win.grab_set()

        tk.Label(win, text="Event Name:").pack(pady=10)
        name_entry = tk.Entry(win)
        name_entry.pack(pady=5)

        def save():
            name = name_entry.get().strip()
            if not name:
                messagebox.showwarning("Input Error", "Please enter an event name")
                return

            # Use generic insert procedure
            self.db_insert("event_type", "event_name", f"'{name}'")
            messagebox.showinfo("Success", "Event type added successfully")
            win.destroy()
            self.load_event_types()

        tk.Button(win, text="Save", command=save, bg=self.colors['accent'], fg=self.colors['text']).pack(pady=15)

        
    def show_employees(self):
        """Show employees list with Add/Remove functionality (No search)"""
        self.clear_content()
        self.header_title.config(text="Employee Management")
        
        # Top frame for controls
        top_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        top_frame.pack(fill="x", pady=(0, 20))
        
        title = tk.Label(
            top_frame,
            text="Employee Management",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        title.pack(anchor="w", side="left")
        
        # Add Employee button
        add_btn = tk.Button(
            top_frame,
            text="➕ Add Employee",
            command=self.show_add_employee_form,
            font=("Segoe UI", 11),
            bg=self.colors['accent'],
            fg=self.colors['text'],
            padx=15,
            pady=5
        )
        add_btn.pack(side="right", padx=5)
        
        # Remove Employee button
        remove_btn = tk.Button(
            top_frame,
            text="🗑️ Remove Employee",
            command=self.remove_employee,
            font=("Segoe UI", 11),
            bg="#FFB6C1",
            fg=self.colors['text'],
            padx=15,
            pady=5
        )
        remove_btn.pack(side="right", padx=5)
        
        # Create treeview for employees
        columns = ("ID", "Name", "Contact", "Salary", "Status", "Created")
        tree_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        tree_frame.pack(fill="both", expand=True)
        
        self.employees_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=20
        )
        
        # Configure scrollbar
        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.employees_tree.yview)
        self.employees_tree.configure(yscrollcommand=tree_scroll.set)
        
        col_widths = [50, 150, 100, 120, 80, 80]
        for col, width in zip(columns, col_widths):
            self.employees_tree.heading(col, text=col)
            self.employees_tree.column(col, width=width)
        
        self.employees_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")
        
        # Load employees
        self.load_employees("")

    
    def show_add_employee_form(self):
        """Show form to add new employee using generic SP"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New Employee")
        dialog.geometry("400x400")
        dialog.configure(bg=self.colors['bg'])

        tk.Label(
            dialog,
            text="Add New Employee",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).pack(pady=20)

        form_frame = tk.Frame(dialog, bg=self.colors['bg'])
        form_frame.pack(fill="both", expand=True, padx=40, pady=10)

        fields = ["Name", "Contact", "Salary", "Status"]
        entries = {}

        for i, field in enumerate(fields):
            tk.Label(form_frame, text=f"{field}:", font=("Segoe UI", 11), bg=self.colors['bg'], fg=self.colors['text']).grid(row=i, column=0, pady=10, sticky="e")
            if field == "Status":
                var = tk.StringVar(value="Active")
                combo = ttk.Combobox(form_frame, textvariable=var, values=["Active", "Inactive"], font=("Segoe UI", 11), width=28, state="readonly")
                combo.grid(row=i, column=1, pady=10, padx=(10,0))
                entries[field] = combo
            else:
                entry = tk.Entry(form_frame, font=("Segoe UI", 11), width=30, bg=self.colors['entry_bg'])
                entry.grid(row=i, column=1, pady=10, padx=(10,0))
                entries[field] = entry

        def submit():
            name = entries["Name"].get()
            contact = entries["Contact"].get()
            salary = entries["Salary"].get() or "0"
            status = entries["Status"].get()

            if not name:
                messagebox.showwarning("Input Error", "Name is required")
                return

            try:
                # Use generic insert SP
                self.cursor.execute("EXEC sp_insert_record ?, ?, ?", 
                                    "employee",
                                    "name, contact, salary, status",
                                    f"'{name}', '{contact}', {salary}, '{status}'")
                self.conn.commit()
                messagebox.showinfo("Success", "Employee added successfully!")
                dialog.destroy()
                self.load_employees("")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add employee: {str(e)}")

        tk.Button(dialog, text="Add Employee", command=submit, font=("Segoe UI", 11, "bold"), bg=self.colors['accent'], fg=self.colors['text'], padx=30, pady=10).pack(pady=20)

            
    def remove_employee(self):
        """Remove selected employee using generic SP"""
        selection = self.employees_tree.selection()
        if not selection:
            messagebox.showwarning("Selection Error", "Please select an employee to remove")
            return

        item = self.employees_tree.item(selection[0])
        employee_id = item['values'][0]
        employee_name = item['values'][1]

        response = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to remove employee:\n\nID: {employee_id}\nName: {employee_name}"
        )

        if response:
            try:
                # Use generic delete SP
                self.cursor.execute("EXEC sp_delete_record ?, ?", "employee", f"employee_id={employee_id}")
                self.conn.commit()
                messagebox.showinfo("Success", "Employee removed successfully!")
                self.load_employees("")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to remove employee: {str(e)}")

    
    def load_employees(self, search_term=""):
        """Load employees into treeview"""
        for item in self.employees_tree.get_children():
            self.employees_tree.delete(item)
        
        try:
            if search_term:
                self.cursor.execute("""
                    SELECT employee_id, name, contact, salary, status, created_at
                    FROM employee
                    WHERE name LIKE ? OR contact LIKE ?
                    ORDER BY name
                """, (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"))
            else:
                self.cursor.execute("""
                    SELECT employee_id, name, contact, salary, status, created_at
                    FROM employee
                    ORDER BY name
                """)

            for row in self.cursor.fetchall():
                employee_id, name, contact, salary, status, created_at = row
                salary_str = self._format_currency(salary) if salary is not None else ""
                created_str = self._format_date(created_at)
                self.employees_tree.insert("", "end", values=(employee_id, name, contact, salary_str, status, created_str))
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load employees: {str(e)}")
    
    def show_services(self):
        """Show services management with Add/Update/Delete buttons"""
        self.clear_content()
        self.header_title.config(text="Service Management")

        # --- Buttons Frame ---
        btn_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        btn_frame.pack(fill="x", pady=10)

        tk.Button(btn_frame, text="Add Service",
                command=self.add_service_form,
                bg=self.colors['accent']).pack(side="left", padx=5)

        tk.Button(btn_frame, text="Update Service",
                command=self.update_service,
                bg=self.colors['button']).pack(side="left", padx=5)

        tk.Button(btn_frame, text="Delete Service",
                command=self.delete_service,
                bg="#ff6b6b").pack(side="left", padx=5)

        # --- Title ---
        title = tk.Label(
            self.content_frame,
            text="Services",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        title.pack(anchor="w", pady=(0, 20))

        # --- Treeview ---
        columns = ("ID", "Service Name", "Cost", "Vendor", "Created")
        tree_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        tree_frame.pack(fill="both", expand=True)

        self.service_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=20)

        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.service_tree.yview)
        self.service_tree.configure(yscrollcommand=tree_scroll.set)

        for col in columns:
            self.service_tree.heading(col, text=col)
            self.service_tree.column(col, width=120)

        self.service_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")

        # --- Load Services ---
        try:
            self.cursor.execute("""
                SELECT s.service_id, s.service_name, s.cost, v.name, s.created_at
                FROM service s
                JOIN vendor v ON s.vendor_id = v.vendor_id
                ORDER BY s.service_name
            """)
            rows = self.cursor.fetchall()
            rows.sort(key=lambda x: int(x[0]))  # numeric sort

            for service_id, service_name, cost, vendor_name, created_at in rows:
                cost_str = self._format_currency(cost)
                created_str = self._format_date(created_at)
                self.service_tree.insert("", "end", values=(service_id, service_name, cost_str, vendor_name, created_str))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load services: {str(e)}")


    # -------------------------------
    # Add/Update/Delete implementations
    # -------------------------------

    def add_service_form(self):
        """Open form to add new service"""
        vendors = []
        try:
            self.cursor.execute("SELECT vendor_id, name FROM vendor")
            vendors = self.cursor.fetchall()
        except:
            pass

        win = tk.Toplevel(self.root)
        win.title("Add New Service")
        win.geometry("400x300")

        tk.Label(win, text="Service Name:").pack(pady=5)
        name_entry = tk.Entry(win)
        name_entry.pack()

        tk.Label(win, text="Cost:").pack(pady=5)
        cost_entry = tk.Entry(win)
        cost_entry.pack()

        tk.Label(win, text="Vendor:").pack(pady=5)
        vendor_var = tk.StringVar()
        vendor_combo = ttk.Combobox(win, textvariable=vendor_var, state="readonly")
        vendor_combo['values'] = [f"{v[0]} - {v[1]}" for v in vendors]
        if vendors:
            vendor_combo.current(0)
        vendor_combo.pack()

        def save():
            if not name_entry.get() or not cost_entry.get() or not vendor_var.get():
                messagebox.showwarning("Input Error", "Fill all fields")
                return
            vendor_id = vendor_var.get().split(" - ")[0]
            set_values = f"'{name_entry.get()}',{float(cost_entry.get())},{vendor_id}"
            self.db_insert("service", "service_name,cost,vendor_id", set_values)
            messagebox.showinfo("Success", "Service added successfully")
            win.destroy()
            self.show_services()

        tk.Button(win, text="Save", command=save, bg=self.colors['accent'], fg=self.colors['text']).pack(pady=15)


    def update_service(self):
        selected = self.service_tree.focus()
        if not selected:
            messagebox.showwarning("Select", "Select a service first")
            return

        values = self.service_tree.item(selected)['values']
        service_id = values[0]
        current_name = values[1]
        current_cost = float(values[2].replace('$',''))  # remove $ if formatted
        current_vendor = values[3]

        win = tk.Toplevel(self.root)
        win.title("Update Service")
        win.geometry("400x250")  # make window tall enough for all widgets
        win.grab_set()  # modal behavior

        # Service Name
        tk.Label(win, text="Service Name:").pack(pady=5)
        name_entry = tk.Entry(win)
        name_entry.insert(0, current_name)
        name_entry.pack(pady=5)

        # Cost
        tk.Label(win, text="Cost:").pack(pady=5)
        cost_entry = tk.Entry(win)
        cost_entry.insert(0, str(current_cost))
        cost_entry.pack(pady=5)

        # Save button
        def save():
            set_clause = f"service_name='{name_entry.get()}', cost={float(cost_entry.get())}"
            self.db_update("service", set_clause, f"service_id={service_id}")
            messagebox.showinfo("Success", "Service updated")
            win.destroy()
            self.show_services()  # reload services

        tk.Button(win, text="Save", command=save,
                bg=self.colors['accent'], fg=self.colors['text'], padx=20, pady=5).pack(pady=15)

    def delete_service(self):
        selected = self.service_tree.focus()
        if not selected:
            messagebox.showwarning("Select", "Select a service first")
            return
        values = self.service_tree.item(selected)['values']
        service_id = values[0]
        if messagebox.askyesno("Confirm", "Delete this service?"):
            self.db_delete("service", f"service_id={service_id}")
            messagebox.showinfo("Deleted", "Service deleted successfully")
            self.show_services()

    
    def show_vendors(self):
        """Show vendors list with Add/Update/Delete buttons"""
        self.clear_content()
        self.header_title.config(text="Vendor Management")
        
        # Buttons frame
        btn_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        btn_frame.pack(fill="x", pady=10)

        tk.Button(btn_frame, text="Add Vendor", command=self.add_vendor,
                bg=self.colors['accent'], fg=self.colors['text'], padx=10).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="Update Vendor", command=self.update_vendor,
                bg=self.colors['button'], fg=self.colors['text'], padx=10).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="Delete Vendor", command=self.delete_vendor,
                bg="#ff6b6b", fg=self.colors['text'], padx=10).pack(side="left", padx=5)
        
        # Title
        title = tk.Label(
            self.content_frame,
            text="Vendors",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        title.pack(anchor="w", pady=(0, 20))
        
        # Treeview
        columns = ("ID", "Name", "Contact", "Created")
        tree_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        tree_frame.pack(fill="both", expand=True)
        
        self.vendor_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=20)
        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.vendor_tree.yview)
        self.vendor_tree.configure(yscrollcommand=tree_scroll.set)
        
        for col in columns:
            self.vendor_tree.heading(col, text=col)
            self.vendor_tree.column(col, width=150)
        
        self.vendor_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")
        
        # Load data
        try:
            self.cursor.execute("SELECT vendor_id, name, contact, created_at FROM vendor ORDER BY name")
            rows = self.cursor.fetchall()
            rows.sort(key=lambda x: int(x[0]))
            for vendor_id, name, contact, created_at in rows:
                created_str = self._format_date(created_at)
                self.vendor_tree.insert("", "end", values=(vendor_id, name, contact, created_str))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load vendors: {str(e)}")


# --- Vendor CRUD functions ---

    def add_vendor(self):
        """Add new vendor via popup"""
        win = tk.Toplevel(self.root)
        win.title("Add Vendor")
        win.geometry("350x200")
        win.grab_set()

        tk.Label(win, text="Name:").pack(pady=5)
        name_entry = tk.Entry(win)
        name_entry.pack(pady=5)

        tk.Label(win, text="Contact:").pack(pady=5)
        contact_entry = tk.Entry(win)
        contact_entry.pack(pady=5)

        def save():
            name = name_entry.get()
            contact = contact_entry.get()
            if not name or not contact:
                messagebox.showwarning("Input Error", "Fill all fields")
                return
            self.db_insert("vendor", "name, contact", f"'{name}', '{contact}'")
            messagebox.showinfo("Success", "Vendor added successfully")
            win.destroy()
            self.show_vendors()

        tk.Button(win, text="Save", command=save, bg=self.colors['accent'], fg=self.colors['text']).pack(pady=15)


    def update_vendor(self):
        """Update selected vendor via popup"""
        selected = self.vendor_tree.focus()
        if not selected:
            messagebox.showwarning("Select", "Select a vendor first")
            return
        values = self.vendor_tree.item(selected)['values']
        vendor_id, name_val, contact_val = values[0], values[1], values[2]

        win = tk.Toplevel(self.root)
        win.title("Update Vendor")
        win.geometry("350x200")
        win.grab_set()

        tk.Label(win, text="Name:").pack(pady=5)
        name_entry = tk.Entry(win)
        name_entry.insert(0, name_val)
        name_entry.pack(pady=5)

        tk.Label(win, text="Contact:").pack(pady=5)
        contact_entry = tk.Entry(win)
        contact_entry.insert(0, contact_val)
        contact_entry.pack(pady=5)

        def save():
            set_clause = f"name='{name_entry.get()}', contact='{contact_entry.get()}'"
            self.db_update("vendor", set_clause, f"vendor_id={vendor_id}")
            messagebox.showinfo("Success", "Vendor updated successfully")
            win.destroy()
            self.show_vendors()

        tk.Button(win, text="Save", command=save, bg=self.colors['accent'], fg=self.colors['text']).pack(pady=15)


    def delete_vendor(self):
        """Delete selected vendor"""
        selected = self.vendor_tree.focus()
        if not selected:
            messagebox.showwarning("Select", "Select a vendor first")
            return
        values = self.vendor_tree.item(selected)['values']
        vendor_id = values[0]

        if messagebox.askyesno("Confirm", "Delete this vendor?"):
            self.db_delete("vendor", f"vendor_id={vendor_id}")
            messagebox.showinfo("Deleted", "Vendor deleted successfully")
            self.show_vendors()

    
    def show_assign_employees(self):
        """Show assign employees to events"""
        self.clear_content()
        self.header_title.config(text="Assign Employees to Events")
        
        title = tk.Label(
            self.content_frame,
            text="Assign Employee to Event",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        title.pack(anchor="w", pady=(0, 20))
        
        # Form frame
        form_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        form_frame.pack(fill="x", pady=20, padx=50)
        
        # Booking ID
        tk.Label(
            form_frame,
            text="Booking ID:",
            font=("Segoe UI", 12),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).grid(row=0, column=0, pady=10, sticky="e")
        
        self.assign_booking_id = tk.Entry(
            form_frame,
            font=("Segoe UI", 12),
            width=30,
            bg=self.colors['entry_bg']
        )
        self.assign_booking_id.grid(row=0, column=1, pady=10, padx=(10, 0))
        
        # Employee ID
        tk.Label(
            form_frame,
            text="Employee ID:",
            font=("Segoe UI", 12),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).grid(row=1, column=0, pady=10, sticky="e")
        
        self.assign_employee_id = tk.Entry(
            form_frame,
            font=("Segoe UI", 12),
            width=30,
            bg=self.colors['entry_bg']
        )
        self.assign_employee_id.grid(row=1, column=1, pady=10, padx=(10, 0))
        
        
        # Submit button
        submit_btn = tk.Button(
            form_frame,
            text="Assign Employee",
            command=self.assign_employee_to_event,
            font=("Segoe UI", 12, "bold"),
            bg=self.colors['accent'],
            fg=self.colors['text'],
            padx=30,
            pady=10
        )
        submit_btn.grid(row=3, column=0, columnspan=2, pady=30)
        
        # Show employee assignments view
        assignments_label = tk.Label(
            self.content_frame,
            text="Current Employee Assignments",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        assignments_label.pack(anchor="w", pady=(30, 10))
        
        # Create treeview for assignments
        columns = ("Assignment ID", "Booking ID", "Date", "Client", "Event", "Employee")
        tree_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        tree_frame.pack(fill="both", expand=True)
        
        tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=10
        )
        
        # Configure scrollbar
        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=tree_scroll.set)
        
        col_widths = [100, 80, 120, 120, 100, 120, 100]
        for col, width in zip(columns, col_widths):
            tree.heading(col, text=col)
            tree.column(col, width=width)
        
        tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")
        
        # Load assignments using view vw_event_assignments
        try:
            self.cursor.execute("""
                SELECT TOP 20
                    event_employee_id, booking_id, booking_datetime, client_name, event_name, employee_name
                FROM vw_event_assignments
                ORDER BY booking_datetime DESC
            """)

            for row in self.cursor.fetchall():
                event_employee_id, booking_id, booking_dt, client_name, event_name, employee_name = row
                booking_dt_str = self._format_date(booking_dt)
                tree.insert("", "end", values=(event_employee_id, booking_id, booking_dt_str, client_name, event_name, employee_name))
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load assignments: {str(e)}")
    
    def assign_employee_to_event(self):
        """Assign employee to event using stored procedure"""
        booking_id = self.assign_booking_id.get()
        employee_id = self.assign_employee_id.get()
        
        if not booking_id.isdigit() or not employee_id.isdigit():
            messagebox.showwarning("Input Error", "Please enter valid Booking ID and Employee ID")
            return
        
        try:
            # Call stored procedure usp_assign_employee_to_event
            self.cursor.execute("EXEC usp_assign_employee_to_event ?, ?", (int(booking_id), int(employee_id)))
            self.conn.commit()
            
            messagebox.showinfo("Success", "Employee assigned successfully!")
            
            # Clear form
            self.assign_booking_id.delete(0, 'end')
            self.assign_employee_id.delete(0, 'end')
            self.show_assign_employees()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to assign employee: {str(e)}")

    def show_reports(self):
        """Show reports dashboard"""
        self.clear_content()
        self.header_title.config(text="Reports")
        
        title = tk.Label(
            self.content_frame,
            text="Reports Dashboard",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['text']
        )
        title.pack(anchor="w", pady=(0, 20))
        
        # Reports frame
        reports_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        reports_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Create report buttons
        reports = [
            ("📊 Revenue per Event", self.show_revenue_report),
            ("👨‍💼 Employee Workload", self.show_employee_workload),
            ("🏪 Vendor Services", self.show_vendor_services_report),
            ("📋 Booking Summary", self.show_booking_summary_report),
            ("💰 Pending Payments", self.show_pending_payments_report),
            ("👥 Client Bookings", self.show_client_bookings_report)
        ]
        
        for i, (text, command) in enumerate(reports):
            btn = tk.Button(
                reports_frame,
                text=text,
                command=command,
                font=("Segoe UI", 11),
                bg=self.colors['button'],
                fg=self.colors['text'],
                width=25,
                height=3,
                wraplength=200
            )
            btn.grid(row=i//3, column=i%3, padx=10, pady=10)
    
    def show_revenue_report(self):
        """Show revenue per event report using stored procedure"""
        try:
            # Call stored procedure usp_get_revenue_per_event
            self.cursor.execute("EXEC usp_get_revenue_per_event")
            data = self.cursor.fetchall()
            
            # Create report window
            report_window = tk.Toplevel(self.root)
            report_window.title("Revenue per Event Report")
            report_window.geometry("600x400")
            report_window.configure(bg=self.colors['bg'])
            
            # Title
            tk.Label(
                report_window,
                text="📊 Revenue per Event",
                font=("Segoe UI", 16, "bold"),
                bg=self.colors['bg'],
                fg=self.colors['text']
            ).pack(pady=20)
            
            # Create treeview
            columns = ("Event Type", "Total Revenue")
            tree_frame = tk.Frame(report_window, bg=self.colors['bg'])
            tree_frame.pack(fill="both", expand=True, padx=20, pady=10)
            
            tree = ttk.Treeview(
                tree_frame,
                columns=columns,
                show="headings",
                height=15
            )
            
            # Configure scrollbar
            tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
            tree.configure(yscrollcommand=tree_scroll.set)
            
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=250)
            
            tree.pack(side="left", fill="both", expand=True)
            tree_scroll.pack(side="right", fill="y")
            
            # Load data
            total = 0
            for event_name, revenue in data:
                tree.insert("", "end", values=(event_name, f"${revenue:,.2f}"))
                total += revenue
            
            # Total label
            tk.Label(
                report_window,
                text=f"Total Revenue: ${total:,.2f}",
                font=("Segoe UI", 12, "bold"),
                bg=self.colors['bg'],
                fg=self.colors['text']
            ).pack(pady=10)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load revenue report: {str(e)}")
    
    def show_employee_workload(self):
        """Show employee workload using stored procedure"""
        try:
            # Call stored procedure usp_get_employee_workload
            self.cursor.execute("EXEC usp_get_employee_workload")
            data = self.cursor.fetchall()
            
            # Create report window
            report_window = tk.Toplevel(self.root)
            report_window.title("Employee Workload Report")
            report_window.geometry("600x400")
            report_window.configure(bg=self.colors['bg'])
            
            # Title
            tk.Label(
                report_window,
                text="👨‍💼 Employee Workload",
                font=("Segoe UI", 16, "bold"),
                bg=self.colors['bg'],
                fg=self.colors['text']
            ).pack(pady=20)
            
            # Create treeview
            columns = ("Employee ID", "Name", "Assignments")
            tree_frame = tk.Frame(report_window, bg=self.colors['bg'])
            tree_frame.pack(fill="both", expand=True, padx=20, pady=10)
            
            tree = ttk.Treeview(
                tree_frame,
                columns=columns,
                show="headings",
                height=15
            )
            
            # Configure scrollbar
            tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
            tree.configure(yscrollcommand=tree_scroll.set)
            
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=150)
            
            tree.pack(side="left", fill="both", expand=True)
            tree_scroll.pack(side="right", fill="y")
            
            # Load data
            for employee_id, name, assignments in data:
                tree.insert("", "end", values=(employee_id, name, assignments))
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load employee workload: {str(e)}")
    
    def show_vendor_services_report(self):
        """Show vendor services report using stored procedure"""
        # Create dialog to get vendor ID
        dialog = tk.Toplevel(self.root)
        dialog.title("Vendor Services Report")
        dialog.geometry("300x150")
        dialog.configure(bg=self.colors['bg'])
        
        tk.Label(
            dialog,
            text="Enter Vendor ID:",
            font=("Segoe UI", 12),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).pack(pady=20)
        
        vendor_id_entry = tk.Entry(
            dialog,
            font=("Segoe UI", 12),
            width=20,
            bg=self.colors['entry_bg']
        )
        vendor_id_entry.pack(pady=10)
        
        def show_report():
            vendor_id = vendor_id_entry.get()
            if not vendor_id.isdigit():
                messagebox.showwarning("Input Error", "Please enter a valid Vendor ID")
                return
            
            try:
                # Call stored procedure usp_get_vendor_services
                self.cursor.execute("EXEC usp_get_vendor_services ?", (int(vendor_id),))
                data = self.cursor.fetchall()
                
                dialog.destroy()
                
                # Create report window
                report_window = tk.Toplevel(self.root)
                report_window.title(f"Vendor {vendor_id} Services Report")
                report_window.geometry("600x400")
                report_window.configure(bg=self.colors['bg'])
                
                # Title
                tk.Label(
                    report_window,
                    text=f"🏪 Services for Vendor ID: {vendor_id}",
                    font=("Segoe UI", 16, "bold"),
                    bg=self.colors['bg'],
                    fg=self.colors['text']
                ).pack(pady=20)
                
                # Create treeview
                columns = ("Service ID", "Service Name", "Cost")
                tree_frame = tk.Frame(report_window, bg=self.colors['bg'])
                tree_frame.pack(fill="both", expand=True, padx=20, pady=10)
                
                tree = ttk.Treeview(
                    tree_frame,
                    columns=columns,
                    show="headings",
                    height=15
                )
                
                # Configure scrollbar
                tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
                tree.configure(yscrollcommand=tree_scroll.set)
                
                for col in columns:
                    tree.heading(col, text=col)
                    tree.column(col, width=150)
                
                tree.pack(side="left", fill="both", expand=True)
                tree_scroll.pack(side="right", fill="y")
                
                # Load data
                if data:
                    for row in data:
                        formatted_row = list(row)
                        if formatted_row[2] is not None:  # Cost field
                            formatted_row[2] = f"${formatted_row[2]:,.2f}"
                        tree.insert("", "end", values=formatted_row)
                else:
                    tk.Label(
                        report_window,
                        text=f"No services found for vendor ID: {vendor_id}",
                        font=("Segoe UI", 12),
                        bg=self.colors['bg'],
                        fg=self.colors['text']
                    ).pack(pady=20)
                    
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load vendor services: {str(e)}")
        
        tk.Button(
            dialog,
            text="Show Report",
            command=show_report,
            font=("Segoe UI", 10),
            bg=self.colors['accent'],
            fg=self.colors['text']
        ).pack(pady=10)
    
    def show_booking_summary_report(self):
        """Show booking summary report using stored procedure"""
        # Create dialog to get booking ID
        dialog = tk.Toplevel(self.root)
        dialog.title("Booking Summary Report")
        dialog.geometry("300x150")
        dialog.configure(bg=self.colors['bg'])
        
        tk.Label(
            dialog,
            text="Enter Booking ID:",
            font=("Segoe UI", 12),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).pack(pady=20)
        
        booking_id_entry = tk.Entry(
            dialog,
            font=("Segoe UI", 12),
            width=20,
            bg=self.colors['entry_bg']
        )
        booking_id_entry.pack(pady=10)
        
        def show_report():
            booking_id = booking_id_entry.get()
            if not booking_id.isdigit():
                messagebox.showwarning("Input Error", "Please enter a valid Booking ID")
                return
            
            dialog.destroy()
            self.show_booking_summary(int(booking_id))
        
        tk.Button(
            dialog,
            text="Show Report",
            command=show_report,
            font=("Segoe UI", 10),
            bg=self.colors['accent'],
            fg=self.colors['text']
        ).pack(pady=10)
    
    def show_pending_payments_report(self):
        """Show pending payments report"""
        # This is already shown in the Bookings tab, but we can show it separately too
        # self.show_bookings()
        # messagebox.showinfo("Info", "Pending payments are shown in the 'Bookings' section under 'Pending Payments' tab")
        self.show_pending_payments()

    def show_pending_payments(self):
        """Display pending payments screen"""
        self.clear_content()
        self.header_title.config(text="Pending Payments")

        # Table for pending payments
        columns = ("Booking ID", "Client", "Event", "Amount Due", "Due Date")
        tree_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        tree_frame.pack(fill="both", expand=True, pady=10)

        self.pending_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=15
        )

        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.pending_tree.yview)
        self.pending_tree.configure(yscrollcommand=tree_scroll.set)

        for col in columns:
            self.pending_tree.heading(col, text=col)
            self.pending_tree.column(col, width=120)

        self.pending_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")

        # Fetch pending payments from DB
        self.load_pending_payments()

    
    def show_client_bookings_report(self):
        """Show client bookings report"""
        self.show_client_bookings_dialog()
    

    def clear_content(self):
        """Clear content frame"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def logout(self):
        """Logout user"""
        self.current_user = None
        self.user_roles = []
        
        # Remove notification panel from sidebar
        if hasattr(self, 'sidebar_notification_frame') and self.sidebar_notification_frame:
            self.sidebar_notification_frame.destroy()
            self.sidebar_notification_frame = None
        
        self.clear_content()
        self.show_login()
        self.user_label.config(text="Not logged in")
        self.header_title.config(text="Event Management System")
        
        # Clear menu
        for widget in self.menu_frame.winfo_children():
            widget.destroy()

    def db_insert(self, table, columns, values):
        """
        Generic insert using sp_insert_record
        columns: "name, location, capacity"
        values: "'Hall A', 'Lahore', 500"
        """
        try:
            self.cursor.execute(
                "EXEC sp_insert_record ?, ?, ?",
                table, columns, values
            )
            self.conn.commit()
            return True
        except Exception as e:
            messagebox.showerror("Insert Error", str(e))
            return False

    def db_update(self, table, set_clause, where_clause):
        """
        set_clause: "name='Hall B', capacity=600"
        where_clause: "venue_id=3"
        """
        try:
            self.cursor.execute(
                "EXEC sp_update_record ?, ?, ?",
                table, set_clause, where_clause
            )
            self.conn.commit()
            return True
        except Exception as e:
            messagebox.showerror("Update Error", str(e))
            return False

    def db_delete(self, table, where_clause):
        """
        where_clause: "venue_id=3"
        """
        try:
            self.cursor.execute(
                "EXEC sp_delete_record ?, ?",
                table, where_clause
            )
            self.conn.commit()
            return True
        except Exception as e:
            messagebox.showerror("Delete Error", str(e))
            return False


def main():
    """Main function to run the application"""
    root = tk.Tk()
    root.geometry("1200x700")
    root.minsize(1200, 700)

    app = EventManagementSystem(root)
    
    # Center window on screen
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    
    # Make window resizable
    root.resizable(True, True)
    
    root.mainloop()

if __name__ == "__main__":

    main()
