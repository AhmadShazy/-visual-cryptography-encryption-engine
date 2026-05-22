import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image
import os

from ..crypto import vcs_decrypt
from .components import ImageBox, StyledButton, CardFrame
from .theme import (
    BG_DARK, ALT_BG, BORDER_COLOR, CYAN_ACCENT, GREEN_ACCENT, RED_ACCENT, ORANGE_ACCENT,
    TEXT_PRIMARY, TEXT_MUTED, FONT_BODY, PURPLE_ACCENT
)

class DecryptTab(tk.Frame):
    """
    GUI Tab for loading two shares, running VCS decryption overlay,
    and saving the reconstructed secret image.
    """
    def __init__(self, parent):
        super().__init__(parent, bg=BG_DARK)
        self.share1_img = None
        self.share2_img = None
        self.decrypted_img = None
        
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
        
        # Col 0: Share 1 Upload
        col0_frame = tk.Frame(preview_frame, bg=BG_DARK)
        col0_frame.grid(row=0, column=0, sticky="nsew", padx=10)
        col0_frame.rowconfigure(0, weight=1)
        col0_frame.columnconfigure(0, weight=1)
        
        self.box_share1 = ImageBox(col0_frame, title="SHARE 1 (ENCRYPTED)", placeholder_text="Click Upload below...")
        self.box_share1.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        
        self.btn_upload_s1 = StyledButton(
            col0_frame, 
            text="UPLOAD SHARE 1", 
            command=lambda: self._upload_share(1),
            bg_color=PURPLE_ACCENT
        )
        self.btn_upload_s1.grid(row=1, column=0, sticky="ew", pady=5)
        
        # Col 1: Share 2 Upload
        col1_frame = tk.Frame(preview_frame, bg=BG_DARK)
        col1_frame.grid(row=0, column=1, sticky="nsew", padx=10)
        col1_frame.rowconfigure(0, weight=1)
        col1_frame.columnconfigure(0, weight=1)
        
        self.box_share2 = ImageBox(col1_frame, title="SHARE 2 (ENCRYPTED)", placeholder_text="Click Upload below...")
        self.box_share2.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        
        self.btn_upload_s2 = StyledButton(
            col1_frame, 
            text="UPLOAD SHARE 2", 
            command=lambda: self._upload_share(2),
            bg_color=PURPLE_ACCENT
        )
        self.btn_upload_s2.grid(row=1, column=0, sticky="ew", pady=5)
        
        # Col 2: Decrypted Result
        col2_frame = tk.Frame(preview_frame, bg=BG_DARK)
        col2_frame.grid(row=0, column=2, sticky="nsew", padx=10)
        col2_frame.rowconfigure(0, weight=1)
        col2_frame.columnconfigure(0, weight=1)
        
        self.box_decrypted = ImageBox(col2_frame, title="RECONSTRUCTED SECRET", placeholder_text="Awaiting Decryption...")
        self.box_decrypted.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        
        self.btn_save_dec = StyledButton(
            col2_frame, 
            text="SAVE RECONSTRUCTED SECRET", 
            command=self._save_decrypted,
            bg_color=ALT_BG
        )
        self.btn_save_dec.grid(row=1, column=0, sticky="ew", pady=5)
        self.btn_save_dec.configure_button(state="disabled")
        
        # 2. Control Panel & Details (Bottom Section)
        control_panel = CardFrame(self, title="DECRYPTION CONTROLS & INFO")
        control_panel.grid(row=1, column=0, sticky="ew", padx=30, pady=(0, 30))
        
        # Outer grid inside control panel content area
        content_frame = tk.Frame(control_panel, bg=control_panel["bg"])
        content_frame.pack(fill="x", padx=15, pady=15)
        content_frame.columnconfigure(0, weight=1)
        content_frame.columnconfigure(1, weight=1)
        
        # Left side: Action Button and Status
        actions_frame = tk.Frame(content_frame, bg=control_panel["bg"])
        actions_frame.grid(row=0, column=0, sticky="nsew")
        
        self.btn_decrypt = StyledButton(
            actions_frame, 
            text="DECRYPT BY OVERLAYING SHARES", 
            command=self._decrypt_shares,
            bg_color=RED_ACCENT,
            fg_color="#FFFFFF"
        )
        self.btn_decrypt.pack(anchor="w", pady=(0, 10))
        self.btn_decrypt.configure_button(state="disabled")
        
        self.lbl_status = tk.Label(
            actions_frame, 
            text="Status: Awaiting Share 1 & Share 2 uploads...", 
            bg=control_panel["bg"], 
            fg=TEXT_MUTED,
            font=FONT_BODY
        )
        self.lbl_status.pack(anchor="w")
        
        # Right side: Information block
        info_frame = tk.Frame(content_frame, bg=ALT_BG, highlightbackground=BORDER_COLOR, highlightthickness=1)
        info_frame.grid(row=0, column=1, sticky="nsew", padx=(20, 0))
        
        self.lbl_info_header = tk.Label(info_frame, text="HOW VCS DECRYPTION WORKS", bg=ALT_BG, fg=CYAN_ACCENT, font=(FONT_BODY[0], 9, "bold"))
        self.lbl_info_header.pack(anchor="w", padx=10, pady=(6, 2))
        
        self.lbl_info = tk.Label(
            info_frame,
            text="• Simulates physical transparency overlay using a pixel-wise MIN.\n"
                 "• Mathematical formula: Decrypted = np.minimum(Share1, Share2).\n"
                 "• Requires no keys, passwords, or complex decryption algorithms.\n"
                 "• The human visual system acts as the natural decryption engine.",
            bg=ALT_BG,
            fg=TEXT_PRIMARY,
            font=FONT_BODY,
            justify="left"
        )
        self.lbl_info.pack(anchor="w", padx=10, pady=(0, 8))
        
    def _upload_share(self, share_num):
        file_path = filedialog.askopenfilename(
            title=f"Select Share {share_num} Image",
            filetypes=[
                ("PNG Files", "*.png"),
                ("Image Files", "*.png *.jpg *.jpeg *.bmp"),
                ("All Files", "*.*")
            ]
        )
        if not file_path:
            return
            
        try:
            self.lbl_status.configure(text=f"Status: Loading Share {share_num}...", fg=CYAN_ACCENT)
            self.update_idletasks()
            
            # Open file
            img = Image.open(file_path)
            
            if share_num == 1:
                self.share1_img = img.copy()
                self.box_share1.set_image(self.share1_img)
            else:
                self.share2_img = img.copy()
                self.box_share2.set_image(self.share2_img)
                
            # Reset decrypted image
            self.decrypted_img = None
            self.box_decrypted.set_image(None)
            self.btn_save_dec.configure_button(state="disabled", bg=ALT_BG)
            
            # Check if both shares are loaded
            if self.share1_img and self.share2_img:
                self.btn_decrypt.configure_button(state="normal", bg=RED_ACCENT)
                
                # Check for size mismatch
                if self.share1_img.size != self.share2_img.size:
                    self.lbl_status.configure(
                        text=f"Status: Both shares loaded. Size Mismatch Detected! (S1: {self.share1_img.width}x{self.share1_img.height}, S2: {self.share2_img.width}x{self.share2_img.height})",
                        fg=ORANGE_ACCENT
                    )
                else:
                    self.lbl_status.configure(
                        text=f"Status: Both shares loaded. Dimensions match ({self.share1_img.width}x{self.share1_img.height} px).",
                        fg=TEXT_PRIMARY
                    )
            else:
                self.btn_decrypt.configure_button(state="disabled")
                missing = 2 if not self.share1_img else 1
                self.lbl_status.configure(text=f"Status: Share {share_num} loaded. Awaiting Share {missing}...", fg=TEXT_PRIMARY)
                
        except Exception as e:
            self.lbl_status.configure(text=f"Status: Error loading Share {share_num}", fg=RED_ACCENT)
            messagebox.showerror("Error", f"Failed to load Share {share_num}:\n{str(e)}")
            
    def _decrypt_shares(self):
        if not self.share1_img or not self.share2_img:
            return
            
        try:
            self.lbl_status.configure(text="Status: Overlapping shares (np.minimum)...", fg=CYAN_ACCENT)
            self.update_idletasks()
            
            has_mismatch = (self.share1_img.size != self.share2_img.size)
            
            # Decrypt
            self.decrypted_img = vcs_decrypt(self.share1_img, self.share2_img)
            self.box_decrypted.set_image(self.decrypted_img)
            
            self.btn_save_dec.configure_button(state="normal", bg=PURPLE_ACCENT)
            
            if has_mismatch:
                self.lbl_status.configure(
                    text="Status: Decrypted successfully! Note: Share 2 was auto-resized to match Share 1.",
                    fg=ORANGE_ACCENT
                )
            else:
                self.lbl_status.configure(text="Status: Decryption complete! Secret image revealed.", fg=GREEN_ACCENT)
                
        except Exception as e:
            self.lbl_status.configure(text="Status: Decryption failed", fg=RED_ACCENT)
            messagebox.showerror("Decryption Error", f"Failed to decrypt shares:\n{str(e)}")
            
    def _save_decrypted(self):
        if not self.decrypted_img:
            return
            
        file_path = filedialog.asksaveasfilename(
            title="Save Decrypted Secret As",
            defaultextension=".png",
            filetypes=[("PNG Files", "*.png")]
        )
        if not file_path:
            return
            
        try:
            if not file_path.lower().endswith(".png"):
                file_path += ".png"
                
            self.decrypted_img.save(file_path, "PNG")
            self.lbl_status.configure(text=f"Status: Decrypted image saved to {os.path.basename(file_path)}", fg=GREEN_ACCENT)
            messagebox.showinfo("Success", "Decrypted secret image saved successfully!")
        except Exception as e:
            self.lbl_status.configure(text="Status: Save failed", fg=RED_ACCENT)
            messagebox.showerror("Save Error", f"Failed to save decrypted image:\n{str(e)}")
