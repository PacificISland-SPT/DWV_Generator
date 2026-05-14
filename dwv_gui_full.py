#!/usr/bin/env python3
"""
Definitive Weapon Variants Generator
Tool for adding weapons to existing mod variants with GUI
"""

import json
import re
import sys
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path

# ============================================================
# Helper function to get program directory (works for .exe and .py)
# ============================================================

def get_program_dir():
    """Returns the directory where the .exe or .py file is located"""
    if getattr(sys, 'frozen', False):
        # Running as compiled .exe
        return Path(sys.executable).parent
    else:
        # Running as script
        return Path(__file__).parent


# ============================================================
# MAIN CLASS WeaponVariantAdder
# ============================================================

class WeaponVariantAdder:
    def __init__(self, manual_mod_path=None):
        # Get correct program directory
        self.program_dir = get_program_dir()
        
        # Use manual path if provided
        if manual_mod_path:
            self.mod_path = manual_mod_path
        else:
            self.mod_path = self.find_mod_path()
            
        self.variants_path = Path(self.mod_path) / "db" / "01_Variants"
        self.default_shortnames = Path(self.mod_path) / "db" / "03_Shortnames" / "default.json"
        
        # Load shortnames
        self.shortnames = self.load_shortnames()
        self.weapons_list = sorted(self.shortnames.keys())
        
        # Load global blacklist
        self.global_ban = self.load_global_ban()
        
        # Quality blacklists (loaded on demand)
        self.quality_blacklists = {
            "Ultimate": None, "Superior": None, "Advanced": None,
            "Niche": None, "Baseline": None, "Flawed": None, "Meme": None
        }
        
        self.blacklist_files = {
            "Ultimate": "UltimateBlackList.json",
            "Superior": "SuperiorBlackList.json",
            "Advanced": "AdvancedBlackList.json",
            "Niche": "NicheBlackList.json",
            "Baseline": "BaselineBlackList.json",
            "Flawed": "FlawedBlackList.json",
            "Meme": "MemeBlackList.json"
        }
        
        # Variant categories by quality
        self.quality_variants = {
            "Ultimate": ["Meta", "Lapua", "Overclocked & Automatic", "Heavy Machine Gun", "Anti-materiel rifle", "Point & Click", "Buckshot Launcher", "Pay to Win", "The Unheard Edition", "50Cal"],
            "Superior": ["Automatic", "Marksman", "Handy", "Karabin Spetsialniy", "Assault Rifle", "Endless", "Anti-materiel revolver", "Black Market", "Off-Meta"],
            "Advanced": ["Overclocked", "Upgraded", "Light Machine Gun", "Shotgun", "Unbreakable", "Hypersonic", "Sniper", "Speedy", "No-Bolt"],
            "Niche": ["Pocket-size", "Rifle Grenade Launcher", "Bombardier", "Holster", "Glass Cannon"],
            "Baseline": ["Modified", "SMG", "Close Quarters", "20/70", "Shotgun-o-Revolver", "World War II", "FURY"],
            "Flawed": ["Panic", "Control-Fire", "Slowed", "No-Scope", "Quick-scope"],
            "Meme": ["Fullburst", "Experimental", 'Slav "Thing"', 'Freedom "Thing"', "Lawn Mower", "Pistol", "Desert", "BFG-50", "Laser Rifle", "Converted"]
        }
        
        self.available_variants = {}
        self.load_existing_variants()
    
    def find_mod_path(self):
        """Find mod path relative to program directory"""
        # Build search paths
        possible_paths = []
        
        # Add paths relative to program directory
        possible_paths.append(self.program_dir.parent / "SPT" / "user" / "mods" / "DefinitiveWeaponVariants")
        possible_paths.append(self.program_dir / "user" / "mods" / "DefinitiveWeaponVariants")
        possible_paths.append(self.program_dir.parent / "user" / "mods" / "DefinitiveWeaponVariants")
        possible_paths.append(self.program_dir / ".." / "SPT" / "user" / "mods" / "DefinitiveWeaponVariants")
        possible_paths.append(self.program_dir / "../../SPT/user/mods/DefinitiveWeaponVariants")
        
        # Search in parent directories
        for i in range(1, 4):
            if i < len(self.program_dir.parents):
                parent = self.program_dir.parents[i-1]
                possible_paths.append(parent / "SPT" / "user" / "mods" / "DefinitiveWeaponVariants")
                possible_paths.append(parent / "user" / "mods" / "DefinitiveWeaponVariants")
        
        # Also check if mod is in the same directory as the program
        possible_paths.append(self.program_dir / "DefinitiveWeaponVariants")
        
        # Also check common absolute paths
        possible_paths.append(Path("C:/SPT/SPT/user/mods/DefinitiveWeaponVariants"))
        possible_paths.append(Path("D:/SPT/SPT/user/mods/DefinitiveWeaponVariants"))
        possible_paths.append(Path("C:/Games/SPT/user/mods/DefinitiveWeaponVariants"))
        
        # Remove duplicates and check
        seen = set()
        for path in possible_paths:
            try:
                resolved = path.resolve()
                if resolved not in seen:
                    seen.add(resolved)
                    if resolved.exists() and resolved.is_dir():
                        return str(resolved)
            except:
                pass
        
        # If not found, ask user to select folder
        return None
    
    def set_mod_path_manually(self, path):
        """Set mod path manually and reload"""
        self.mod_path = path
        self.variants_path = Path(self.mod_path) / "db" / "01_Variants"
        self.default_shortnames = Path(self.mod_path) / "db" / "03_Shortnames" / "default.json"
        self.shortnames = self.load_shortnames()
        self.weapons_list = sorted(self.shortnames.keys())
        self.available_variants = {}
        self.load_existing_variants()
        return len(self.available_variants) > 0
    
    def load_global_ban(self):
        global_ban_file = self.program_dir / "GlobalBan.json"
        if not global_ban_file.exists():
            return {}
        try:
            with open(global_ban_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading GlobalBan.json: {e}")
            return {}
    
    def load_quality_blacklist(self, quality):
        if quality not in self.blacklist_files:
            return {}
        blacklist_file = self.program_dir / self.blacklist_files[quality]
        if not blacklist_file.exists():
            return {}
        try:
            with open(blacklist_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading {self.blacklist_files[quality]}: {e}")
            return {}
    
    def get_global_ban_list(self):
        all_weapons = []
        for category, weapons in self.global_ban.items():
            if isinstance(weapons, list):
                all_weapons.extend(weapons)
        return list(set(all_weapons))
    
    def get_quality_blacklist_for_variant(self, variant_key, quality):
        if self.quality_blacklists[quality] is None:
            self.quality_blacklists[quality] = self.load_quality_blacklist(quality)
        blacklist_data = self.quality_blacklists[quality]
        if not blacklist_data or variant_key not in blacklist_data:
            return []
        variant_blacklist = blacklist_data[variant_key]
        all_weapons = []
        if isinstance(variant_blacklist, dict):
            for category, weapons in variant_blacklist.items():
                if isinstance(weapons, list):
                    all_weapons.extend(weapons)
        elif isinstance(variant_blacklist, list):
            all_weapons = variant_blacklist
        return list(set(all_weapons))
    
    def get_blacklist_for_variant(self, variant_key, quality):
        all_weapons = self.get_global_ban_list()
        all_weapons.extend(self.get_quality_blacklist_for_variant(variant_key, quality))
        return list(set(all_weapons))
    
    def clean_json_from_comments(self, content):
        lines = content.split('\n')
        cleaned_lines = []
        for line in lines:
            in_string = False
            quote_char = None
            comment_pos = -1
            for i, char in enumerate(line):
                if char in ['"', "'"] and (i == 0 or line[i-1] != '\\'):
                    if not in_string:
                        in_string = True
                        quote_char = char
                    elif char == quote_char:
                        in_string = False
                        quote_char = None
                elif char == '/' and i + 1 < len(line) and line[i+1] == '/' and not in_string:
                    comment_pos = i
                    break
            if comment_pos != -1:
                line = line[:comment_pos].rstrip()
            cleaned_lines.append(line)
        return '\n'.join(cleaned_lines)
    
    def load_shortnames(self):
        if not self.default_shortnames.exists():
            return {}
        try:
            with open(self.default_shortnames, 'r', encoding='utf-8') as f:
                content = f.read()
            clean_content = self.clean_json_from_comments(content)
            return json.loads(clean_content)
        except Exception as e:
            print(f"Error loading shortnames: {e}")
            return {}
    
    def load_json_file_safe(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            clean_content = self.clean_json_from_comments(content)
            return json.loads(clean_content)
        except Exception:
            return None
    
    def load_existing_variants(self):
        if not self.variants_path.exists():
            return
        all_allowed = set()
        for variants in self.quality_variants.values():
            all_allowed.update(variants)
        for json_file in self.variants_path.glob("*.json"):
            data = self.load_json_file_safe(json_file)
            if not data:
                continue
            for variant_key, variant_data in data.items():
                if variant_key in ["weapons", "Weapons"]:
                    continue
                if variant_key not in all_allowed:
                    continue
                quality = None
                for q, variants in self.quality_variants.items():
                    if variant_key in variants:
                        quality = q
                        break
                if isinstance(variant_data, dict) and "Weapons" in variant_data:
                    weapons_list = variant_data["Weapons"]
                    self.available_variants[variant_key] = {
                        "file_path": json_file,
                        "data": data,
                        "variant_key": variant_key,
                        "weapons": weapons_list,
                        "display_name": variant_data.get("ShortName", variant_key),
                        "quality": quality
                    }
    
    def get_weapons_list(self):
        return self.weapons_list
    
    def get_available_weapons_for_variant(self, variant_key, quality):
        variant = self.available_variants[variant_key]
        existing = set(variant["weapons"])
        blacklist = set(self.get_blacklist_for_variant(variant_key, quality))
        available = [w for w in self.weapons_list if w not in existing and w not in blacklist]
        return available, existing, blacklist
    
    def add_weapon(self, variant_key, weapon_name):
        if variant_key not in self.available_variants:
            return False, f"Variant '{variant_key}' not found!"
        if weapon_name not in self.shortnames:
            return False, f"Weapon '{weapon_name}' not found!"
        variant = self.available_variants[variant_key]
        if weapon_name in variant["weapons"]:
            return False, f"Weapon '{weapon_name}' already exists in variant!"
        variant["weapons"].append(weapon_name)
        data = variant["data"]
        data[variant_key]["Weapons"] = variant["weapons"]
        try:
            with open(variant["file_path"], 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True, f"Weapon '{weapon_name}' added successfully!"
        except Exception as e:
            return False, f"Save error: {e}"


# ============================================================
# GUI CLASS
# ============================================================

class DWVGuiApp:
    def __init__(self, root):
        self.root = root
        self.root.title("DWV Weapon Variant Generator")
        self.root.geometry("750x700")
        self.root.resizable(True, True)
        
        # Set icon
        self.set_window_icon()
        
        self.generator = None
        self.current_weapons = []
        self.mod_path_var = tk.StringVar()
        
        # Create widgets
        self.create_widgets()
        
        # Auto-load variants on startup
        self.root.after(100, self.load_variants)
    
    def set_window_icon(self):
        """Set window icon from 2690.ico file"""
        try:
            icon_path = get_program_dir() / "2690.ico"
            if icon_path.exists():
                self.root.iconbitmap(str(icon_path))
            else:
                # Try to find in same directory as script
                alt_path = Path(__file__).parent / "2690.ico"
                if alt_path.exists():
                    self.root.iconbitmap(str(alt_path))
        except Exception as e:
            pass  # Icon loading failed, continue without icon
    
    def create_widgets(self):
        # Mod path frame
        modpath_frame = tk.LabelFrame(self.root, text="Mod Path (Optional)", padx=10, pady=10)
        modpath_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.modpath_entry = tk.Entry(modpath_frame, textvariable=self.mod_path_var, width=60)
        self.modpath_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        tk.Button(modpath_frame, text="Browse Folder", command=self.select_mod_folder).pack(side=tk.RIGHT)
        tk.Button(modpath_frame, text="Auto Detect", command=self.load_variants).pack(side=tk.RIGHT, padx=5)
        
        # Quality selection frame
        quality_frame = tk.LabelFrame(self.root, text="1. Select Quality", padx=10, pady=10)
        quality_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(quality_frame, text="Quality:").grid(row=0, column=0, sticky=tk.W)
        self.quality_combo = ttk.Combobox(quality_frame, state="readonly", width=50)
        self.quality_combo.grid(row=0, column=1, padx=10)
        self.quality_combo.bind('<<ComboboxSelected>>', self.on_quality_selected)
        
        # Variant selection frame
        variant_frame = tk.LabelFrame(self.root, text="2. Select Variant", padx=10, pady=10)
        variant_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(variant_frame, text="Variant:").grid(row=0, column=0, sticky=tk.W)
        self.variant_combo = ttk.Combobox(variant_frame, state="readonly", width=50)
        self.variant_combo.grid(row=0, column=1, padx=10)
        self.variant_combo.bind('<<ComboboxSelected>>', lambda e: self.load_weapons_list())
        
        # Weapon selection frame
        weapon_frame = tk.LabelFrame(self.root, text="3. Select Weapon", padx=10, pady=10)
        weapon_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Search frame
        search_frame = tk.Frame(weapon_frame)
        search_frame.pack(fill=tk.X, pady=5)
        tk.Label(search_frame, text="Search:").pack(side=tk.LEFT)
        self.search_entry = tk.Entry(search_frame, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        tk.Button(search_frame, text="Search", command=self.search_weapons).pack(side=tk.LEFT, padx=5)
        tk.Button(search_frame, text="Reset", command=self.load_weapons_list).pack(side=tk.LEFT, padx=5)
        
        # Weapon listbox
        list_frame = tk.Frame(weapon_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.weapons_listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set, height=15)
        self.weapons_listbox.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.weapons_listbox.yview)
        
        # Action buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Show Available Weapons", command=self.show_available_weapons, width=22).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Add Selected Weapon", command=self.add_selected_weapon, width=22).pack(side=tk.LEFT, padx=5)
        
        # Log frame
        log_frame = tk.LabelFrame(self.root, text="Log", padx=10, pady=10)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.log_text = tk.Text(log_frame, wrap=tk.WORD, height=10)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        scrollbar_log = tk.Scrollbar(self.log_text)
        scrollbar_log.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar_log.set)
        scrollbar_log.config(command=self.log_text.yview)
    
    def select_mod_folder(self):
        folder = filedialog.askdirectory(title="Select DefinitiveWeaponVariants mod folder")
        if folder:
            self.mod_path_var.set(folder)
            self.load_variants(manual_path=folder)
    
    def log(self, message):
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update()
    
    def load_variants(self, manual_path=None):
        self.log("Loading data from mod...")
        
        mod_path = manual_path or self.mod_path_var.get().strip()
        
        try:
            if mod_path:
                self.generator = WeaponVariantAdder(manual_mod_path=mod_path)
            else:
                self.generator = WeaponVariantAdder()
            
            # Check if mod was found
            if self.generator.mod_path is None:
                self.log("ERROR: Mod not found automatically!")
                self.log("Please select the mod folder manually using 'Browse Folder' button")
                messagebox.showwarning(
                    "Mod Not Found", 
                    "DefinitiveWeaponVariants mod not found automatically.\n\n"
                    "Please click 'Browse Folder' and select the mod folder manually.\n\n"
                    "Example: .../SPT/user/mods/DefinitiveWeaponVariants"
                )
                return
            
            qualities = list(self.generator.quality_variants.keys())
            self.quality_combo['values'] = qualities
            if qualities:
                self.quality_combo.current(0)
                self.on_quality_selected()
            
            self.log(f"Successfully loaded {len(qualities)} qualities and {len(self.generator.available_variants)} variants")
            self.log(f"Mod path: {self.generator.mod_path}")
            
        except Exception as e:
            self.log(f"ERROR loading variants: {e}")
            messagebox.showerror("Error", f"Failed to load variants.\n{str(e)}\n\nPlease check mod path and try again.")
            self.generator = None
    
    def on_quality_selected(self, event=None):
        if not self.generator:
            return
        selected_quality = self.quality_combo.get()
        variants = [v for v in self.generator.available_variants.values() if v['quality'] == selected_quality]
        variant_keys = [v['variant_key'] for v in variants]
        self.variant_combo['values'] = variant_keys
        if variant_keys:
            self.variant_combo.current(0)
            self.load_weapons_list()
    
    def load_weapons_list(self):
        if not self.validate_selection():
            return
        self.weapons_listbox.delete(0, tk.END)
        quality = self.quality_combo.get()
        variant_key = self.variant_combo.get()
        available, existing, blacklist = self.generator.get_available_weapons_for_variant(variant_key, quality)
        self.current_weapons = available
        for weapon in sorted(available):
            self.weapons_listbox.insert(tk.END, weapon)
        self.log(f"Weapons available for '{variant_key}': {len(available)} (Blacklisted: {len(blacklist)}, Already in variant: {len(existing)})")
    
    def search_weapons(self):
        search_term = self.search_entry.get().strip().lower()
        if not search_term:
            self.load_weapons_list()
            return
        self.weapons_listbox.delete(0, tk.END)
        filtered = [w for w in self.current_weapons if search_term in w.lower()]
        for weapon in sorted(filtered):
            self.weapons_listbox.insert(tk.END, weapon)
        self.log(f"Found {len(filtered)} weapons matching '{search_term}'")
    
    def show_available_weapons(self):
        if not self.validate_selection():
            return
        quality = self.quality_combo.get()
        variant_key = self.variant_combo.get()
        available, existing, blacklist = self.generator.get_available_weapons_for_variant(variant_key, quality)
        self.log(f"\n=== Available Weapons for '{variant_key}' ===")
        self.log(f"Total available: {len(available)}")
        for weapon in sorted(available)[:20]:
            self.log(f"  - {weapon}")
        if len(available) > 20:
            self.log(f"  ... and {len(available) - 20} more")
    
    def add_selected_weapon(self):
        if not self.validate_selection():
            return
        selection = self.weapons_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a weapon from the list!")
            return
        weapon_name = self.weapons_listbox.get(selection[0])
        quality = self.quality_combo.get()
        variant_key = self.variant_combo.get()
        
        confirm = messagebox.askyesno("Confirm", f"Add '{weapon_name}' to variant '{variant_key}'?")
        if not confirm:
            return
        
        success, message = self.generator.add_weapon(variant_key, weapon_name)
        if success:
            self.log(f"SUCCESS: {message}")
            messagebox.showinfo("Success", message)
            self.load_weapons_list()
        else:
            self.log(f"ERROR: {message}")
            messagebox.showerror("Error", message)
    
    def validate_selection(self):
        if not self.generator:
            self.log("Please load variants first (click 'Auto Detect' or provide mod path)")
            return False
        if not self.variant_combo.get():
            self.log("Please select a variant")
            return False
        return True


# ============================================================
# MAIN ENTRY POINT
# ============================================================

if __name__ == "__main__":
    root = tk.Tk()
    app = DWVGuiApp(root)
    root.mainloop()