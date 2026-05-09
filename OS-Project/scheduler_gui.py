import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt # type: ignore
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg # type: ignore
import numpy as np # type: ignore

from scheduler_logic import SchedulerSimulator

# Configure matplotlib
plt.style.use('seaborn-v0_8-darkgrid')
plt.rcParams['font.size'] = 10
plt.rcParams['axes.facecolor'] = '#1e1e2e'
plt.rcParams['figure.facecolor'] = '#1a1b26'
plt.rcParams['text.color'] = 'white'
plt.rcParams['axes.labelcolor'] = 'white'
plt.rcParams['xtick.color'] = 'white'
plt.rcParams['ytick.color'] = 'white'


class SchedulerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("⚡ Scheduler Simulator | Round Robin vs SRTF")
        self.root.geometry("1300x800")
        self.root.minsize(1200, 700)
        
        # colors
        self.colors = {
            'bg': '#0f0f17',
            'fg': '#e0e0e0',
            'accent': '#7c3aed',
            'accent2': '#06b6d4',
            'success': '#10b981',
            'warning': '#f59e0b',
            'error': '#ef4444',
            'card_bg': '#1a1a24',
            'card_border': '#2a2a35',
            'chart_bg': '#111118',
            'btn_special': '#3b82f6',
            'btn_danger': '#ef4444',
            'btn_info': '#8b5cf6',
        }
        
        self.root.configure(bg=self.colors['bg'])
        
        self.simulator = SchedulerSimulator()
        self.processes = []
        self.next_pid = 1                      # Auto increment PID
        self.current_tab = "RR"                # Track current tab
        
        self.setup_ui()
        self.apply_custom_styles()
    
    def apply_custom_styles(self):
        """Apply custom styles for better appearance"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # (Tabs) style
        style.configure("Custom.TNotebook", background=self.colors['bg'], borderwidth=0)
        style.configure("Custom.TNotebook.Tab", 
                       background=self.colors['card_bg'],
                       foreground=self.colors['fg'],
                       padding=[20, 8],
                       font=('Segoe UI', 10, 'bold'),
                       borderwidth=0)
        style.map("Custom.TNotebook.Tab",
                 background=[('selected', self.colors['accent'])],
                 foreground=[('selected', 'white')],
                 expand=[('selected', [1, 1, 1, 0])])
        
        # Custom Treeview style
        style.configure("Custom.Treeview",
                       background=self.colors['card_bg'],
                       foreground=self.colors['fg'],
                       fieldbackground=self.colors['card_bg'],
                       borderwidth=0,
                       font=('Segoe UI', 9),
                       rowheight=28)
        style.configure("Custom.Treeview.Heading",
                       background=self.colors['accent'],
                       foreground='white',
                       font=('Segoe UI', 10, 'bold'),
                       borderwidth=0)
        style.map("Custom.Treeview.Heading",
                 background=[('active', self.colors['accent2'])])
        
        # Custom Scrollbar style
        style.configure("Custom.Vertical.TScrollbar",
                       background=self.colors['card_bg'],
                       troughcolor=self.colors['bg'],
                       borderwidth=0,
                       arrowsize=13)
    
    def setup_ui(self):
        """Main UI layout"""
        # Main container
        main_container = tk.Frame(self.root, bg=self.colors['bg'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # ========== TOP BAR ==========
        title_frame = tk.Frame(main_container, bg=self.colors['bg'])
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        title = tk.Label(title_frame, text="⚙️ CPU Scheduling Algorithm Comparison",
                        font=('Segoe UI', 18, 'bold'), bg=self.colors['bg'], 
                        fg=self.colors['accent'])
        title.pack()
        
        # ========== CONTROL PANEL ==========
        control_frame = tk.Frame(main_container, bg=self.colors['card_bg'], 
                                 relief=tk.RAISED, bd=1)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        # ========== LEFT SECTION: Add Process with Title and Fields ==========
        left_section = tk.Frame(control_frame, bg=self.colors['card_bg'])
        left_section.pack(side=tk.LEFT, padx=15, pady=10, fill=tk.X, expand=True)
        
        # "➕ Add New Process" Title
        tk.Label(left_section, text="➕ Add New Process", font=('Segoe UI', 10, 'bold'),
                bg=self.colors['card_bg'], fg=self.colors['accent']).pack(anchor='w', pady=(0, 5))
        
        # Fields row (PID, Arrival, Burst)
        fields_frame = tk.Frame(left_section, bg=self.colors['card_bg'])
        fields_frame.pack(fill=tk.X, pady=(0, 8))
        
        # PID Field
        tk.Label(fields_frame, text="PID:", bg=self.colors['card_bg'], fg=self.colors['fg']).pack(side=tk.LEFT, padx=3)
        self.pid_display = tk.Entry(fields_frame, bg=self.colors['bg'], fg=self.colors['accent2'],
                                    width=6, state='readonly', font=('Segoe UI', 9, 'bold'))
        self.pid_display.pack(side=tk.LEFT, padx=3)
        self.update_pid_display()
        
        # Arrival Time Field
        tk.Label(fields_frame, text="Arrival:", bg=self.colors['card_bg'], fg=self.colors['fg']).pack(side=tk.LEFT, padx=3)
        self.arrival_entry = tk.Entry(fields_frame, bg=self.colors['bg'], fg=self.colors['fg'], width=8)
        self.arrival_entry.pack(side=tk.LEFT, padx=3)
        self.arrival_entry.bind('<Return>', lambda event: self.add_process())
        
        # Burst Time Field
        tk.Label(fields_frame, text="Burst:", bg=self.colors['card_bg'], fg=self.colors['fg']).pack(side=tk.LEFT, padx=3)
        self.burst_entry = tk.Entry(fields_frame, bg=self.colors['bg'], fg=self.colors['fg'], width=8)
        self.burst_entry.pack(side=tk.LEFT, padx=3)
        self.burst_entry.bind('<Return>', lambda event: self.add_process())
        
        # Add Button
        add_btn = tk.Button(fields_frame, text="Add", command=self.add_process,
                           bg=self.colors['success'], fg='white', padx=15, pady=3,
                           relief=tk.FLAT, cursor='hand2', font=('Segoe UI', 9, 'bold'))
        add_btn.pack(side=tk.LEFT, padx=5)
        
        # Clear All Button
        clear_btn = tk.Button(fields_frame, text="Clear All", command=self.clear_all,
                             bg=self.colors['error'], fg='white', padx=12, pady=3,
                             relief=tk.FLAT, cursor='hand2', font=('Segoe UI', 9, 'bold'))
        clear_btn.pack(side=tk.LEFT, padx=2)
        
        # ========== 6 BUTTONS SECTION (Scenarios A-F) ==========
        buttons_frame = tk.Frame(control_frame, bg=self.colors['card_bg'])
        buttons_frame.pack(side=tk.LEFT, padx=20, pady=10, fill=tk.X)
        
        tk.Label(buttons_frame, text="⚡ Test Scenarios", font=('Segoe UI', 9, 'bold'),
                bg=self.colors['card_bg'], fg=self.colors['accent2']).pack(anchor='w', pady=(0, 5))
        
        # Buttons container - 2 rows x 3 columns
        btns_container = tk.Frame(buttons_frame, bg=self.colors['card_bg'])
        btns_container.pack()
        
        # Button data: (text, color, command, tooltip)
        self.quick_buttons = [
            ("📊 Scenario A", self.colors['btn_special'], self.load_scenario_a, "Basic mixed workload (Quantum=4)"),
            ("⚡ Scenario B", self.colors['btn_info'], self.load_scenario_b, "Quantum sensitivity case (Quantum=2 vs 8)"),
            ("📝 Scenario C", self.colors['btn_special'], self.load_scenario_c, "Short-job-heavy case (Quantum=3)"),
            ("🔄 Scenario D", self.colors['btn_info'], self.load_scenario_d, "Interactive fairness case (Quantum=2)"),
            ("❌ Scenario E", self.colors['btn_danger'], self.load_scenario_e, "Validation: Zero Burst Time"),
            ("⚠️ Scenario F", self.colors['btn_danger'], self.load_scenario_f, "Validation: Negative Arrival/Burst"),
        ]
        
        for i, (text, color, command, tooltip) in enumerate(self.quick_buttons):
            btn = tk.Button(btns_container, text=text, command=command,
                           bg=color, fg='white', padx=8, pady=4,
                           relief=tk.FLAT, cursor='hand2', font=('Segoe UI', 8, 'bold'))
            btn.grid(row=i//3, column=i%3, padx=3, pady=3, sticky='ew')
            
            # Add tooltip on hover
            self.create_tooltip(btn, tooltip)
        
        # Configure grid columns to be equal width
        for i in range(3):
            btns_container.grid_columnconfigure(i, weight=1)
        
        # ========== QUANTUM SECTION (Right side) ==========
        quantum_frame = tk.Frame(control_frame, bg=self.colors['card_bg'])
        quantum_frame.pack(side=tk.RIGHT, padx=15, pady=10)
        
        tk.Label(quantum_frame, text="⚡ Time Quantum", font=('Segoe UI', 10, 'bold'),
                bg=self.colors['card_bg'], fg=self.colors['accent2']).pack()
        
        q_inner = tk.Frame(quantum_frame, bg=self.colors['card_bg'])
        q_inner.pack(pady=5)
        
        self.quantum_var = tk.StringVar(value="4")
        quantum_spin = tk.Spinbox(q_inner, from_=1, to=20, textvariable=self.quantum_var,
                                 bg=self.colors['bg'], fg=self.colors['fg'], width=6,
                                 font=('Segoe UI', 12), relief=tk.FLAT)
        quantum_spin.pack(side=tk.LEFT)
        quantum_spin.bind('<Return>', lambda event: self.run_simulation())
        
        run_btn = tk.Button(quantum_frame, text="🚀 Run Simulation", command=self.run_simulation,
                           bg=self.colors['accent'], fg='white', font=('Segoe UI', 10, 'bold'),
                           padx=20, pady=5, relief=tk.FLAT, cursor='hand2')
        run_btn.pack(pady=(5, 0))
        
        # ========== BOTTOM PANEL: Process List + Tabs ==========
        bottom_panel = tk.Frame(main_container, bg=self.colors['bg'])
        bottom_panel.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        # ========== LEFT PANEL: Process List + Process Details ==========
        left_panel = tk.Frame(bottom_panel, bg=self.colors['card_bg'],
                              relief=tk.RAISED, bd=1, width=320)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left_panel.pack_propagate(False)
        
        # Process List Header
        list_header = tk.Frame(left_panel, bg=self.colors['card_bg'])
        list_header.pack(fill=tk.X, padx=10, pady=(10, 5))
        
        tk.Label(list_header, text="📋 Process List", font=('Segoe UI', 11, 'bold'),
                bg=self.colors['card_bg'], fg=self.colors['accent']).pack(side=tk.LEFT)
        
        self.process_count = tk.Label(list_header, text="0", bg=self.colors['accent2'], 
                                     fg='white', font=('Segoe UI', 9, 'bold'),
                                     padx=8, pady=2, relief=tk.FLAT)
        self.process_count.pack(side=tk.RIGHT)
        
        # Treeview for processes
        tree_frame = tk.Frame(left_panel, bg=self.colors['card_bg'])
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        tree_scroll = ttk.Scrollbar(tree_frame, style="Custom.Vertical.TScrollbar")
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree = ttk.Treeview(tree_frame, columns=('PID', 'Arrival', 'Burst'),
                                 show='headings', height=8, style="Custom.Treeview",
                                 yscrollcommand=tree_scroll.set)
        tree_scroll.config(command=self.tree.yview)
        
        self.tree.heading('PID', text='PID', anchor='center')
        self.tree.heading('Arrival', text='Arrival', anchor='center')
        self.tree.heading('Burst', text='Burst', anchor='center')
        
        self.tree.column('PID', width=80, anchor='center')
        self.tree.column('Arrival', width=90, anchor='center')
        self.tree.column('Burst', width=90, anchor='center')
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind('<<TreeviewSelect>>', self.on_process_select)
        
        # ========== Process Details (under process list) ==========
        self.details_frame = tk.LabelFrame(left_panel, text="📊 Process Details (Round Robin)",
                                           bg=self.colors['card_bg'], fg=self.colors['warning'],
                                           font=('Segoe UI', 10, 'bold'))
        self.details_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        details_inner = tk.Frame(self.details_frame, bg=self.colors['card_bg'])
        details_inner.pack(pady=8, padx=8, fill=tk.X)
        
        self.selected_pid = tk.Label(details_inner, text="No process selected", bg=self.colors['bg'], 
                                     fg=self.colors['accent2'], font=('Segoe UI', 9, 'bold'),
                                     relief=tk.RAISED, height=1)
        self.selected_pid.grid(row=0, column=0, columnspan=2, pady=5, sticky='ew')
        
        details = [
            ("🆔 Process ID", "detail_pid"),
            ("⏰ Arrival Time", "detail_arrival"),
            ("🔥 Burst Time", "detail_burst"),
            ("⏱️ Waiting Time (WT)", "detail_wt"),
            ("🔄 Turnaround Time (TAT)", "detail_tat"),
            ("⚡ Response Time (RT)", "detail_rt")
        ]
        
        for i, (label, key) in enumerate(details):
            row = i + 1
            tk.Label(details_inner, text=label, bg=self.colors['card_bg'], fg=self.colors['fg'],
                    font=('Segoe UI', 8)).grid(row=row, column=0, padx=3, pady=3, sticky='w')
            setattr(self, key, tk.Label(details_inner, text="--", bg=self.colors['bg'], 
                                        fg=self.colors['success'], font=('Segoe UI', 9, 'bold'),
                                        width=12, relief=tk.RAISED))
            getattr(self, key).grid(row=row, column=1, padx=3, pady=3)
        
        # ========== RIGHT PANEL: Tabs ==========
        right_panel = tk.Frame(bottom_panel, bg=self.colors['bg'])
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Custom Notebook with modern tabs
        self.notebook = ttk.Notebook(right_panel, style="Custom.TNotebook")
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Bind tab change event
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)
        
        # Create tabs
        self.create_rr_tab()
        self.create_srtf_tab()
        self.create_comparison_tab()
    
    def on_tab_changed(self, event):
        """Update Process Details title when tab changes"""
        selected_tab = self.notebook.index(self.notebook.select())
        tab_text = self.notebook.tab(selected_tab, "text")
        
        if "Round Robin" in tab_text:
            self.current_tab = "RR"
            self.details_frame.config(text="📊 Process Details (Round Robin)")
        elif "SRTF" in tab_text:
            self.current_tab = "SRTF"
            self.details_frame.config(text="📊 Process Details (SRTF)")
        else:
            self.current_tab = "Comparison"
        
        # Update the displayed details based on current tab
        selection = self.tree.selection()
        if selection:
            self.on_process_select(None)
    
    def create_tooltip(self, widget, text):
        """Create a simple tooltip that shows on hover"""
        def enter(event):
            self.tooltip = tk.Toplevel(widget)
            self.tooltip.wm_overrideredirect(True)
            self.tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            label = tk.Label(self.tooltip, text=text, bg='#2d2d3d', fg='white',
                            font=('Segoe UI', 8), relief=tk.SOLID, padx=5, pady=2)
            label.pack()
        
        def leave(event):
            if hasattr(self, 'tooltip'):
                self.tooltip.destroy()
        
        widget.bind('<Enter>', enter)
        widget.bind('<Leave>', leave)
    
    def load_scenario_a(self):
        """Scenario A: Basic mixed workload"""
        self.clear_all()
        processes = [(1, 0, 8), (2, 1, 4), (3, 2, 9), (4, 3, 5)]
        for pid, arrival, burst in processes:
            self.processes.append((pid, arrival, burst))
            self.tree.insert('', 'end', values=(pid, arrival, burst))
        self.next_pid = 5
        self.update_pid_display()
        self.quantum_var.set("4")
        self.process_count.config(text=str(len(self.processes)))
        messagebox.showinfo("Scenario A", 
            "📊 Basic Mixed Workload\n\n"
            "Processes:\n"
            "P1: Arrival=0, Burst=8\n"
            "P2: Arrival=1, Burst=4\n"
            "P3: Arrival=2, Burst=9\n"
            "P4: Arrival=3, Burst=5\n\n"
            f"Quantum = {self.quantum_var.get()}")
    
    def load_scenario_b(self):
        """Scenario B: Quantum sensitivity case"""
        self.clear_all()
        processes = [(1, 0, 10), (2, 1, 6), (3, 2, 8), (4, 3, 4)]
        for pid, arrival, burst in processes:
            self.processes.append((pid, arrival, burst))
            self.tree.insert('', 'end', values=(pid, arrival, burst))
        self.next_pid = 5
        self.update_pid_display()
        self.quantum_var.set("2")
        self.process_count.config(text=str(len(self.processes)))
        messagebox.showinfo("Scenario B", 
            "⚡ Quantum Sensitivity Case\n\n"
            "Processes:\n"
            "P1: Arrival=0, Burst=10\n"
            "P2: Arrival=1, Burst=6\n"
            "P3: Arrival=2, Burst=8\n"
            "P4: Arrival=3, Burst=4\n\n"
            f"Quantum = {self.quantum_var.get()} (Try changing to 8 to see difference)")
    
    def load_scenario_c(self):
        """Scenario C: Short-job-heavy case"""
        self.clear_all()
        processes = [(1, 0, 2), (2, 0, 3), (3, 0, 10), (4, 1, 4), (5, 2, 1)]
        for pid, arrival, burst in processes:
            self.processes.append((pid, arrival, burst))
            self.tree.insert('', 'end', values=(pid, arrival, burst))
        self.next_pid = 6
        self.update_pid_display()
        self.quantum_var.set("3")
        self.process_count.config(text=str(len(self.processes)))
        messagebox.showinfo("Scenario C", 
            "📝 Short-Job-Heavy Case\n\n"
            "Processes:\n"
            "P1: Arrival=0, Burst=2 (Short)\n"
            "P2: Arrival=0, Burst=3 (Short)\n"
            "P3: Arrival=0, Burst=10 (Long)\n"
            "P4: Arrival=1, Burst=4 (Medium)\n"
            "P5: Arrival=2, Burst=1 (Very Short)\n\n"
            f"Quantum = {self.quantum_var.get()}\n\n"
            "SRTF will strongly favor short jobs!")
    
    def load_scenario_d(self):
        """Scenario D: Interactive-style fairness case"""
        self.clear_all()
        processes = [(1, 0, 20), (2, 1, 2), (3, 2, 2), (4, 3, 2), (5, 4, 2)]
        for pid, arrival, burst in processes:
            self.processes.append((pid, arrival, burst))
            self.tree.insert('', 'end', values=(pid, arrival, burst))
        self.next_pid = 6
        self.update_pid_display()
        self.quantum_var.set("2")
        self.process_count.config(text=str(len(self.processes)))
        messagebox.showinfo("Scenario D", 
            "🔄 Interactive Fairness Case\n\n"
            "Processes:\n"
            "P1: Arrival=0, Burst=20 (CPU-bound)\n"
            "P2: Arrival=1, Burst=2 (Interactive)\n"
            "P3: Arrival=2, Burst=2 (Interactive)\n"
            "P4: Arrival=3, Burst=2 (Interactive)\n"
            "P5: Arrival=4, Burst=2 (Interactive)\n\n"
            f"Quantum = {self.quantum_var.get()}\n\n"
            "Tests FIRST RESPONSE TIME - RR gives faster response!")
    
    def load_scenario_e(self):
        """Scenario E: Validation case - Zero Burst Time"""
        self.clear_all()
        processes = [(1, 0, 5), (2, 2, 3)]
        for pid, arrival, burst in processes:
            self.processes.append((pid, arrival, burst))
            self.tree.insert('', 'end', values=(pid, arrival, burst))
        self.next_pid = 3
        self.update_pid_display()
        self.quantum_var.set("4")
        self.process_count.config(text=str(len(self.processes)))
        
        try:
            test_arrival = 0
            test_burst = 0
            if test_arrival < 0 or test_burst <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Please enter valid positive integers for Arrival and Burst!")
    
    def load_scenario_f(self):
        """Scenario F: Validation case - Negative Values"""
        self.clear_all()
        processes = [(1, 0, 3), (2, 1, 2), (3, 2, 4)]
        for pid, arrival, burst in processes:
            self.processes.append((pid, arrival, burst))
            self.tree.insert('', 'end', values=(pid, arrival, burst))
        self.next_pid = 4
        self.update_pid_display()
        self.quantum_var.set("3")
        self.process_count.config(text=str(len(self.processes)))
        
        try:
            test_arrival = -1
            test_burst = 5
            if test_arrival < 0 or test_burst <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Please enter valid positive integers for Arrival and Burst!")
    
    def update_pid_display(self):
        """Update the auto-increment PID display"""
        self.pid_display.config(state='normal')
        self.pid_display.delete(0, tk.END)
        self.pid_display.insert(0, str(self.next_pid))
        self.pid_display.config(state='readonly')
    
    def on_process_select(self, event):
        """Update process details based on current tab (RR or SRTF)"""
        selection = self.tree.selection()
        if not selection:
            self.selected_pid.config(text="No process selected")
            self.detail_pid.config(text="--")
            self.detail_arrival.config(text="--")
            self.detail_burst.config(text="--")
            self.detail_wt.config(text="--")
            self.detail_tat.config(text="--")
            self.detail_rt.config(text="--")
            return
        
        item = self.tree.item(selection[0])
        values = item['values']
        if values:
            pid = values[0]
            arrival = values[1]
            burst = values[2]
            
            self.selected_pid.config(text=f"▶ Selected: Process {pid}")
            self.detail_pid.config(text=str(pid))
            self.detail_arrival.config(text=str(arrival))
            self.detail_burst.config(text=str(burst))
            
            # Show results based on current tab
            if self.current_tab == "RR":
                if hasattr(self, 'last_rr_results') and pid in self.last_rr_results:
                    data = self.last_rr_results[pid]
                    self.detail_wt.config(text=str(data['waiting']))
                    self.detail_tat.config(text=str(data['turnaround']))
                    self.detail_rt.config(text=str(data['response']))
                else:
                    self.detail_wt.config(text="--")
                    self.detail_tat.config(text="--")
                    self.detail_rt.config(text="--")
            elif self.current_tab == "SRTF":
                if hasattr(self, 'last_srtf_results') and pid in self.last_srtf_results:
                    data = self.last_srtf_results[pid]
                    self.detail_wt.config(text=str(data['waiting']))
                    self.detail_tat.config(text=str(data['turnaround']))
                    self.detail_rt.config(text=str(data['response']))
                else:
                    self.detail_wt.config(text="--")
                    self.detail_tat.config(text="--")
                    self.detail_rt.config(text="--")
    
    def create_rr_tab(self):
        """Round Robin tab with Gantt + Performance Summary"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(tab, text="🔄 Round Robin")
        
        # Gantt chart
        gantt_frame = tk.LabelFrame(tab, text="📊 Gantt Chart",
                                    bg=self.colors['card_bg'], fg=self.colors['accent'],
                                    font=('Segoe UI', 10, 'bold'))
        gantt_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.rr_fig, self.rr_ax = plt.subplots(figsize=(11, 2.5))
        self.rr_canvas = FigureCanvasTkAgg(self.rr_fig, gantt_frame)
        self.rr_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Performance Summary Boxes
        perf_frame = tk.LabelFrame(tab, text="📈 Performance Summary",
                                    bg=self.colors['card_bg'], fg=self.colors['success'],
                                    font=('Segoe UI', 10, 'bold'))
        perf_frame.pack(fill=tk.X, padx=5, pady=5)
        
        boxes_frame = tk.Frame(perf_frame, bg=self.colors['card_bg'])
        boxes_frame.pack(pady=10, padx=10)
        
        for i, (icon, label, color, attr) in enumerate([
            ("⏱️", "Avg Waiting Time", self.colors['warning'], "rr_wt"),
            ("🔄", "Avg Turnaround Time", self.colors['success'], "rr_tat"),
            ("⚡", "Avg Response Time", self.colors['accent2'], "rr_rt")
        ]):
            box = tk.Frame(boxes_frame, bg=self.colors['bg'], relief=tk.RAISED, bd=1,
                          highlightbackground=color, highlightthickness=1)
            box.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=5, pady=5)
            
            tk.Label(box, text=icon, bg=self.colors['bg'], font=('Segoe UI', 14)).pack(pady=(8, 0))
            tk.Label(box, text=label, bg=self.colors['bg'], fg=self.colors['fg'], font=('Segoe UI', 8)).pack()
            setattr(self, attr, tk.Label(box, text="0.00", bg=self.colors['bg'], fg=color, font=('Segoe UI', 14, 'bold')))
            getattr(self, attr).pack(pady=(0, 8))
    
    def create_srtf_tab(self):
        """SRTF tab with Gantt + Performance Summary"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(tab, text="⚡ SRTF")
        
        # Gantt chart
        gantt_frame = tk.LabelFrame(tab, text="📊 Gantt Chart",
                                    bg=self.colors['card_bg'], fg=self.colors['accent2'],
                                    font=('Segoe UI', 10, 'bold'))
        gantt_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.srtf_fig, self.srtf_ax = plt.subplots(figsize=(11, 2.5))
        self.srtf_canvas = FigureCanvasTkAgg(self.srtf_fig, gantt_frame)
        self.srtf_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Performance Summary Boxes
        perf_frame = tk.LabelFrame(tab, text="📈 Performance Summary",
                                    bg=self.colors['card_bg'], fg=self.colors['success'],
                                    font=('Segoe UI', 10, 'bold'))
        perf_frame.pack(fill=tk.X, padx=5, pady=5)
        
        boxes_frame = tk.Frame(perf_frame, bg=self.colors['card_bg'])
        boxes_frame.pack(pady=10, padx=10)
        
        for i, (icon, label, color, attr) in enumerate([
            ("⏱️", "Avg Waiting Time", self.colors['warning'], "srtf_wt"),
            ("🔄", "Avg Turnaround Time", self.colors['success'], "srtf_tat"),
            ("⚡", "Avg Response Time", self.colors['accent2'], "srtf_rt")
        ]):
            box = tk.Frame(boxes_frame, bg=self.colors['bg'], relief=tk.RAISED, bd=1,
                          highlightbackground=color, highlightthickness=1)
            box.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=5, pady=5)
            
            tk.Label(box, text=icon, bg=self.colors['bg'], font=('Segoe UI', 14)).pack(pady=(8, 0))
            tk.Label(box, text=label, bg=self.colors['bg'], fg=self.colors['fg'], font=('Segoe UI', 8)).pack()
            setattr(self, attr, tk.Label(box, text="0.00", bg=self.colors['bg'], fg=color, font=('Segoe UI', 14, 'bold')))
            getattr(self, attr).pack(pady=(0, 8))
    
    def create_comparison_tab(self):
        """Comparison tab with Graphs + Comparison Box + Analysis Report (scrollable)"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(tab, text="📊 Comparison")
        
        # Create a canvas with scrollbar for the entire tab
        canvas = tk.Canvas(tab, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(tab, orient="vertical", command=canvas.yview, style="Custom.Vertical.TScrollbar")
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=canvas.winfo_width())
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Bind canvas resize to update window width
        def _on_canvas_resize(event):
            canvas.itemconfig(1, width=event.width)
        
        canvas.bind("<Configure>", _on_canvas_resize)
        
        # Mouse wheel scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # ========== GRAPHS SECTION ==========
        graphs_frame = tk.LabelFrame(scrollable_frame, text="📊 Performance Graphs",
                                     bg=self.colors['card_bg'], fg=self.colors['accent'],
                                     font=('Segoe UI', 11, 'bold'))
        graphs_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Create two subplots for the graphs
        self.comp_fig, (self.comp_ax1, self.comp_ax2) = plt.subplots(1, 2, figsize=(11, 3.5))
        self.comp_canvas = FigureCanvasTkAgg(self.comp_fig, graphs_frame)
        self.comp_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # ========== COMPARISON BOX (RR vs SRTF with numbers) ==========
        comparison_frame = tk.LabelFrame(scrollable_frame, text="📊 Comparison Details (RR vs SRTF)",
                                         bg=self.colors['card_bg'], fg=self.colors['warning'],
                                         font=('Segoe UI', 11, 'bold'))
        comparison_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Create comparison table using grid
        comp_table = tk.Frame(comparison_frame, bg=self.colors['card_bg'])
        comp_table.pack(pady=12, padx=15)
        
        # Headers
        tk.Label(comp_table, text="Metric", bg=self.colors['card_bg'], fg=self.colors['accent'],
                font=('Segoe UI', 10, 'bold'), width=20, anchor='center').grid(row=0, column=0, padx=10, pady=8)
        tk.Label(comp_table, text="Round Robin", bg=self.colors['card_bg'], fg=self.colors['accent2'],
                font=('Segoe UI', 10, 'bold'), width=20, anchor='center').grid(row=0, column=1, padx=10, pady=8)
        tk.Label(comp_table, text="SRTF", bg=self.colors['card_bg'], fg=self.colors['accent2'],
                font=('Segoe UI', 10, 'bold'), width=20, anchor='center').grid(row=0, column=2, padx=10, pady=8)
        
        # Separator
        sep = tk.Frame(comp_table, bg=self.colors['card_border'], height=2)
        sep.grid(row=1, column=0, columnspan=3, sticky='ew', pady=5)
        
        # Metrics rows
        self.comp_labels = {}
        metrics = [
            ("Avg Waiting Time (WT)", "avg_wt"),
            ("Avg Turnaround Time (TAT)", "avg_tat"),
            ("Avg Response Time (RT)", "avg_rt")
        ]
        
        for i, (metric_name, key) in enumerate(metrics):
            row = i + 2
            tk.Label(comp_table, text=metric_name, bg=self.colors['card_bg'], fg=self.colors['fg'],
                    font=('Segoe UI', 9), width=20, anchor='center').grid(row=row, column=0, padx=10, pady=6)
            
            rr_label = tk.Label(comp_table, text="--", bg=self.colors['bg'], fg=self.colors['warning'],
                               font=('Segoe UI', 10, 'bold'), width=20, relief=tk.RAISED)
            rr_label.grid(row=row, column=1, padx=10, pady=6)
            
            srtf_label = tk.Label(comp_table, text="--", bg=self.colors['bg'], fg=self.colors['success'],
                                 font=('Segoe UI', 10, 'bold'), width=20, relief=tk.RAISED)
            srtf_label.grid(row=row, column=2, padx=10, pady=6)
            
            self.comp_labels[f"{key}_rr"] = rr_label
            self.comp_labels[f"{key}_srtf"] = srtf_label
        
        # Winner indicator
        winner_frame = tk.Frame(comparison_frame, bg=self.colors['card_bg'])
        winner_frame.pack(fill=tk.X, pady=(0, 12))
        
        self.winner_label = tk.Label(winner_frame, text="🏆 Winner: --", bg=self.colors['bg'],
                                     fg=self.colors['success'], font=('Segoe UI', 11, 'bold'),
                                     relief=tk.RAISED, padx=20, pady=6)
        self.winner_label.pack()
        
        # ========== ANALYSIS REPORT BOXES ==========
        analysis_frame = tk.LabelFrame(scrollable_frame, text="📈 Analysis Report",
                                       bg=self.colors['card_bg'], fg=self.colors['success'],
                                       font=('Segoe UI', 11, 'bold'))
        analysis_frame.pack(fill=tk.X, padx=5, pady=5)
        
        analysis_inner = tk.Frame(analysis_frame, bg=self.colors['card_bg'])
        analysis_inner.pack(pady=12, padx=15, fill=tk.X)
        
        # Analysis boxes
        self.result_labels = {}
        results = [
            ("🏆 Better Waiting Time", "better_wt"),
            ("🏆 Better Turnaround Time", "better_tat"),
            ("🏆 Better Response Time", "better_rt"),
            ("⚖️ Fairer Algorithm", "fairer"),
            ("🎯 Quantum Impact", "quantum_impact"),
            ("💡 Recommendation", "recommendation")
        ]
        
        for i, (text, key) in enumerate(results):
            row = i // 3
            col = i % 3
            box = tk.Frame(analysis_inner, bg=self.colors['bg'], relief=tk.RAISED, bd=1,
                          highlightbackground=self.colors['accent'], highlightthickness=1)
            box.grid(row=row, column=col, padx=6, pady=6, sticky='nsew')
            
            tk.Label(box, text=text, bg=self.colors['bg'], fg=self.colors['accent'],
                    font=('Segoe UI', 9, 'bold')).pack(pady=(8, 0))
            self.result_labels[key] = tk.Label(box, text="--", bg=self.colors['bg'],
                                               fg=self.colors['success'], font=('Segoe UI', 10))
            self.result_labels[key].pack(pady=(0, 8))
        
        for i in range(2):
            analysis_inner.grid_rowconfigure(i, weight=1)
        for i in range(3):
            analysis_inner.grid_columnconfigure(i, weight=1)
        
        # Force update to show scrollbar if needed
        scrollable_frame.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))
    
    def add_process(self):
        try:
            arrival = int(self.arrival_entry.get())
            burst = int(self.burst_entry.get())
            
            if arrival < 0 or burst <= 0:
                raise ValueError
            
            pid = self.next_pid
            self.processes.append((pid, arrival, burst))
            self.tree.insert('', 'end', values=(pid, arrival, burst))
            
            self.next_pid += 1
            self.update_pid_display()
            
            self.process_count.config(text=str(len(self.processes)))
            
            self.arrival_entry.delete(0, tk.END)
            self.burst_entry.delete(0, tk.END)
            self.arrival_entry.focus()
            
        except ValueError:
            messagebox.showerror("Error", "Please enter valid positive integers for Arrival and Burst!")
    
    def clear_all(self):
        self.processes.clear()
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.simulator.clear_processes()
        self.process_count.config(text="0")
        self.next_pid = 1
        self.update_pid_display()
        
        # Clear process details
        self.selected_pid.config(text="No process selected")
        self.detail_pid.config(text="--")
        self.detail_arrival.config(text="--")
        self.detail_burst.config(text="--")
        self.detail_wt.config(text="--")
        self.detail_tat.config(text="--")
        self.detail_rt.config(text="--")
    
    def run_simulation(self):
        if not self.processes:
            messagebox.showwarning("Warning", "Please add at least one process!")
            return
        
        try:
            quantum = int(self.quantum_var.get())
            if quantum <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Invalid quantum value!")
            return
        
        self.simulator.clear_processes()
        for pid, arrival, burst in self.processes:
            self.simulator.add_process(pid, arrival, burst)
        
        # Run RR
        rr_gantt, rr_results = self.simulator.round_robin(quantum)
        rr_avg = self.simulator.calculate_metrics(rr_results)
        
        # Run SRTF
        srtf_gantt, srtf_results = self.simulator.srtf()
        srtf_avg = self.simulator.calculate_metrics(srtf_results)
        
        # Store for later
        self.last_rr_results = rr_results
        self.last_srtf_results = srtf_results
        
        # Display Gantt charts
        self.display_gantt(rr_gantt, self.rr_ax, self.rr_canvas, "Round Robin Scheduling")
        self.display_gantt(srtf_gantt, self.srtf_ax, self.srtf_canvas, "SRTF Scheduling")
        
        # Update metrics boxes
        self.rr_wt.config(text=f"{rr_avg[0]:.2f}")
        self.rr_tat.config(text=f"{rr_avg[1]:.2f}")
        self.rr_rt.config(text=f"{rr_avg[2]:.2f}")
        
        self.srtf_wt.config(text=f"{srtf_avg[0]:.2f}")
        self.srtf_tat.config(text=f"{srtf_avg[1]:.2f}")
        self.srtf_rt.config(text=f"{srtf_avg[2]:.2f}")
        
        # Update selected process details if a process is selected
        selection = self.tree.selection()
        if selection:
            self.on_process_select(None)
        
        # Update comparison tab
        self.update_comparison_tab(rr_results, srtf_results, rr_avg, srtf_avg, quantum)
    
    def display_gantt(self, gantt, ax, canvas, title):
        ax.clear()
        if not gantt:
            ax.text(0.5, 0.5, 'No data to display', transform=ax.transAxes, ha='center', va='center', color='white')
            canvas.draw()
            return
        
        colors = plt.cm.Set3(np.linspace(0, 1, 20))
        for i, (pid, start, end) in enumerate(gantt):
            color = colors[hash(str(pid)) % 20] if pid != 'Idle' else '#555555'
            ax.barh(0, end - start, left=start, color=color, edgecolor='white', linewidth=0.5)
            if end - start > 0.5:
                ax.text(start + (end - start)/2, 0, str(pid), ha='center', va='center', color='Black', fontsize=8)
        
        ax.set_xlabel('Time', color='white', fontsize=10)
        ax.set_title(title, color='white', fontsize=11, fontweight='bold')
        ax.set_yticks([])
        ax.set_facecolor(self.colors['chart_bg'])
        ax.tick_params(colors='white')
        ax.grid(True, axis='x', alpha=0.2, color='white')
        canvas.draw()
    
    def update_comparison_tab(self, rr_results, srtf_results, rr_avg, srtf_avg, quantum):
        """Update graphs and comparison boxes in comparison tab"""
        
        # Update comparison labels
        self.comp_labels['avg_wt_rr'].config(text=f"{rr_avg[0]:.2f}")
        self.comp_labels['avg_tat_rr'].config(text=f"{rr_avg[1]:.2f}")
        self.comp_labels['avg_rt_rr'].config(text=f"{rr_avg[2]:.2f}")
        
        self.comp_labels['avg_wt_srtf'].config(text=f"{srtf_avg[0]:.2f}")
        self.comp_labels['avg_tat_srtf'].config(text=f"{srtf_avg[1]:.2f}")
        self.comp_labels['avg_rt_srtf'].config(text=f"{srtf_avg[2]:.2f}")
        
        # Update winner
        better_wt = "Round Robin" if rr_avg[0] < srtf_avg[0] else "SRTF"
        self.winner_label.config(text=f"🏆 Better Waiting Time: {better_wt}")
        
        # Update graphs
        self.comp_ax1.clear()
        self.comp_ax2.clear()
        
        # Graph 1: Performance Comparison (Bar chart)
        metrics = ['Avg WT', 'Avg TAT', 'Avg RT']
        x = np.arange(len(metrics))
        width = 0.35
        
        bars1 = self.comp_ax1.bar(x - width/2, [rr_avg[0], rr_avg[1], rr_avg[2]], width, 
                                  label='Round Robin', color='#7c3aed', edgecolor='white', linewidth=0.5)
        bars2 = self.comp_ax1.bar(x + width/2, [srtf_avg[0], srtf_avg[1], srtf_avg[2]], width,
                                  label='SRTF', color='#06b6d4', edgecolor='white', linewidth=0.5)
        
        # Add value labels on bars
        for bar in bars1:
            height = bar.get_height()
            self.comp_ax1.text(bar.get_x() + bar.get_width()/2., height, f'{height:.1f}',
                              ha='center', va='bottom', color='white', fontsize=8)
        for bar in bars2:
            height = bar.get_height()
            self.comp_ax1.text(bar.get_x() + bar.get_width()/2., height, f'{height:.1f}',
                              ha='center', va='bottom', color='white', fontsize=8)
        
        self.comp_ax1.set_xticks(x)
        self.comp_ax1.set_xticklabels(metrics)
        self.comp_ax1.set_ylabel('Time (units)', color='white')
        self.comp_ax1.set_title('Performance Comparison', color='white', fontweight='bold')
        self.comp_ax1.legend(loc='upper right')
        self.comp_ax1.set_facecolor(self.colors['chart_bg'])
        self.comp_ax1.tick_params(colors='white')
        self.comp_ax1.grid(True, axis='y', alpha=0.2, color='white')
        
        # Graph 2: Fairness Comparison
        rr_std = np.std([r['waiting'] for r in rr_results.values()])
        srtf_std = np.std([r['waiting'] for r in srtf_results.values()])
        
        bars = self.comp_ax2.bar(['Round Robin', 'SRTF'], [rr_std, srtf_std], 
                                 color=['#7c3aed', '#06b6d4'], edgecolor='white', linewidth=0.5)
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            self.comp_ax2.text(bar.get_x() + bar.get_width()/2., height, f'{height:.2f}',
                              ha='center', va='bottom', color='white', fontsize=9)
        
        self.comp_ax2.set_ylabel('Standard Deviation', color='white')
        self.comp_ax2.set_title('Fairness Comparison (lower is better)', color='white', fontweight='bold')
        self.comp_ax2.set_facecolor(self.colors['chart_bg'])
        self.comp_ax2.tick_params(colors='white')
        self.comp_ax2.grid(True, axis='y', alpha=0.2, color='white')
        
        # Set background and draw
        self.comp_fig.patch.set_facecolor(self.colors['bg'])
        self.comp_canvas.draw()
        
        # Update analysis report boxes
        better_wt = "Round Robin" if rr_avg[0] < srtf_avg[0] else "SRTF"
        better_tat = "Round Robin" if rr_avg[1] < srtf_avg[1] else "SRTF"
        better_rt = "Round Robin" if rr_avg[2] < srtf_avg[2] else "SRTF"
        fairer = "Round Robin" if rr_std < srtf_std else "SRTF"
        
        if quantum <= 3:
            quantum_impact = "🔴 High - Frequent context switching"
        elif quantum <= 8:
            quantum_impact = "🟡 Medium - Balanced"
        else:
            quantum_impact = "🟢 Low - Less overhead"
        
        recommendation = f"Use {better_wt} for better waiting time with Q={quantum}"
        
        # Update labels
        self.result_labels['better_wt'].config(text=better_wt)
        self.result_labels['better_tat'].config(text=better_tat)
        self.result_labels['better_rt'].config(text=better_rt)
        self.result_labels['fairer'].config(text=fairer)
        self.result_labels['quantum_impact'].config(text=quantum_impact)
        self.result_labels['recommendation'].config(text=recommendation)


def main():
    root = tk.Tk()
    app = SchedulerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
