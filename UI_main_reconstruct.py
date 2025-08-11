import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import struct
import hashlib
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import os
from datetime import datetime

class ICCProfileInspector:
    def __init__(self, root):
        self.root = root
        self.root.title("ICC Profile Inspector")
        self.root.geometry("1200x800")
        
        

        # Profile data storage
        self.profile_data = {
            'header_raw': None,
            'header_parsed': {},
            'tag_count_var': None,
            'tag_entries_raw': [],
            'tags_table_raw': None,
            'tags_raw': None,
            'tags_parsed': {},
        }
        
        self.data = None
        self.file_path = None
        
        self.setup_ui()
        
    def setup_ui(self):
        # Create main menu
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open Profile", command=self.open_profile)
        file_menu.add_command(label="Save Reconstructed", command=self.save_reconstructed)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # File selection frame
        self.create_file_frame()
        
        # Header tab
        self.create_header_tab()
        
        # Tags tab
        self.create_tags_tab()
        
        # Visualization tab
        self.create_visualization_tab()
        
    def create_file_frame(self):
        # File selection frame at the top
        file_frame = tk.Frame(self.root)
        file_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(file_frame, text="Profile File:", font=('Arial', 12, 'bold')).pack(side=tk.LEFT, padx=5)
        
        self.file_path_var = tk.StringVar()
        tk.Entry(file_frame, textvariable=self.file_path_var, width=60, state='readonly', font=('Arial', 12)).pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        tk.Button(file_frame, text="Browse", command=self.open_profile, font=('Arial', 12)).pack(side=tk.RIGHT, padx=5, pady=5)
        tk.Button(file_frame, text="Load", command=self.load_profile, font=('Arial', 12)).pack(side=tk.RIGHT, padx=5, pady=5)

    def create_header_tab(self):
        self.header_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.header_frame, text="Header")
        
        # Create scrollable frame
        canvas = tk.Canvas(self.header_frame)
        scrollbar = ttk.Scrollbar(self.header_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Header raw data display
        raw_frame = ttk.LabelFrame(scrollable_frame, text="Raw Header Data (Hex)")
        raw_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.header_raw_text = scrolledtext.ScrolledText(raw_frame, height=8, font=('Courier', 12))
        self.header_raw_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Header information display
        info_frame = ttk.LabelFrame(scrollable_frame, text="Header Information")
        info_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Create header fields
        self.header_fields = {}
        fields = [
            ("Profile Size", "profile_size"),
            ("CMM Type", "cmm_type"),
            ("Profile Version", "profile_version"),
            ("Device Class", "device_class"),
            ("Color Space", "color_space"),
            ("PCS", "profile_connection_space"),
            ("Date Time", "date_time"),
            ("Profile Signature", "profile_file_signature(magic)"),
            ("Primary Platform", "primary_platform"),
            ("Flags", "flags"),
            ("Device Manufacturer", "device_manufacturer"),
            ("Device Model", "device_model"),
            ("Device Attributes", "device_attributes"),
            ("Rendering Intent", "rendering_intent"),
            ("Illuminant", "illuminant"),
            ("Profile Creator", "profile_creator"),
            ("Profile ID", "profile_id")
        ]
        
        for i, (label, key) in enumerate(fields):
            row = i // 2
            col = (i % 2) * 2
            
            tk.Label(info_frame, text=f"{label}:", font=('Arial', 12, 'bold')).grid(
                row=row, column=col, sticky='w', padx=5, pady=2
            )
            
            var = tk.StringVar()
            self.header_fields[key] = var
            tk.Entry(info_frame, textvariable=var, width=40, state='readonly').grid(
                row=row, column=col+1, sticky='ew', padx=40, pady=12
            )
        
        # Configure grid weights
        for i in range(len(fields) // 2 + 1):
            info_frame.grid_rowconfigure(i, weight=1)
        for i in range(4):
            info_frame.grid_columnconfigure(i, weight=1)
        
        # Modify header button
        modify_frame = ttk.Frame(scrollable_frame)
        modify_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Button(modify_frame, text="Modify Header", command=self.open_header_modify_dialog,
                 bg='lightblue', font=('Arial', 12, 'bold')).pack(side=tk.LEFT, padx=5)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
    def create_tags_tab(self):
        self.tags_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.tags_frame, text="Tags")
        
        # Tags table
        table_frame = ttk.LabelFrame(self.tags_frame, text="Tag Table")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Create treeview for tags
        columns = ('Signature', 'Offset', 'Size', 'Content Preview')
        self.tags_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.tags_tree.heading(col, text=col)
            self.tags_tree.column(col, width=150 if col != 'Content Preview' else 300)
        
        # Scrollbars for treeview
        v_scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tags_tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.tags_tree.xview)
        self.tags_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack treeview and scrollbars
        self.tags_tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Tag details
        details_frame = ttk.LabelFrame(self.tags_frame, text="Tag Details")
        details_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.tag_details_text = scrolledtext.ScrolledText(details_frame, height=8, font=('Courier', 12))
        self.tag_details_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Bind selection event
        self.tags_tree.bind('<<TreeviewSelect>>', self.on_tag_select)
        
        # Modify tags button
        modify_tags_frame = ttk.Frame(self.tags_frame)
        modify_tags_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Button(modify_tags_frame, text="Modify Selected Tag", command=self.open_tag_modify_dialog,
                 bg='lightgreen', font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=5)
        
    def create_visualization_tab(self):
        self.viz_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.viz_frame, text="Visualization")
        
        # Create matplotlib figure
        self.fig, ((self.ax1, self.ax2), (self.ax3, self.ax4)) = plt.subplots(2, 2, figsize=(12, 8))
        self.fig.subplots_adjust(hspace=0.4, wspace=0.4)
        self.fig.suptitle('ICC Profile Visualization')
        
        # Embed matplotlib in tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, self.viz_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
    def open_profile(self):
        file_path = filedialog.askopenfilename(
            title="Select ICC Profile",
            filetypes=[("ICC files", "*.icc *icm"), ("ICM files", "*.icm"), ("All files", "*.*")]
        )
        if file_path:
            self.file_path = file_path
            self.file_path_var.set(file_path)
            
    def load_profile(self):
        if not self.file_path:
            messagebox.showerror("Error", "Please select a profile file first.")
            return
            
        try:
            self.initialize_header()
            self.decode_header()
            self.initialize_tag_table()
            self.decode_tag_table()
            self.initialize_tag_content()
            self.decode_tag_content()
            self.update_displays()
            messagebox.showinfo("Success", "Profile loaded successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load profile: {str(e)}")
            
    def initialize_header(self):
        with open(self.file_path, 'rb') as file:
            self.data = bytearray(file.read())
        self.profile_data['header_raw'] = self.data[:128]
        
    def decode_header(self):
        header_raw = self.profile_data['header_raw']
        parsed = self.profile_data['header_parsed']
        
        parsed['profile_size'] = struct.unpack('>I', header_raw[0:4])[0]
        parsed['cmm_type'] = header_raw[4:8].decode('utf-8', errors='ignore')
        parsed['profile_version'] = header_raw[8:12].hex().upper()
        parsed['device_class'] = header_raw[12:16].decode('utf-8', errors='ignore')
        parsed['color_space'] = header_raw[16:20].decode('utf-8', errors='ignore')
        parsed['profile_connection_space'] = header_raw[20:24].decode('utf-8', errors='ignore')
        
        parsed['date_time'] = {
            'year': int.from_bytes(header_raw[24:26], 'big'),
            'month': int.from_bytes(header_raw[26:28], 'big'),
            'day': int.from_bytes(header_raw[28:30], 'big'),
            'hour': int.from_bytes(header_raw[30:32], 'big'),
            'minute': int.from_bytes(header_raw[32:34], 'big'),
            'second': int.from_bytes(header_raw[34:36], 'big')
        }
        
        parsed['profile_file_signature(magic)'] = header_raw[36:40].decode('utf-8', errors='ignore')
        parsed['primary_platform'] = header_raw[40:44].decode('utf-8', errors='ignore')
        parsed['flags'] = header_raw[44:48]
        parsed['device_manufacturer'] = header_raw[48:52].decode('utf-8', errors='ignore')
        parsed['device_model'] = header_raw[52:56].decode('utf-8', errors='ignore')
        parsed['device_attributes'] = header_raw[56:64]
        parsed['rendering_intent'] = struct.unpack('>I', header_raw[64:68])[0]
        
        parsed['illuminant'] = {
            'X': struct.unpack('>I', header_raw[68:72])[0] / 65536.0,
            'Y': struct.unpack('>I', header_raw[72:76])[0] / 65536.0,
            'Z': struct.unpack('>I', header_raw[76:80])[0] / 65536.0
        }
        
        parsed['profile_creator'] = header_raw[80:84].decode('utf-8', errors='ignore')
        parsed['profile_id'] = header_raw[84:100].hex().upper()
        
    def initialize_tag_table(self):
        self.profile_data['tag_count_var'] = struct.unpack('>I', self.data[128:132])[0]
        self.profile_data['tags_table_raw'] = self.data[128:132 + self.profile_data['tag_count_var'] * 12]
        
    def decode_tag_table(self):
        self.profile_data['tag_entries_raw'] = []
        for i in range(self.profile_data['tag_count_var']):
            start = 4 + i * 12
            tag_entry = self.profile_data['tags_table_raw'][start:start+12]
            tag_signature = tag_entry[:4]
            tag_offset = struct.unpack('>I', tag_entry[4:8])[0]
            tag_size = struct.unpack('>I', tag_entry[8:12])[0]
            self.profile_data['tag_entries_raw'].append({
                'signature': tag_signature,
                'offset': tag_offset,
                'size': tag_size
            })
            
    def initialize_tag_content(self):
        for tag in self.profile_data['tag_entries_raw']:
            tag_signature_str = tag['signature'].decode('utf-8', errors='ignore')
            tag_size = tag['size']
            tag_offset = tag['offset']
            
            tag_content_raw = self.data[tag['offset']:tag['offset'] + tag['size']]
            
            self.profile_data['tags_parsed'][tag_signature_str] = {
                'raw_data': tag_content_raw,
                'parsed_data': None,
                'new_size': tag_size,
                'new_offset': tag_offset
            }
            
    def decode_tag_content(self):
        for tag in self.profile_data['tag_entries_raw']:
            tag_signature_str = tag['signature'].decode('utf-8', errors='ignore')
            raw_data = self.profile_data['tags_parsed'][tag_signature_str]['raw_data']
            
            # Decode different tag types based on main_reconstruct.py logic
            if tag_signature_str in ['cprt']:
                self.profile_data['tags_parsed'][tag_signature_str]['parsed_data'] = raw_data[8:].decode('utf-8', errors='ignore')
            elif tag_signature_str in ['desc', 'dmnd', 'dmdd']:
                ascii_name_count = struct.unpack('>I', raw_data[8:12])[0]
                ascii_names = raw_data[12:12 + ascii_name_count].decode('ascii', errors='ignore')
                self.profile_data['tags_parsed'][tag_signature_str]['parsed_data'] = ascii_names
            elif tag_signature_str in ['rXYZ', 'gXYZ', 'bXYZ', 'wtpt', 'bkpt']:
                val_x = struct.unpack('>i', raw_data[8:12])[0] / 65536.0
                val_y = struct.unpack('>i', raw_data[12:16])[0] / 65536.0
                val_z = struct.unpack('>i', raw_data[16:20])[0] / 65536.0
                val_x = round(val_x, 5)
                val_y = round(val_y, 5)
                val_z = round(val_z, 5)
                val_x_xyz = round(val_x / (val_x + val_y + val_z) if (val_x + val_y + val_z) != 0 else 0, 6)
                val_y_xyz = round(val_y / (val_x + val_y + val_z) if (val_x + val_y + val_z) != 0 else 0, 6)
                self.profile_data['tags_parsed'][tag_signature_str]['parsed_data'] = {
                    'X': val_x,
                    'Y': val_y,
                    'Z': val_z,
                    'x': val_x_xyz,
                    'y': val_y_xyz,
                }
            elif tag_signature_str in ['lumi']:
                self.profile_data['tags_parsed'][tag_signature_str]['parsed_data'] = struct.unpack('>i', raw_data[12:16])[0] / 65536.0
            elif tag_signature_str in ['chad']:
                chad_data = []
                for i in range(8, len(raw_data), 4):
                    if i + 4 <= len(raw_data):
                        val = struct.unpack('>i', raw_data[i:i + 4])[0] / 65536.0
                        val = round(val, 5)
                        chad_data.append(val)
                self.profile_data['tags_parsed'][tag_signature_str]['parsed_data'] = chad_data
            elif tag_signature_str in ['meas']:
                val_x = struct.unpack('>i', raw_data[12:16])[0] / 65536.0
                val_y = struct.unpack('>i', raw_data[16:20])[0] / 65536.0
                val_z = struct.unpack('>i', raw_data[20:24])[0] / 65536.0
                val_flare = struct.unpack('>I', raw_data[28:32])[0] / 65536.0
                self.profile_data['tags_parsed'][tag_signature_str]['parsed_data'] = {
                    'standard observer': struct.unpack('>I', raw_data[8:12])[0],
                    'X': round(val_x, 5),
                    'Y': round(val_y, 5),
                    'Z': round(val_z, 5),
                    'measurement geometry': struct.unpack('>I', raw_data[24:28])[0],
                    'measurement flare': round(val_flare, 5),
                    'standard illuminant': struct.unpack('>I', raw_data[32:36])[0],
                }
            elif tag_signature_str in ['rTRC', 'gTRC', 'bTRC']:
                if len(raw_data) >= 12:
                    if raw_data[8:12] == b'\x00\x00\x00\x00':
                        self.profile_data['tags_parsed'][tag_signature_str]['parsed_data'] = {'type': 'linear'}
                    elif raw_data[8:12] == b'\x00\x00\x00\x01':
                        gamma = struct.unpack('>H', raw_data[12:14])[0] / 65536.0
                        self.profile_data['tags_parsed'][tag_signature_str]['parsed_data'] = {'type': 'gamma', 'gamma': gamma}
                    elif len(raw_data) > 12:
                        num_entries = struct.unpack('>I', raw_data[8:12])[0]
                        if num_entries >= 2 and 12 + num_entries * 2 <= len(raw_data):
                            table = struct.unpack('>' + 'H' * num_entries, raw_data[12:12 + num_entries * 2])
                            self.profile_data['tags_parsed'][tag_signature_str]['parsed_data'] = {'type': 'table', 'entries': num_entries, 'table': table}
                
    def update_displays(self):
        self.update_header_display()
        self.update_tags_display()
        self.update_visualization()
        
    def update_header_display(self):
        # Update raw header display
        self.header_raw_text.delete(1.0, tk.END)
        header_raw = self.profile_data['header_raw']
        for i in range(0, len(header_raw), 16):
            hex_line = " ".join(f"{b:02X}" for b in header_raw[i:i+16])
            self.header_raw_text.insert(tk.END, f"{i:04X}: {hex_line}\n")
            
        # Update header fields
        parsed = self.profile_data['header_parsed']
        
        self.header_fields['profile_size'].set(f"{parsed['profile_size']} bytes")
        self.header_fields['cmm_type'].set(parsed['cmm_type'])
        self.header_fields['profile_version'].set(parsed['profile_version'])
        
        device_class_names = {
            'scnr': 'input', 'mntr': 'display', 'prtr': 'output',
            'link': 'device link', 'spac': 'colorspace conversion',
            'abst': 'abstract', 'nmcl': 'named color'
        }
        self.header_fields['device_class'].set(
            device_class_names.get(parsed['device_class'], 'unknown')
        )
        
        self.header_fields['color_space'].set(parsed['color_space'])
        self.header_fields['profile_connection_space'].set(parsed['profile_connection_space'])
        
        dt = parsed['date_time']
        date_str = f"{dt['year']:04d}/{dt['month']:02d}/{dt['day']:02d} {dt['hour']:02d}:{dt['minute']:02d}:{dt['second']:02d}"
        self.header_fields['date_time'].set(date_str)
        
        self.header_fields['profile_file_signature(magic)'].set(parsed['profile_file_signature(magic)'])
        
        platform_names = {
            'APPL': 'Apple Computer', 'MSFT': 'Microsoft',
            'SGI': 'Silicon Graphics', 'SUNW': 'Sun Microsystems'
        }
        platform_str = f"{parsed['primary_platform']} ({platform_names.get(parsed['primary_platform'], 'unknown')})"
        self.header_fields['primary_platform'].set(platform_str)
        
        flags = parsed['flags']
        flags_str = f"{'embedded' if (flags[0] & 0x01) else 'not embedded'}, {'independent' if not (flags[0] & 0x02) else 'not independent'}"
        self.header_fields['flags'].set(flags_str)
        
        self.header_fields['device_manufacturer'].set(parsed['device_manufacturer'])
        self.header_fields['device_model'].set(parsed['device_model'])
        
        attrs = parsed['device_attributes']
        attrs_str = f"{'transparent' if (attrs[0] & 0x01) else 'reflective'}, {'matte' if (attrs[0] & 0x02) else 'glossy'}, {'negative' if (attrs[0] & 0x04) else 'positive'}, {'black and white' if (attrs[0] & 0x08) else 'color'}"
        self.header_fields['device_attributes'].set(attrs_str)
        
        intent_names = {
            0: 'Perceptual', 1: 'Media-Relative Colorimetric',
            2: 'Saturation', 3: 'ICC-Absolute Colorimetric'
        }
        self.header_fields['rendering_intent'].set(
            intent_names.get(parsed['rendering_intent'], 'unknown')
        )
        
        illuminant = parsed['illuminant']
        illuminant_str = f"X={illuminant['X']:.5f}, Y={illuminant['Y']:.5f}, Z={illuminant['Z']:.5f}"
        self.header_fields['illuminant'].set(illuminant_str)
        
        self.header_fields['profile_creator'].set(parsed['profile_creator'])
        
        profile_id = parsed['profile_id']
        id_formatted = '-'.join([profile_id[i:i+8] for i in range(0, len(profile_id), 8)])
        self.header_fields['profile_id'].set(id_formatted)
        
    def update_tags_display(self):
        # Clear existing items
        for item in self.tags_tree.get_children():
            self.tags_tree.delete(item)
            
        # Add tag entries
        for tag in self.profile_data['tag_entries_raw']:
            signature = tag['signature'].decode('utf-8', errors='ignore')
            offset = tag['offset']
            size = tag['size']
            
            # Get content preview
            if signature in self.profile_data['tags_parsed']:
                parsed_data = self.profile_data['tags_parsed'][signature]['parsed_data']
                if isinstance(parsed_data, str):
                    preview = parsed_data[:50] + "..." if len(parsed_data) > 50 else parsed_data
                elif isinstance(parsed_data, dict):
                    preview = str(parsed_data)[:50] + "..." if len(str(parsed_data)) > 50 else str(parsed_data)
                elif isinstance(parsed_data, list):
                    preview = str(parsed_data)[:50] + "..." if len(str(parsed_data)) > 50 else str(parsed_data)
                else:
                    preview = "Binary data"
            else:
                preview = "Not parsed"
                
            self.tags_tree.insert('', 'end', values=(signature, offset, size, preview))
            
    def update_visualization(self):
        # Clear previous plots
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
            ax.clear()
        
        # Plot 1: Chromaticity diagram
        self.ax1.set_title('Chromaticity Diagram')
        self.ax1.set_xlabel('x')
        self.ax1.set_ylabel('y')
        self.ax1.set_xlim(0, 1)
        self.ax1.set_ylim(0, 1)
        self.ax1.grid(True)
        
        # Plot XYZ tags if available
        xyz_tags = ['rXYZ', 'gXYZ', 'bXYZ', 'wtpt', 'bkpt']
        colors = ['red', 'green', 'blue', 'white', 'black']
        
        for tag, color in zip(xyz_tags, colors):
            if tag in self.profile_data['tags_parsed']:
                data = self.profile_data['tags_parsed'][tag]['parsed_data']
                if isinstance(data, dict) and 'x' in data and 'y' in data:
                    dx,dy = (data['x'], data['y'])
                    if dx < 0:
                        dx = 0
                    elif dx > 1:
                        dx = 1
                    else:
                        pass
                    if dy < 0:
                        dy = 0
                    elif dy > 1:
                        dy = 1
                    else:
                        pass
                    
                    self.ax1.plot(dx, dy, 'o', color=color, markersize=8, label=tag, markeredgecolor='black')
        
        self.ax1.legend()
        
        # Plot 2-4: TRC curves
        trc_tags = ['rTRC', 'gTRC', 'bTRC']
        axes = [self.ax2, self.ax3, self.ax4]
        colors = ['red', 'green', 'blue']
        
        for i, (tag, ax, color) in enumerate(zip(trc_tags, axes, colors)):
            ax.set_title(f'{tag} Curve')
            ax.set_xlabel('Input')
            ax.set_ylabel('Output')
            ax.set_xlim(0, 65536)
            ax.set_ylim(0, 65536)
            ax.grid(True)
            
            if tag in self.profile_data['tags_parsed']:
                parsed_data = self.profile_data['tags_parsed'][tag]['parsed_data']
                if isinstance(parsed_data, dict):
                    if parsed_data.get('type') == 'linear':
                        x = np.linspace(0, 65536, 100)
                        y = x
                        ax.plot(x, y, color=color, label='Linear')
                    elif parsed_data.get('type') == 'gamma':
                        gamma = parsed_data['gamma']
                        x = np.linspace(0, 65536, 100)
                        y = np.power(x / 65536.0, gamma) * 65536
                        ax.plot(x, y, color=color, label=f'Gamma={gamma:.3f}')
                    elif parsed_data.get('type') == 'table':
                        num_entries = parsed_data['entries']
                        table = parsed_data['table']
                        x = np.linspace(0, 65536, num_entries)
                        y = np.array(table)
                        ax.plot(x, y, color=color, label='Table')
            
            ax.legend()
        
        self.canvas.draw()
        
    def on_tag_select(self, event):
        selection = self.tags_tree.selection()
        if selection:
            item = self.tags_tree.item(selection[0])
            signature = item['values'][0]
            
            # Display tag details
            self.tag_details_text.delete(1.0, tk.END)
            
            if signature in self.profile_data['tags_parsed']:
                tag_data = self.profile_data['tags_parsed'][signature]
                
                self.tag_details_text.insert(tk.END, f"Tag: {signature}\n")
                self.tag_details_text.insert(tk.END, f"Size: {len(tag_data['raw_data'])} bytes\n")
                if len(tag_data['raw_data']) >= 4:
                    self.tag_details_text.insert(tk.END, f"Type: {tag_data['raw_data'][:4].decode('utf-8', errors='ignore')}\n\n")
                
                if tag_data['parsed_data']:
                    self.tag_details_text.insert(tk.END, "Parsed Data:\n")
                    if isinstance(tag_data['parsed_data'], dict):
                        for key, value in tag_data['parsed_data'].items():
                            self.tag_details_text.insert(tk.END, f"  {key}: {value}\n")
                    elif isinstance(tag_data['parsed_data'], list):
                        for i, value in enumerate(tag_data['parsed_data']):
                            self.tag_details_text.insert(tk.END, f"  [{i}]: {value}\n")
                    else:
                        self.tag_details_text.insert(tk.END, f"{tag_data['parsed_data']}\n")
                
                self.tag_details_text.insert(tk.END, "\nRaw Data (first 128 bytes):\n")
                raw_data = tag_data['raw_data'][:128]
                for i in range(0, len(raw_data), 16):
                    hex_line = " ".join(f"{b:02X}" for b in raw_data[i:i+16])
                    self.tag_details_text.insert(tk.END, f"{i:04X}: {hex_line}\n")
                    
    def open_header_modify_dialog(self):
        if not self.profile_data['header_parsed']:
            messagebox.showerror("Error", "No profile loaded.")
            return
            
        # Create modify dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Modify Header")
        dialog.geometry("800x600")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Create notebook for different header sections
        notebook = ttk.Notebook(dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Basic info tab
        basic_frame = ttk.Frame(notebook)
        notebook.add(basic_frame, text="Basic Info")
        
        # Create input fields for basic header info
        fields = {}
        
        # CMM Type
        tk.Label(basic_frame, text="CMM Type (4 chars):", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky='w', padx=5, pady=5)
        fields['cmm_type'] = tk.StringVar(value=self.profile_data['header_parsed']['cmm_type'])
        tk.Entry(basic_frame, textvariable=fields['cmm_type'], width=10).grid(row=0, column=1, sticky='w', padx=5, pady=5)
        
        # Profile Version
        tk.Label(basic_frame, text="Profile Version (hex):", font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky='w', padx=5, pady=5)
        fields['profile_version'] = tk.StringVar(value=self.profile_data['header_parsed']['profile_version'])
        tk.Entry(basic_frame, textvariable=fields['profile_version'], width=10).grid(row=1, column=1, sticky='w', padx=5, pady=5)
        
        # Primary Platform
        tk.Label(basic_frame, text="Primary Platform (4 chars):", font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky='w', padx=5, pady=5)
        fields['primary_platform'] = tk.StringVar(value=self.profile_data['header_parsed']['primary_platform'])
        platform_combo = ttk.Combobox(basic_frame, textvariable=fields['primary_platform'], values=['APPL', 'MSFT', 'SGI ', 'SUNW'], width=8)
        platform_combo.grid(row=2, column=1, sticky='w', padx=5, pady=5)
        
        # Device Manufacturer
        tk.Label(basic_frame, text="Device Manufacturer (4 chars):", font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky='w', padx=5, pady=5)
        fields['device_manufacturer'] = tk.StringVar(value=self.profile_data['header_parsed']['device_manufacturer'])
        tk.Entry(basic_frame, textvariable=fields['device_manufacturer'], width=10).grid(row=3, column=1, sticky='w', padx=5, pady=5)
        
        # Device Model
        tk.Label(basic_frame, text="Device Model (4 chars):", font=('Arial', 10, 'bold')).grid(row=4, column=0, sticky='w', padx=5, pady=5)
        fields['device_model'] = tk.StringVar(value=self.profile_data['header_parsed']['device_model'])
        tk.Entry(basic_frame, textvariable=fields['device_model'], width=10).grid(row=4, column=1, sticky='w', padx=5, pady=5)
        
        # Profile Creator
        tk.Label(basic_frame, text="Profile Creator (4 chars):", font=('Arial', 10, 'bold')).grid(row=5, column=0, sticky='w', padx=5, pady=5)
        fields['profile_creator'] = tk.StringVar(value=self.profile_data['header_parsed']['profile_creator'])
        tk.Entry(basic_frame, textvariable=fields['profile_creator'], width=10).grid(row=5, column=1, sticky='w', padx=5, pady=5)
        
        # Rendering Intent
        tk.Label(basic_frame, text="Rendering Intent:", font=('Arial', 10, 'bold')).grid(row=6, column=0, sticky='w', padx=5, pady=5)
        fields['rendering_intent'] = tk.IntVar(value=self.profile_data['header_parsed']['rendering_intent'])
        intent_combo = ttk.Combobox(basic_frame, textvariable=fields['rendering_intent'], 
                                   values=[0, 1, 2, 3], width=8)
        intent_combo.grid(row=6, column=1, sticky='w', padx=5, pady=5)
        
        # Flags and Attributes tab
        flags_frame = ttk.Frame(notebook)
        notebook.add(flags_frame, text="Flags & Attributes")
        
        # Profile Flags
        tk.Label(flags_frame, text="Profile Flags:", font=('Arial', 12, 'bold')).grid(row=0, column=0, columnspan=2, sticky='w', padx=5, pady=10)
        
        flags = self.profile_data['header_parsed']['flags']
        fields['embedded'] = tk.BooleanVar(value=bool(flags[0] & 0x01))
        fields['independent'] = tk.BooleanVar(value=not bool(flags[0] & 0x02))
        
        tk.Checkbutton(flags_frame, text="Embedded", variable=fields['embedded']).grid(row=1, column=0, sticky='w', padx=20, pady=2)
        tk.Checkbutton(flags_frame, text="Independent", variable=fields['independent']).grid(row=2, column=0, sticky='w', padx=20, pady=2)
        
        # Device Attributes
        tk.Label(flags_frame, text="Device Attributes:", font=('Arial', 12, 'bold')).grid(row=3, column=0, columnspan=2, sticky='w', padx=5, pady=10)
        
        attrs = self.profile_data['header_parsed']['device_attributes']
        fields['transparent'] = tk.BooleanVar(value=bool(attrs[0] & 0x01))
        fields['matte'] = tk.BooleanVar(value=bool(attrs[0] & 0x02))
        fields['negative'] = tk.BooleanVar(value=bool(attrs[0] & 0x04))
        fields['bw'] = tk.BooleanVar(value=bool(attrs[0] & 0x08))
        
        tk.Checkbutton(flags_frame, text="Transparent (vs Reflective)", variable=fields['transparent']).grid(row=4, column=0, sticky='w', padx=20, pady=2)
        tk.Checkbutton(flags_frame, text="Matte (vs Glossy)", variable=fields['matte']).grid(row=5, column=0, sticky='w', padx=20, pady=2)
        tk.Checkbutton(flags_frame, text="Negative (vs Positive)", variable=fields['negative']).grid(row=6, column=0, sticky='w', padx=20, pady=2)
        tk.Checkbutton(flags_frame, text="Black & White (vs Color)", variable=fields['bw']).grid(row=7, column=0, sticky='w', padx=20, pady=2)
        
        # Buttons
        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        def apply_changes():
            try:
                # Validate and apply changes
                parsed = self.profile_data['header_parsed']
                
                # Basic fields
                if len(fields['cmm_type'].get()) == 4:
                    parsed['cmm_type'] = fields['cmm_type'].get()
                else:
                    raise ValueError("CMM Type must be 4 characters")
                
                version_hex = fields['profile_version'].get()
                if len(version_hex) == 8 and all(c in '0123456789abcdefABCDEF' for c in version_hex):
                    parsed['profile_version'] = version_hex.upper()
                else:
                    raise ValueError("Profile Version must be 8 hex characters")
                
                if len(fields['primary_platform'].get()) == 4:
                    parsed['primary_platform'] = fields['primary_platform'].get()
                else:
                    raise ValueError("Primary Platform must be 4 characters")
                
                if len(fields['device_manufacturer'].get()) == 4:
                    parsed['device_manufacturer'] = fields['device_manufacturer'].get()
                else:
                    raise ValueError("Device Manufacturer must be 4 characters")
                
                if len(fields['device_model'].get()) == 4:
                    parsed['device_model'] = fields['device_model'].get()
                else:
                    raise ValueError("Device Model must be 4 characters")
                
                if len(fields['profile_creator'].get()) == 4:
                    parsed['profile_creator'] = fields['profile_creator'].get()
                else:
                    raise ValueError("Profile Creator must be 4 characters")
                
                parsed['rendering_intent'] = fields['rendering_intent'].get()
                
                # Update flags
                flags = bytearray(parsed['flags'])
                if fields['embedded'].get():
                    flags[0] |= 0x01
                else:
                    flags[0] &= ~0x01
                
                if not fields['independent'].get():
                    flags[0] |= 0x02
                else:
                    flags[0] &= ~0x02
                
                parsed['flags'] = bytes(flags)
                
                # Update attributes
                attrs = bytearray(parsed['device_attributes'])
                if fields['transparent'].get():
                    attrs[0] |= 0x01
                else:
                    attrs[0] &= ~0x01
                
                if fields['matte'].get():
                    attrs[0] |= 0x02
                else:
                    attrs[0] &= ~0x02
                
                if fields['negative'].get():
                    attrs[0] |= 0x04
                else:
                    attrs[0] &= ~0x04
                
                if fields['bw'].get():
                    attrs[0] |= 0x08
                else:
                    attrs[0] &= ~0x08
                
                parsed['device_attributes'] = bytes(attrs)
                
                # Auto-update time and profile ID
                self.automodify_time()
                self.automodify_profile_id()
                
                # Repack header
                self.repack_header_raw()
                
                # Update display
                self.update_header_display()
                
                messagebox.showinfo("Success", "Header modified successfully!")
                dialog.destroy()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to modify header: {str(e)}")
        
        tk.Button(button_frame, text="Apply Changes", command=apply_changes, bg='lightblue').pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)
        
    def open_tag_modify_dialog(self):
        selection = self.tags_tree.selection()
        if not selection:
            messagebox.showerror("Error", "Please select a tag first.")
            return
            
        item = self.tags_tree.item(selection[0])
        signature = item['values'][0]
        
        if signature not in self.profile_data['tags_parsed']:
            messagebox.showerror("Error", f"Tag {signature} not found or not parsed.")
            return
        
        # Create modify dialog based on tag type
        if signature in ['desc', 'dmnd', 'dmdd']:
            self.open_text_desc_modify_dialog(signature)
        elif signature == 'cprt':
            self.open_text_modify_dialog(signature)
        elif signature in ['rXYZ', 'gXYZ', 'bXYZ', 'wtpt', 'bkpt', 'lumi']:
            self.open_xyz_modify_dialog(signature)
        elif signature == 'chad':
            self.open_chad_modify_dialog(signature)
        elif signature == 'meas':
            self.open_meas_modify_dialog(signature)
        elif signature in ['rTRC', 'gTRC', 'bTRC']:
            self.open_trc_modify_dialog(signature)
        else:
            messagebox.showinfo("Info", f"Tag {signature} modification not supported yet.")
    
    def open_text_desc_modify_dialog(self, signature):
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Modify {signature} Tag")
        dialog.geometry("500x300")
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text=f"Modify {signature} Tag", font=('Arial', 14, 'bold')).pack(pady=10)
        
        current_text = self.profile_data['tags_parsed'][signature]['parsed_data']
        tk.Label(dialog, text=f"Current Description: {current_text}").pack(pady=5)
        
        tk.Label(dialog, text="New Description:").pack(pady=5)
        text_var = tk.StringVar(value=current_text if current_text else "")
        entry = tk.Entry(dialog, textvariable=text_var, width=60)
        entry.pack(pady=5)
        
        def apply_changes():
            try:
                new_description = text_var.get()
                self.profile_data['tags_parsed'][signature]['parsed_data'] = new_description
                
                # Rebuild raw data
                new_description_with_null = new_description.encode('ascii', errors='ignore') + b'\x00'
                new_description_with_null_length = struct.pack('>I', len(new_description_with_null))
                self.profile_data['tags_parsed'][signature]['raw_data'] = (
                    signature.encode('utf-8') + b'\x00\x00\x00\x00' + new_description_with_null_length + 
                    new_description_with_null + b'\x00\x00\x00\x00' + struct.pack('>I', 0) + b'' + 
                    struct.pack('>H', 0) + struct.pack('>B', 0) + b'\x00' * 67
                )
                self.profile_data['tags_parsed'][signature]['new_size'] = len(self.profile_data['tags_parsed'][signature]['raw_data'])
                
                messagebox.showinfo("Success", f"{signature} tag modified successfully!")
                dialog.destroy()
                self.update_tags_display()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to modify tag: {str(e)}")
        
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=20)
        tk.Button(button_frame, text="Apply", command=apply_changes, bg='lightgreen').pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.RIGHT, padx=10)
    
    def open_text_modify_dialog(self, signature):
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Modify {signature} Tag")
        dialog.geometry("500x300")
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text=f"Modify {signature} Tag", font=('Arial', 14, 'bold')).pack(pady=10)
        
        current_text = self.profile_data['tags_parsed'][signature]['parsed_data']
        tk.Label(dialog, text=f"Current Text: {current_text}").pack(pady=5)
        
        tk.Label(dialog, text="New Text:").pack(pady=5)
        text_var = tk.StringVar(value=current_text if current_text else "")
        entry = tk.Entry(dialog, textvariable=text_var, width=60)
        entry.pack(pady=5)
        
        def apply_changes():
            try:
                new_text = text_var.get()
                self.profile_data['tags_parsed'][signature]['parsed_data'] = new_text
                
                # Rebuild raw data
                self.profile_data['tags_parsed'][signature]['raw_data'] = (
                    b'text' + b'\x00\x00\x00\x00' + new_text.encode('utf-8', errors='ignore') + b'\x00'
                )
                self.profile_data['tags_parsed'][signature]['new_size'] = len(self.profile_data['tags_parsed'][signature]['raw_data'])
                
                messagebox.showinfo("Success", f"{signature} tag modified successfully!")
                dialog.destroy()
                self.update_tags_display()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to modify tag: {str(e)}")
        
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=20)
        tk.Button(button_frame, text="Apply", command=apply_changes, bg='lightgreen').pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.RIGHT, padx=10)
    
    def open_xyz_modify_dialog(self, signature):
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Modify {signature} Tag")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text=f"Modify {signature} Tag", font=('Arial', 14, 'bold')).pack(pady=10)
        
        current_data = self.profile_data['tags_parsed'][signature]['parsed_data']
        
        if signature == 'lumi':
            current_val = current_data if isinstance(current_data, float) else 0.0
            tk.Label(dialog, text=f"Current Value: {current_val:.5f}").pack(pady=5)
            
            tk.Label(dialog, text="New Value:").pack(pady=5)
            val_var = tk.DoubleVar(value=current_val)
            tk.Entry(dialog, textvariable=val_var, width=20).pack(pady=5)
            
            def apply_changes():
                try:
                    new_val = val_var.get()
                    self.profile_data['tags_parsed'][signature]['parsed_data'] = new_val
                    
                    # Rebuild raw data
                    new_data = b'\x00\x00\x00\x00' + struct.pack('>i', int(new_val * 65536))
                    self.profile_data['tags_parsed'][signature]['raw_data'] = b'XYZ ' + b'\x00\x00\x00\x00' + new_data
                    
                    messagebox.showinfo("Success", f"{signature} tag modified successfully!")
                    dialog.destroy()
                    self.update_tags_display()
                    self.update_visualization()
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to modify tag: {str(e)}")
                    
        else:
            # XYZ values
            if isinstance(current_data, dict):
                current_x = current_data.get('X', 0.0)
                current_y = current_data.get('Y', 0.0)
                current_z = current_data.get('Z', 0.0)
            else:
                current_x = current_y = current_z = 0.0
                
            tk.Label(dialog, text=f"Current Values: X={current_x:.5f}, Y={current_y:.5f}, Z={current_z:.5f}").pack(pady=5)
            
            fields_frame = tk.Frame(dialog)
            fields_frame.pack(pady=10)
            
            tk.Label(fields_frame, text="X:").grid(row=0, column=0, padx=5, pady=2)
            x_var = tk.DoubleVar(value=current_x)
            tk.Entry(fields_frame, textvariable=x_var, width=15).grid(row=0, column=1, padx=5, pady=2)
            
            tk.Label(fields_frame, text="Y:").grid(row=1, column=0, padx=5, pady=2)
            y_var = tk.DoubleVar(value=current_y)
            tk.Entry(fields_frame, textvariable=y_var, width=15).grid(row=1, column=1, padx=5, pady=2)
            
            tk.Label(fields_frame, text="Z:").grid(row=2, column=0, padx=5, pady=2)
            z_var = tk.DoubleVar(value=current_z)
            tk.Entry(fields_frame, textvariable=z_var, width=15).grid(row=2, column=1, padx=5, pady=2)
            
            def apply_changes():
                try:
                    new_x = x_var.get()
                    new_y = y_var.get()
                    new_z = z_var.get()
                    
                    # Calculate chromaticity coordinates
                    total = new_x + new_y + new_z
                    if total != 0:
                        x_chrom = new_x / total
                        y_chrom = new_y / total
                    else:
                        x_chrom = y_chrom = 0
                    
                    self.profile_data['tags_parsed'][signature]['parsed_data'] = {
                        'X': round(new_x, 5),
                        'Y': round(new_y, 5),
                        'Z': round(new_z, 5),
                        'x': round(x_chrom, 6),
                        'y': round(y_chrom, 6),
                    }
                    
                    # Rebuild raw data
                    new_data = (struct.pack('>i', int(new_x * 65536)) + 
                               struct.pack('>i', int(new_y * 65536)) + 
                               struct.pack('>i', int(new_z * 65536)))
                    self.profile_data['tags_parsed'][signature]['raw_data'] = b'XYZ ' + b'\x00\x00\x00\x00' + new_data
                    
                    messagebox.showinfo("Success", f"{signature} tag modified successfully!")
                    dialog.destroy()
                    self.update_tags_display()
                    self.update_visualization()
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to modify tag: {str(e)}")
        
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=20)
        tk.Button(button_frame, text="Apply", command=apply_changes, bg='lightgreen').pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.RIGHT, padx=10)
    
    def open_chad_modify_dialog(self, signature):
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Modify {signature} Tag")
        dialog.geometry("500x400")
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text=f"Modify {signature} Tag (Chromatic Adaptation Matrix)", font=('Arial', 14, 'bold')).pack(pady=10)
        
        current_data = self.profile_data['tags_parsed'][signature]['parsed_data']
        if not isinstance(current_data, list) or len(current_data) != 9:
            current_data = [1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0]  # Identity matrix
        
        tk.Label(dialog, text="Current Matrix:").pack(pady=5)
        current_frame = tk.Frame(dialog)
        current_frame.pack(pady=5)
        
        for i in range(3):
            row_text = f"[{current_data[i*3]:.5f}  {current_data[i*3+1]:.5f}  {current_data[i*3+2]:.5f}]"
            tk.Label(current_frame, text=row_text, font=('Courier', 10)).pack()
        
        tk.Label(dialog, text="New Matrix Values:").pack(pady=(20, 5))
        
        fields_frame = tk.Frame(dialog)
        fields_frame.pack(pady=10)
        
        vars = []
        for i in range(3):
            for j in range(3):
                idx = i * 3 + j
                tk.Label(fields_frame, text=f"[{i},{j}]:").grid(row=i, column=j*2, padx=2, pady=2)
                var = tk.DoubleVar(value=current_data[idx])
                tk.Entry(fields_frame, textvariable=var, width=10).grid(row=i, column=j*2+1, padx=2, pady=2)
                vars.append(var)
        
        def apply_changes():
            try:
                new_values = [var.get() for var in vars]
                self.profile_data['tags_parsed'][signature]['parsed_data'] = new_values
                
                # Rebuild raw data
                new_data = b''.join(struct.pack('>i', int(val * 65536)) for val in new_values)
                self.profile_data['tags_parsed'][signature]['raw_data'] = b'sf32' + b'\x00\x00\x00\x00' + new_data
                
                messagebox.showinfo("Success", f"{signature} tag modified successfully!")
                dialog.destroy()
                self.update_tags_display()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to modify tag: {str(e)}")
        
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=20)
        tk.Button(button_frame, text="Apply", command=apply_changes, bg='lightgreen').pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.RIGHT, padx=10)
    
    def open_meas_modify_dialog(self, signature):
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Modify {signature} Tag")
        dialog.geometry("500x400")
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text=f"Modify {signature} Tag (Measurement)", font=('Arial', 14, 'bold')).pack(pady=10)
        
        current_data = self.profile_data['tags_parsed'][signature]['parsed_data']
        if not isinstance(current_data, dict):
            current_data = {
                'standard observer': 1,
                'X': 0.0, 'Y': 0.0, 'Z': 0.0,
                'measurement geometry': 1,
                'measurement flare': 0.0,
                'standard illuminant': 1
            }
        
        fields_frame = tk.Frame(dialog)
        fields_frame.pack(pady=10, fill=tk.BOTH, expand=True)
        
        # Standard Observer
        tk.Label(fields_frame, text="Standard Observer:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        observer_var = tk.IntVar(value=current_data.get('standard observer', 1))
        observer_combo = ttk.Combobox(fields_frame, textvariable=observer_var, 
                                     values=[0, 1, 2], width=15)
        observer_combo.grid(row=0, column=1, padx=5, pady=5)
        
        # XYZ values
        tk.Label(fields_frame, text="X:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        x_var = tk.DoubleVar(value=current_data.get('X', 0.0))
        tk.Entry(fields_frame, textvariable=x_var, width=15).grid(row=1, column=1, padx=5, pady=5)
        
        # 从第1069行继续，完成 open_meas_modify_dialog 函数
        tk.Label(fields_frame, text="Y:").grid(row=2, column=0, sticky='w', padx=5, pady=5)
        y_var = tk.DoubleVar(value=current_data.get('Y', 0.0))
        tk.Entry(fields_frame, textvariable=y_var, width=15).grid(row=2, column=1, padx=5, pady=5)
        
        tk.Label(fields_frame, text="Z:").grid(row=3, column=0, sticky='w', padx=5, pady=5)
        z_var = tk.DoubleVar(value=current_data.get('Z', 0.0))
        tk.Entry(fields_frame, textvariable=z_var, width=15).grid(row=3, column=1, padx=5, pady=5)
        
        # Measurement Geometry
        tk.Label(fields_frame, text="Measurement Geometry:").grid(row=4, column=0, sticky='w', padx=5, pady=5)
        geometry_var = tk.IntVar(value=current_data.get('measurement geometry', 1))
        geometry_combo = ttk.Combobox(fields_frame, textvariable=geometry_var, 
                                     values=[0, 1, 2], width=12)
        geometry_combo.grid(row=4, column=1, padx=5, pady=5)
        
        # Measurement Flare
        tk.Label(fields_frame, text="Measurement Flare:").grid(row=5, column=0, sticky='w', padx=5, pady=5)
        flare_var = tk.DoubleVar(value=current_data.get('measurement flare', 0.0))
        tk.Entry(fields_frame, textvariable=flare_var, width=15).grid(row=5, column=1, padx=5, pady=5)
        
        # Standard Illuminant
        tk.Label(fields_frame, text="Standard Illuminant:").grid(row=6, column=0, sticky='w', padx=5, pady=5)
        illuminant_var = tk.IntVar(value=current_data.get('standard illuminant', 1))
        illuminant_combo = ttk.Combobox(fields_frame, textvariable=illuminant_var, 
                                       values=[0, 1, 2, 3, 4, 5, 6, 7, 8], width=12)
        illuminant_combo.grid(row=6, column=1, padx=5, pady=5)
        
        def apply_changes():
            try:
                new_observer = observer_var.get()
                new_x = x_var.get()
                new_y = y_var.get()
                new_z = z_var.get()
                new_geometry = geometry_var.get()
                new_flare = flare_var.get()
                new_illuminant = illuminant_var.get()
                
                self.profile_data['tags_parsed'][signature]['parsed_data'] = {
                    'standard observer': new_observer,
                    'X': round(new_x, 5),
                    'Y': round(new_y, 5),
                    'Z': round(new_z, 5),
                    'measurement geometry': new_geometry,
                    'measurement flare': round(new_flare, 5),
                    'standard illuminant': new_illuminant,
                }
                
                # Rebuild raw data
                new_data = (struct.pack('>I', new_observer) + 
                           struct.pack('>i', int(new_x * 65536)) + 
                           struct.pack('>i', int(new_y * 65536)) + 
                           struct.pack('>i', int(new_z * 65536)) + 
                           struct.pack('>I', new_geometry) + 
                           struct.pack('>I', int(new_flare * 65536)) + 
                           struct.pack('>I', new_illuminant))
                
                self.profile_data['tags_parsed'][signature]['raw_data'] = b'meas' + b'\x00\x00\x00\x00' + new_data
                
                messagebox.showinfo("Success", f"{signature} tag modified successfully!")
                dialog.destroy()
                self.update_tags_display()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to modify tag: {str(e)}")
        
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=20)
        tk.Button(button_frame, text="Apply", command=apply_changes, bg='lightgreen').pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.RIGHT, padx=10)
    
    def open_trc_modify_dialog(self, signature):
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Modify {signature} Tag")
        dialog.geometry("500x400")
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text=f"Modify {signature} Tag (Tone Reproduction Curve)", font=('Arial', 14, 'bold')).pack(pady=10)
        
        current_data = self.profile_data['tags_parsed'][signature].get('parsed_data')
        raw_data = self.profile_data['tags_parsed'][signature]['raw_data']
        
        # Determine current TRC type
        if len(raw_data) >= 12:
            if raw_data[8:12] == b'\x00\x00\x00\x00':
                current_type = "linear"
                current_info = "Linear TRC"
            elif raw_data[8:12] == b'\x00\x00\x00\x01':
                current_type = "gamma"
                if len(raw_data) >= 14:
                    gamma = struct.unpack('>H', raw_data[12:14])[0] / 256.0
                    current_info = f"Gamma TRC (γ = {gamma:.3f})"
                else:
                    gamma = 1.0
                    current_info = "Gamma TRC (γ = 1.0)"
            else:
                current_type = "table"
                num_entries = struct.unpack('>I', raw_data[8:12])[0] if len(raw_data) >= 12 else 0
                current_info = f"Table TRC ({num_entries} entries)"
        else:
            current_type = "unknown"
            current_info = "Unknown TRC type"
            
        tk.Label(dialog, text=f"Current TRC: {current_info}").pack(pady=5)
        
        # TRC type selection
        type_frame = ttk.LabelFrame(dialog, text="TRC Type")
        type_frame.pack(fill=tk.X, padx=10, pady=10)
        
        trc_type_var = tk.StringVar(value=current_type)
        
        tk.Radiobutton(type_frame, text="Linear", variable=trc_type_var, value="linear").pack(anchor='w', padx=10, pady=2)
        tk.Radiobutton(type_frame, text="Gamma", variable=trc_type_var, value="gamma").pack(anchor='w', padx=10, pady=2)
        tk.Radiobutton(type_frame, text="Table (Custom)", variable=trc_type_var, value="table").pack(anchor='w', padx=10, pady=2)
        
        # Gamma input frame
        gamma_frame = ttk.LabelFrame(dialog, text="Gamma Value")
        gamma_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(gamma_frame, text="Gamma:").pack(side=tk.LEFT, padx=5)
        gamma_var = tk.DoubleVar(value=gamma if current_type == "gamma" else 2.2)
        gamma_entry = tk.Entry(gamma_frame, textvariable=gamma_var, width=10)
        gamma_entry.pack(side=tk.LEFT, padx=5)
        
        # Table input frame (simplified - just number of entries)
        table_frame = ttk.LabelFrame(dialog, text="Table Settings")
        table_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(table_frame, text="Number of entries:").pack(side=tk.LEFT, padx=5)
        entries_var = tk.IntVar(value=num_entries if current_type == "table" else 256)
        entries_entry = tk.Entry(table_frame, textvariable=entries_var, width=10)
        entries_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Label(table_frame, text="(Table will be linear by default)").pack(side=tk.LEFT, padx=10)
        
        def apply_changes():
            try:
                trc_type = trc_type_var.get()
                
                if trc_type == "linear":
                    # Linear TRC
                    new_raw_data = b'curv' + b'\x00\x00\x00\x00' + b'\x00\x00\x00\x00'
                    self.profile_data['tags_parsed'][signature]['parsed_data'] = {'type': 'linear'}
                    
                elif trc_type == "gamma":
                    # Gamma TRC
                    gamma_value = gamma_var.get()
                    gamma_fixed = int(gamma_value * 256)  # Convert to fixed point
                    new_raw_data = b'curv' + b'\x00\x00\x00\x00' + b'\x00\x00\x00\x01' + struct.pack('>H', gamma_fixed)
                    self.profile_data['tags_parsed'][signature]['parsed_data'] = {'type': 'gamma', 'gamma': gamma_value}
                    
                elif trc_type == "table":
                    # Table TRC (linear table as default)
                    num_entries = entries_var.get()
                    if num_entries < 2:
                        raise ValueError("Table must have at least 2 entries")
                    
                    # Create linear table
                    table_data = []
                    for i in range(num_entries):
                        value = int((i / (num_entries - 1)) * 65535)
                        table_data.append(value)
                    
                    table_bytes = struct.pack('>' + 'H' * num_entries, *table_data)
                    new_raw_data = b'curv' + b'\x00\x00\x00\x00' + struct.pack('>I', num_entries) + table_bytes
                    self.profile_data['tags_parsed'][signature]['parsed_data'] = {
                        'type': 'table', 
                        'entries': num_entries, 
                        'table': table_data
                    }
                else:
                    raise ValueError(f"Unknown TRC type: {trc_type}")
                
                self.profile_data['tags_parsed'][signature]['raw_data'] = new_raw_data
                self.profile_data['tags_parsed'][signature]['new_size'] = len(new_raw_data)
                
                messagebox.showinfo("Success", f"{signature} tag modified successfully!")
                dialog.destroy()
                self.update_tags_display()
                self.update_visualization()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to modify tag: {str(e)}")
        
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=20)
        tk.Button(button_frame, text="Apply", command=apply_changes, bg='lightgreen').pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.RIGHT, padx=10)
    
    def automodify_time(self):
        now = datetime.now()
        self.profile_data['header_parsed']['date_time'] = {
            'year': now.year,
            'month': now.month,
            'day': now.day,
            'hour': now.hour,
            'minute': now.minute,
            'second': now.second
        }
        
    def automodify_profile_id(self):
        cal_data = bytearray(self.data)
        cal_data[44:48] = b'\x00\x00\x00\x00'  # Clear flags
        cal_data[64:68] = b'\x00\x00\x00\x00'  # Clear rendering intent
        cal_data[84:100] = b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'  # Clear profile ID
        profile_id = hashlib.md5(cal_data).hexdigest().upper()
        self.profile_data['header_parsed']['profile_id'] = profile_id
        
    def repack_header_raw(self):
        new_header_raw = bytearray(self.profile_data['header_raw'])
        parsed = self.profile_data['header_parsed']
        
        # Update header fields
        new_header_raw[4:8] = parsed['cmm_type'].encode('utf-8', errors='ignore')
        new_header_raw[8:12] = bytes.fromhex(parsed['profile_version'])
        new_header_raw[24:36] = struct.pack('>HHHHHH',
            parsed['date_time']['year'],
            parsed['date_time']['month'],
            parsed['date_time']['day'],
            parsed['date_time']['hour'],
            parsed['date_time']['minute'],
            parsed['date_time']['second']
        )
        new_header_raw[40:44] = parsed['primary_platform'].encode('utf-8', errors='ignore')
        new_header_raw[44:48] = parsed['flags']
        new_header_raw[48:52] = parsed['device_manufacturer'].encode('utf-8', errors='ignore')
        new_header_raw[52:56] = parsed['device_model'].encode('utf-8', errors='ignore')
        new_header_raw[56:64] = parsed['device_attributes']
        new_header_raw[64:68] = struct.pack('>I', parsed['rendering_intent'])
        new_header_raw[80:84] = parsed['profile_creator'].encode('utf-8', errors='ignore')
        new_header_raw[84:100] = bytes.fromhex(parsed['profile_id'])
        
        self.profile_data['header_raw'] = new_header_raw
        
    def save_reconstructed(self):
        if not self.profile_data['header_raw']:
            messagebox.showerror("Error", "No profile loaded.")
            return
            
        file_path = filedialog.asksaveasfilename(
            title="Save Reconstructed Profile",
            defaultextension=".icc",
            filetypes=[("ICC files", "*.icc"), ("ICM files", "*.icm"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                # Repack everything
                self.repack_tags_table()
                self.repack_tags_raw()
                self.recalculate_profile_size()
                
                # Combine all data
                raw_data = bytearray()
                raw_data.extend(self.profile_data['header_raw'])
                raw_data.extend(self.profile_data['tags_table_raw'])
                raw_data.extend(self.profile_data['tags_raw'])
                
                # Write to file
                with open(file_path, 'wb') as file:
                    file.write(raw_data)
                    
                messagebox.showinfo("Success", f"Profile saved successfully to:\n{file_path}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save profile: {str(e)}")
    
    def repack_tags_table(self):
        tag_offset = 132 + self.profile_data['tag_count_var'] * 12
        
        for tag in self.profile_data['tag_entries_raw']:
            tag_signature_str = tag['signature'].decode('utf-8', errors='ignore')
            if tag_signature_str in self.profile_data['tags_parsed']:
                new_size = self.profile_data['tags_parsed'][tag_signature_str]['new_size']
                self.profile_data['tags_parsed'][tag_signature_str]['new_offset'] = tag_offset
                tag['size'] = new_size
                tag['offset'] = tag_offset
                
                # Add padding if needed
                if new_size % 4 != 0:
                    tag_offset += new_size + (4 - (new_size % 4))
                else:
                    tag_offset += new_size
        
        # Rebuild tag table
        new_tags_table = bytearray()
        new_tags_table.extend(struct.pack('>I', self.profile_data['tag_count_var']))
        
        for tag in self.profile_data['tag_entries_raw']:
            new_tags_table.extend(struct.pack('>4sII', tag['signature'], tag['offset'], tag['size']))
        
        self.profile_data['tags_table_raw'] = new_tags_table
    
    def repack_tags_raw(self):
        new_tags_raw = bytearray()
        
        for tag in self.profile_data['tag_entries_raw']:
            tag_signature_str = tag['signature'].decode('utf-8', errors='ignore')
            if tag_signature_str in self.profile_data['tags_parsed']:
                tag_content = self.profile_data['tags_parsed'][tag_signature_str]['raw_data']
                new_tags_raw.extend(tag_content)
                
                # Add padding if needed
                if len(tag_content) % 4 != 0:
                    new_tags_raw.extend(b'\x00' * (4 - (len(tag_content) % 4)))
        
        self.profile_data['tags_raw'] = new_tags_raw
    
    def recalculate_profile_size(self):
        total_size = len(self.profile_data['header_raw']) + len(self.profile_data['tags_table_raw']) + len(self.profile_data['tags_raw'])
        self.profile_data['header_parsed']['profile_size'] = total_size
        
        # Update size in header raw data
        header_raw = bytearray(self.profile_data['header_raw'])
        header_raw[0:4] = struct.pack('>I', total_size)
        self.profile_data['header_raw'] = header_raw

if __name__ == "__main__":
    root = tk.Tk()
    app = ICCProfileInspector(root)
    root.mainloop()