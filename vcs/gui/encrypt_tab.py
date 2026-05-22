import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image
import os

from ..crypto import vcs_encrypt
from .components import ImageBox, StyledButton, CardFrame
from .theme import (
    BG_DARK, ALT_BG, BORDER_COLOR, CYAN_ACCENT, GREEN_ACCENT, RED_ACCENT,
    TEXT_PRIMARY, TEXT_MUTED, FONT_BODY, FONT_MONO, PURPLE_ACCENT
)

class EncryptTab(tk.Frame):
    """
    GUI Tab for loading secret images, running VCS encryption,
    displaying noise statistics, and saving the generated shares.
    """
    def __init__(self, parent):
        super().__init__(parent, bg=BG_DARK)
        self.secret_img = None
        self.share1_img = None
        self.share2_img = None
        self.last_saved_run_dir = None
        
        self._build_layout()
        
    def _build_layout(self):
        # Master grid configuration (expanding)
        self.rowconfigure(0, weight=1)
        self.rowconfigure(1, weight=0)
        self.columnconfigure(0, weight=1)
        
        # 1. Image Preview Section (3 Columns inside a Frame)
        preview_frame = tk.Frame(self, bg=BG_DARK)
        preview_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        
        for col in range(3):
            preview_frame.columnconfigure(col, weight=1)
        preview_frame.rowconfigure(0, weight=1)
        
        # Col 0: Secret Image
        col0_frame = tk.Frame(preview_frame, bg=BG_DARK)
        col0_frame.grid(row=0, column=0, sticky="nsew", padx=10)
        col0_frame.rowconfigure(0, weight=1)
        col0_frame.columnconfigure(0, weight=1)
        
        self.box_secret = ImageBox(col0_frame, title="SECRET IMAGE (PLAIN)")
        self.box_secret.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        
        self.btn_upload = StyledButton(
            col0_frame, 
            text="UPLOAD SECRET IMAGE", 
            command=self._upload_image,
            bg_color=PURPLE_ACCENT
        )
        self.btn_upload.grid(row=1, column=0, sticky="ew", pady=5)
        
        # Col 1: Share 1
        col1_frame = tk.Frame(preview_frame, bg=BG_DARK)
        col1_frame.grid(row=0, column=1, sticky="nsew", padx=10)
        col1_frame.rowconfigure(0, weight=1)
        col1_frame.columnconfigure(0, weight=1)
        
        self.box_share1 = ImageBox(col1_frame, title="SHARE 1 (ENCRYPTED KEY)", placeholder_text="Awaiting Encryption...")
        self.box_share1.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        
        self.btn_save_shares = StyledButton(
            col1_frame, 
            text="SAVE ENCRYPTED IMAGES", 
            command=self._save_encrypted_shares,
            bg_color=PURPLE_ACCENT
        )
        self.btn_save_shares.grid(row=1, column=0, sticky="ew", pady=5)
        self.btn_save_shares.configure_button(state="disabled")
        
        # Col 2: Share 2
        col2_frame = tk.Frame(preview_frame, bg=BG_DARK)
        col2_frame.grid(row=0, column=2, sticky="nsew", padx=10)
        col2_frame.rowconfigure(0, weight=1)
        col2_frame.columnconfigure(0, weight=1)
        
        self.box_share2 = ImageBox(col2_frame, title="SHARE 2 (ENCRYPTED NOISE)", placeholder_text="Awaiting Encryption...")
        self.box_share2.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        
        self.btn_open_folder = StyledButton(
            col2_frame, 
            text="OPEN RUN FOLDER", 
            command=self._open_run_folder,
            bg_color=ALT_BG
        )
        self.btn_open_folder.grid(row=1, column=0, sticky="ew", pady=5)
        self.btn_open_folder.configure_button(state="disabled")
        
        # 2. Control Panel & Stats (Bottom Section)
        control_panel = CardFrame(self, title="ENCRYPTION CONTROLS & STATISTICS")
        control_panel.grid(row=1, column=0, sticky="ew", padx=30, pady=(0, 30))
        
        # Outer grid inside control panel content area
        content_frame = tk.Frame(control_panel, bg=control_panel["bg"])
        content_frame.pack(fill="x", padx=15, pady=15)
        content_frame.columnconfigure(0, weight=1)
        content_frame.columnconfigure(1, weight=1)
        
        # Left side: Action Button and Status
        actions_frame = tk.Frame(content_frame, bg=control_panel["bg"])
        actions_frame.grid(row=0, column=0, sticky="nsew")
        
        self.btn_encrypt = StyledButton(
            actions_frame, 
            text="ENCRYPT SECRET IMAGE", 
            command=self._encrypt_image,
            bg_color=GREEN_ACCENT,
            fg_color="#FFFFFF"
        )
        self.btn_encrypt.pack(anchor="w", pady=(0, 10))
        self.btn_encrypt.configure_button(state="disabled")
        
        self.lbl_status = tk.Label(
            actions_frame, 
            text="Status: Awaiting secret image upload...", 
            bg=control_panel["bg"], 
            fg=TEXT_MUTED,
            font=FONT_BODY
        )
        self.lbl_status.pack(anchor="w")
        
        # Right side: Statistics Box
        stats_frame = tk.Frame(content_frame, bg=ALT_BG, highlightbackground=BORDER_COLOR, highlightthickness=1)
        stats_frame.grid(row=0, column=1, sticky="nsew", padx=(20, 0))
        
        self.lbl_stats_header = tk.Label(stats_frame, text="CIPHER METRICS", bg=ALT_BG, fg=CYAN_ACCENT, font=(FONT_BODY[0], 9, "bold"))
        self.lbl_stats_header.pack(anchor="w", padx=10, pady=(6, 2))
        
        self.lbl_stats = tk.Label(
            stats_frame,
            text="Original Size: N/A\nShare Size: N/A\nShare 1 Black Pixel Ratio: N/A\nShare 2 Black Pixel Ratio: N/A",
            bg=ALT_BG,
            fg=TEXT_PRIMARY,
            font=FONT_MONO,
            justify="left"
        )
        self.lbl_stats.pack(anchor="w", padx=10, pady=(0, 8))
        
    def _upload_image(self):
        file_path = filedialog.askopenfilename(
            title="Select Secret Image",
            filetypes=[
                ("Image Files", "*.png *.jpg *.jpeg *.bmp *.gif *.tiff"),
                ("All Files", "*.*")
            ]
        )
        if not file_path:
            return
            
        try:
            self.lbl_status.configure(text="Status: Loading image...", fg=CYAN_ACCENT)
            self.update_idletasks()
            
            # Load image
            img = Image.open(file_path)
            # Make a copy in memory to avoid locking file
            self.secret_img = img.copy()
            
            # Set to ImageBox
            self.box_secret.set_image(self.secret_img)
            
            # Reset encryption state
            self.share1_img = None
            self.share2_img = None
            self.box_share1.set_image(None)
            self.box_share2.set_image(None)
            self.last_saved_run_dir = None
            
            # Disable save buttons
            self.btn_save_shares.configure_button(state="disabled", bg=ALT_BG)
            self.btn_open_folder.configure_button(state="disabled", bg=ALT_BG)
            
            # Update metrics to default
            self.lbl_stats.configure(text=f"Original Size: {self.secret_img.width} x {self.secret_img.height} px\nShare Size: N/A\nShare 1 Black Pixel Ratio: N/A\nShare 2 Black Pixel Ratio: N/A")
            
            # Enable encryption button
            self.btn_encrypt.configure_button(state="normal", bg=GREEN_ACCENT)
            
            self.lbl_status.configure(text=f"Status: Ready to encrypt '{os.path.basename(file_path)}'", fg=TEXT_PRIMARY)
        except Exception as e:
            self.lbl_status.configure(text=f"Status: Error loading image", fg=RED_ACCENT)
            messagebox.showerror("Error", f"Failed to load image:\n{str(e)}")
            
    def _encrypt_image(self):
        if not self.secret_img:
            return
            
        try:
            self.lbl_status.configure(text="Status: Encrypting secret using vectorized VCS...", fg=CYAN_ACCENT)
            self.update_idletasks()
            
            # Run encryption algorithm
            s1, s2, stats = vcs_encrypt(self.secret_img)
            self.share1_img = s1
            self.share2_img = s2
            
            # Render thumbnails
            self.box_share1.set_image(self.share1_img)
            self.box_share2.set_image(self.share2_img)
            
            # Update stats display
            stats_text = (
                f"Original Size: {stats['orig_width']} x {stats['orig_height']} px\n"
                f"Share Size (2x Expanded): {stats['share_width']} x {stats['share_height']} px\n"
                f"Share 1 Black Pixel Ratio: {stats['s1_black_ratio']:.2f}% (Perfect 50.00%)\n"
                f"Share 2 Black Pixel Ratio: {stats['s2_black_ratio']:.2f}% (Perfect 50.00%)"
            )
            self.lbl_stats.configure(text=stats_text)
            
            # Enable save action, keep folder open disabled until saved
            self.btn_save_shares.configure_button(state="normal", bg=PURPLE_ACCENT)
            self.btn_open_folder.configure_button(state="disabled", bg=ALT_BG)
            
            self.lbl_status.configure(text="Status: Encryption completed! Ready to save shares.", fg=GREEN_ACCENT)
            
        except Exception as e:
            self.lbl_status.configure(text="Status: Encryption failed", fg=RED_ACCENT)
            messagebox.showerror("Encryption Error", f"VCS Encryption failed:\n{str(e)}")
            
    def _get_next_run_dir(self):
        base_dir = "Encrypted Images"
        if not os.path.exists(base_dir):
            os.makedirs(base_dir, exist_ok=True)
            
        x = 1
        while True:
            run_dir = os.path.join(base_dir, f"run_{x}_encryption")
            if not os.path.exists(run_dir):
                return run_dir
            x += 1

    def _save_encrypted_shares(self):
        if not self.share1_img or not self.share2_img:
            return
            
        try:
            run_dir = self._get_next_run_dir()
            os.makedirs(run_dir, exist_ok=True)
            
            # Save shares as part1.png and part2.png
            p1_path = os.path.join(run_dir, "part1.png")
            p2_path = os.path.join(run_dir, "part2.png")
            
            self.share1_img.save(p1_path, "PNG")
            self.share2_img.save(p2_path, "PNG")
            
            self.last_saved_run_dir = run_dir
            self.btn_open_folder.configure_button(state="normal", bg=ALT_BG)
            
            self.lbl_status.configure(text=f"Status: Shares saved to {os.path.relpath(run_dir)}", fg=GREEN_ACCENT)
            messagebox.showinfo("Success", f"Shares saved successfully in:\n{run_dir}\n\n(part1.png & part2.png)")
        except Exception as e:
            self.lbl_status.configure(text="Status: Save failed", fg=RED_ACCENT)
            messagebox.showerror("Save Error", f"Failed to save share images:\n{str(e)}")

    def _open_run_folder(self):
        if not self.last_saved_run_dir or not os.path.exists(self.last_saved_run_dir):
            return
        try:
            os.startfile(self.last_saved_run_dir)
        except AttributeError:
            import subprocess
            if os.name == 'posix':
                subprocess.call(["open", self.last_saved_run_dir])
            else:
                subprocess.call(["xdg-open", self.last_saved_run_dir])
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open folder:\n{str(e)}")
