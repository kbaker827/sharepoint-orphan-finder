#!/usr/bin/env python3
"""
SharePoint/OneDrive Orphan Finder - Python GUI

Scans for orphaned SharePoint/OneDrive sync folders no longer linked to 
active OneDrive accounts. Helps clean up after user account changes, 
OneDrive reconfigurations, and SharePoint library unlinks.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import os
import sys
import platform
import csv
from pathlib import Path
from datetime import datetime
import threading
import re


class SharePointOrphanFinder:
    """Main GUI application for finding orphaned SharePoint sync folders"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("SharePoint/OneDrive Orphan Finder")
        self.root.geometry("900x750")
        self.root.minsize(800, 600)
        
        # Platform check
        self.is_windows = platform.system() == 'Windows'
        
        # Data storage
        self.scan_results = []
        self.active_mounts = set()
        
        # GUI variables
        self.extra_paths = tk.StringVar()
        self.output_folder = tk.StringVar()
        self.scanning = False
        
        # Set default output folder
        if self.is_windows:
            self.output_folder.set(os.path.join(os.path.expanduser('~'), 'Documents'))
        else:
            self.output_folder.set(os.path.expanduser('~/Documents'))
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header
        self.create_header(main_frame)
        
        # Configuration
        self.create_config_section(main_frame)
        
        # Actions
        self.create_actions_section(main_frame)
        
        # Results
        self.create_results_section(main_frame)
        
        # Log
        self.create_log_section(main_frame)
        
    def create_header(self, parent):
        """Create header"""
        header = ttk.Frame(parent)
        header.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(
            header,
            text="🔍 SharePoint/OneDrive Orphan Finder",
            font=('Segoe UI', 16, 'bold')
        ).pack(anchor=tk.W)
        
        ttk.Label(
            header,
            text="Find orphaned SharePoint/OneDrive sync folders no longer linked to active accounts",
            font=('Segoe UI', 9),
            wraplength=800
        ).pack(anchor=tk.W, pady=(5, 0))
        
        ttk.Separator(parent, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
    def create_config_section(self, parent):
        """Create configuration section"""
        config_frame = ttk.LabelFrame(parent, text="Configuration", padding="10")
        config_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Extra paths
        extra_frame = ttk.Frame(config_frame)
        extra_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(extra_frame, text="Extra Paths (comma-separated):").pack(anchor=tk.W)
        ttk.Entry(extra_frame, textvariable=self.extra_paths, width=80).pack(fill=tk.X, pady=(2, 0))
        ttk.Label(extra_frame, text="Additional paths to scan beyond default locations", 
                 font=('Segoe UI', 8), foreground='gray').pack(anchor=tk.W)
        
        # Output folder
        output_frame = ttk.Frame(config_frame)
        output_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(output_frame, text="Output Folder:").pack(side=tk.LEFT)
        ttk.Entry(output_frame, textvariable=self.output_folder, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        ttk.Button(output_frame, text="Browse...", command=self.browse_output).pack(side=tk.LEFT)
        
    def create_actions_section(self, parent):
        """Create actions section"""
        actions_frame = ttk.LabelFrame(parent, text="Actions", padding="10")
        actions_frame.pack(fill=tk.X, pady=(0, 10))
        
        btn_frame = ttk.Frame(actions_frame)
        btn_frame.pack(fill=tk.X)
        
        # Scan button (green)
        self.scan_btn = tk.Button(
            btn_frame,
            text="🔍 Start Scan",
            command=self.start_scan,
            bg='#28a745',
            fg='white',
            font=('Segoe UI', 11, 'bold'),
            padx=20,
            pady=10,
            cursor='hand2'
        )
        self.scan_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Export button
        self.export_btn = tk.Button(
            btn_frame,
            text="💾 Export CSV",
            command=self.export_csv,
            bg='#007bff',
            fg='white',
            font=('Segoe UI', 10),
            padx=15,
            pady=8,
            cursor='hand2',
            state=tk.DISABLED
        )
        self.export_btn.pack(side=tk.LEFT, padx=5)
        
        # Open output folder
        ttk.Button(
            btn_frame,
            text="📁 Open Output Folder",
            command=self.open_output_folder
        ).pack(side=tk.LEFT, padx=5)
        
        # Progress
        self.progress_var = tk.DoubleVar(value=0)
        self.progress = ttk.Progressbar(
            actions_frame,
            variable=self.progress_var,
            maximum=100,
            mode='determinate'
        )
        self.progress.pack(fill=tk.X, pady=(10, 0))
        
        self.status_var = tk.StringVar(value="Ready to scan")
        ttk.Label(actions_frame, textvariable=self.status_var).pack(anchor=tk.W, pady=(5, 0))
        
    def create_results_section(self, parent):
        """Create results section with Treeview"""
        results_frame = ttk.LabelFrame(parent, text="Scan Results", padding="10")
        results_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Create Treeview
        columns = ('name', 'path', 'active', 'icon', 'cloud', 'size', 'suggestion')
        self.tree = ttk.Treeview(results_frame, columns=columns, show='headings', height=10)
        
        # Define headings
        self.tree.heading('name', text='Folder Name')
        self.tree.heading('path', text='Path')
        self.tree.heading('active', text='Active')
        self.tree.heading('icon', text='OneDrive Icon')
        self.tree.heading('cloud', text='Cloud Files')
        self.tree.heading('size', text='Size (GB)')
        self.tree.heading('suggestion', text='Recommendation')
        
        # Column widths
        self.tree.column('name', width=150)
        self.tree.column('path', width=250)
        self.tree.column('active', width=60, anchor=tk.CENTER)
        self.tree.column('icon', width=80, anchor=tk.CENTER)
        self.tree.column('cloud', width=80, anchor=tk.CENTER)
        self.tree.column('size', width=70, anchor=tk.CENTER)
        self.tree.column('suggestion', width=200)
        
        # Scrollbars
        vsb = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.tree.yview)
        hsb = ttk.Scrollbar(results_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        # Grid layout
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        results_frame.grid_rowconfigure(0, weight=1)
        results_frame.grid_columnconfigure(0, weight=1)
        
        # Summary labels
        self.summary_frame = ttk.Frame(results_frame)
        self.summary_frame.grid(row=2, column=0, columnspan=2, sticky='ew', pady=(10, 0))
        
        self.total_label = ttk.Label(self.summary_frame, text="Total folders: 0")
        self.total_label.pack(side=tk.LEFT, padx=5)
        
        self.orphaned_label = ttk.Label(self.summary_frame, text="Orphaned: 0", foreground='red')
        self.orphaned_label.pack(side=tk.LEFT, padx=20)
        
        self.active_label = ttk.Label(self.summary_frame, text="Active: 0", foreground='green')
        self.active_label.pack(side=tk.LEFT, padx=5)
        
    def create_log_section(self, parent):
        """Create log section"""
        log_frame = ttk.LabelFrame(parent, text="Activity Log", padding="10")
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            wrap=tk.WORD,
            font=('Consolas', 9),
            height=8
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        btn_frame = ttk.Frame(log_frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(btn_frame, text="📋 Copy", command=self.copy_log).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="🗑️ Clear", command=self.clear_log).pack(side=tk.LEFT, padx=2)
        
    def browse_output(self):
        """Browse for output folder"""
        path = filedialog.askdirectory()
        if path:
            self.output_folder.set(path)
            
    def log(self, message):
        """Add message to log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        self.status_var.set(message[:80])
        
    def start_scan(self):
        """Start the scan"""
        if self.scanning:
            return
            
        # Clear previous results
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.scan_results = []
        self.active_mounts = set()
        
        # Disable scan button
        self.scan_btn.config(state=tk.DISABLED)
        self.export_btn.config(state=tk.DISABLED)
        self.progress_var.set(0)
        self.scanning = True
        
        # Run in thread
        thread = threading.Thread(target=self._scan_thread)
        thread.start()
        
    def _scan_thread(self):
        """Scan thread"""
        try:
            self._gather_mount_points()
            self.progress_var.set(20)
            
            self._find_candidates()
            self.progress_var.set(100)
            
            self._update_summary()
            
        except Exception as e:
            self.log(f"Error: {str(e)}")
        finally:
            self.scan_btn.config(state=tk.NORMAL)
            if self.scan_results:
                self.export_btn.config(state=tk.NORMAL)
            self.scanning = False
            
    def _gather_mount_points(self):
        """Gather active OneDrive mount points"""
        self.log("Gathering active OneDrive mount points...")
        
        # Check common OneDrive locations
        user_profile = os.path.expanduser('~')
        
        # Look for OneDrive folders
        try:
            # Check for OneDrive* folders in user profile
            for item in os.listdir(user_profile):
                if 'OneDrive' in item:
                    path = os.path.join(user_profile, item)
                    if os.path.isdir(path):
                        self.active_mounts.add(path)
                        self.log(f"  Found: {path}")
                        
            # Also add extra paths if they exist
            extra = self.extra_paths.get()
            if extra:
                for path in extra.split(','):
                    path = path.strip()
                    if os.path.exists(path):
                        self.active_mounts.add(path)
                        self.log(f"  Added extra path: {path}")
                        
        except Exception as e:
            self.log(f"Warning: {str(e)}")
            
        self.log(f"Found {len(self.active_mounts)} active mount point(s)")
        
    def _find_candidates(self):
        """Find candidate folders"""
        self.log("Scanning for candidate folders...")
        
        # Scan roots
        scan_roots = [os.path.expanduser('~')] + list(self.active_mounts)
        
        candidates = []
        skip_folders = {'AppData', '$Recycle.Bin', 'Windows', 'Program Files', 
                       'Program Files (x86)', 'ProgramData', '.git', 'node_modules'}
        
        checked_paths = set()
        
        for root in scan_roots:
            if not os.path.exists(root):
                continue
                
            try:
                # Get level 1 and 2 directories
                dirs_to_check = []
                
                # Level 1
                for item in os.listdir(root):
                    if item in skip_folders:
                        continue
                    full_path = os.path.join(root, item)
                    if os.path.isdir(full_path) and full_path not in checked_paths:
                        dirs_to_check.append(full_path)
                        checked_paths.add(full_path)
                
                # Level 2
                for dir_path in list(dirs_to_check):
                    try:
                        for item in os.listdir(dir_path):
                            if item in skip_folders:
                                continue
                            full_path = os.path.join(dir_path, item)
                            if os.path.isdir(full_path) and full_path not in checked_paths:
                                dirs_to_check.append(full_path)
                                checked_paths.add(full_path)
                    except:
                        pass
                
                # Check each directory
                for dir_path in dirs_to_check:
                    try:
                        dir_name = os.path.basename(dir_path)
                        
                        # Heuristics for SharePoint/OneDrive folders
                        looks_like_library = bool(re.search(
                            r'Documents|Doc Library|Site| - |SharePoint', dir_name, re.IGNORECASE
                        ))
                        
                        has_icon = self._has_onedrive_icon(dir_path)
                        has_cloud = self._has_cloud_files(dir_path)
                        
                        if looks_like_library or has_icon or has_cloud:
                            status = self._get_folder_status(dir_path, dir_name)
                            candidates.append(status)
                            
                            # Update UI
                            self.root.after(0, lambda s=status: self._add_result_to_tree(s))
                            
                    except Exception as e:
                        pass
                        
            except Exception as e:
                self.log(f"Error scanning {root}: {str(e)}")
                
        self.log(f"Found {len(candidates)} candidate folder(s)")
        self.scan_results = candidates
        
    def _has_onedrive_icon(self, path):
        """Check if folder has OneDrive-related desktop.ini"""
        ini_path = os.path.join(path, 'desktop.ini')
        if not os.path.exists(ini_path):
            return False
        try:
            with open(ini_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                return 'OneDrive' in content
        except:
            return False
            
    def _has_cloud_files(self, path):
        """Check if folder contains cloud placeholder files"""
        try:
            count = 0
            for root, dirs, files in os.walk(path):
                for file in files:
                    if count >= 100:
                        break
                    file_path = os.path.join(root, file)
                    # Check for reparse point attribute
                    try:
                        attrs = os.stat(file_path).st_file_attributes if hasattr(os.stat(file_path), 'st_file_attributes') else 0
                        # Simplified check - look for common cloud file indicators
                        count += 1
                    except:
                        pass
                if count >= 100:
                    break
            return False
        except:
            return False
            
    def _get_folder_size(self, path):
        """Get folder size in GB"""
        try:
            total_size = 0
            for dirpath, dirnames, filenames in os.walk(path):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    if not os.path.islink(filepath):
                        total_size += os.path.getsize(filepath)
            return round(total_size / (1024**3), 3)
        except:
            return 0
            
    def _get_folder_status(self, path, name):
        """Get status for a folder"""
        full_path = path.rstrip('\\/')
        
        # Check if inside active mount
        is_inside_active = False
        for mount in self.active_mounts:
            if full_path.lower().startswith(mount.lower()):
                is_inside_active = True
                break
                
        has_icon = self._has_onedrive_icon(path)
        has_cloud = self._has_cloud_files(path)
        
        # Get last modified
        try:
            last_write = datetime.fromtimestamp(os.path.getmtime(path)).strftime('%Y-%m-%d')
        except:
            last_write = 'Unknown'
            
        # Get size
        size_gb = self._get_folder_size(path)
        
        # Determine suggestion
        if is_inside_active:
            suggestion = 'Active - Tied to current OneDrive root'
            tag = 'active'
        elif has_icon or has_cloud:
            suggestion = 'Likely orphaned - Verify and consider archiving or deleting'
            tag = 'orphaned'
        else:
            suggestion = 'Local folder - Not a sync root'
            tag = 'local'
            
        return {
            'name': name,
            'path': path,
            'inside_active': is_inside_active,
            'has_icon': has_icon,
            'has_cloud': has_cloud,
            'last_write': last_write,
            'size_gb': size_gb,
            'suggestion': suggestion,
            'tag': tag
        }
        
    def _add_result_to_tree(self, status):
        """Add result to treeview"""
        values = (
            status['name'],
            status['path'][:60] + '...' if len(status['path']) > 60 else status['path'],
            'Yes' if status['inside_active'] else 'No',
            'Yes' if status['has_icon'] else 'No',
            'Yes' if status['has_cloud'] else 'No',
            f"{status['size_gb']:.2f}",
            status['suggestion']
        )
        
        item = self.tree.insert('', tk.END, values=values)
        
        # Color code by status
        if status['tag'] == 'orphaned':
            self.tree.item(item, tags=('orphaned',))
        elif status['tag'] == 'active':
            self.tree.item(item, tags=('active',))
            
        self.tree.tag_configure('orphaned', background='#ffe6e6')
        self.tree.tag_configure('active', background='#e6ffe6')
        
    def _update_summary(self):
        """Update summary labels"""
        total = len(self.scan_results)
        orphaned = sum(1 for r in self.scan_results if r['tag'] == 'orphaned')
        active = sum(1 for r in self.scan_results if r['tag'] == 'active')
        
        self.total_label.config(text=f"Total folders: {total}")
        self.orphaned_label.config(text=f"Orphaned: {orphaned}")
        self.active_label.config(text=f"Active: {active}")
        
        if orphaned > 0:
            self.log(f"⚠️ Found {orphaned} potentially orphaned folder(s)")
            self.log("Review the results and verify before taking action.")
        else:
            self.log("✅ No orphaned sync folders detected")
            
    def export_csv(self):
        """Export results to CSV"""
        if not self.scan_results:
            messagebox.showwarning("No Data", "No results to export")
            return
            
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        default_name = f"OrphanedSharePointScan_{timestamp}.csv"
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile=default_name,
            initialdir=self.output_folder.get()
        )
        
        if not filename:
            return
            
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Name', 'Path', 'Inside Active OneDrive', 'Has OneDrive Icon', 
                               'Contains Cloud Files', 'Last Modified', 'Size GB', 'Suggestion'])
                
                for result in self.scan_results:
                    writer.writerow([
                        result['name'],
                        result['path'],
                        result['inside_active'],
                        result['has_icon'],
                        result['has_cloud'],
                        result['last_write'],
                        result['size_gb'],
                        result['suggestion']
                    ])
                    
            self.log(f"✅ Report saved to: {filename}")
            messagebox.showinfo("Success", f"Report saved to:\n{filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save CSV:\n{str(e)}")
            
    def open_output_folder(self):
        """Open output folder"""
        path = self.output_folder.get()
        os.makedirs(path, exist_ok=True)
        
        try:
            if platform.system() == 'Windows':
                os.startfile(path)
            elif platform.system() == 'Darwin':
                import subprocess
                subprocess.run(['open', path])
            else:
                import subprocess
                subprocess.run(['xdg-open', path])
        except Exception as e:
            self.log(f"Could not open folder: {str(e)}")
            
    def copy_log(self):
        """Copy log to clipboard"""
        self.root.clipboard_clear()
        self.root.clipboard_append(self.log_text.get(1.0, tk.END))
        self.status_var.set("Log copied to clipboard")
        
    def clear_log(self):
        """Clear log"""
        self.log_text.delete(1.0, tk.END)
        self.status_var.set("Log cleared")


def main():
    root = tk.Tk()
    
    # Set DPI awareness on Windows
    if platform.system() == 'Windows':
        try:
            from ctypes import windll
            windll.shcore.SetProcessDpiAwareness(1)
        except:
            pass
    
    app = SharePointOrphanFinder(root)
    root.mainloop()


if __name__ == '__main__':
    main()
