import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk, ImageDraw

from .theme import (
    BG_DARK, CARD_BG, ALT_BG, BORDER_COLOR, CYAN_ACCENT, PURPLE_ACCENT,
    TEXT_PRIMARY, TEXT_MUTED, FONT_TITLE, FONT_HEADING, FONT_BODY, setup_ttk_styles
)
from .encrypt_tab import EncryptTab
from .decrypt_tab import DecryptTab
from .how_it_works_tab import HowItWorksTab

class VCSApp(tk.Tk):
    """
    Main desktop window for the Visual Cryptography application.
    Coordinates the tabs, sets up styles, and displays the dynamic gradient header.
    """
    def __init__(self):
        super().__init__()
        
        self.title("Visual Cryptography System - Naor-Shamir VCS")
        self.configure(bg=BG_DARK)
        
        # Window sizing and centering
        window_width = 1000
        window_height = 720
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        x_c = int((screen_width - window_width) / 2)
        y_c = int((screen_height - window_height) / 2)
        
        self.geometry(f"{window_width}x{window_height}+{x_c}+{y_c}")
        self.minimum_width = 850
        self.minimum_height = 650
        self.minsize(self.minimum_width, self.minimum_height)
        
        # Setup modern styles
        setup_ttk_styles()
        
        # State variables for header gradient resizing
        self.gradient_tk = None
        self.header_bg_lbl = None
        
        # Build UI Structure
        self._build_header()
        self._build_instructions_bar()
        self._build_tabs()
        
    def _build_header(self):
        # Header container
        self.header_frame = tk.Frame(self, bg=BG_DARK, height=100)
        self.header_frame.pack(fill="x", side="top")
        self.header_frame.pack_propagate(False)
        
        # Label to hold our generated gradient background
        self.header_bg_lbl = tk.Label(self.header_frame, bg=BG_DARK)
        self.header_bg_lbl.place(x=0, y=0, relwidth=1, relheight=1)
        
        # Title and Lock Icon
        self.title_lbl = tk.Label(
            self.header_frame, 
            text="🔒 VISUAL CRYPTOGRAPHY SYSTEM", 
            bg="#FFFFFF", # temporary fallback bg
            fg=PURPLE_ACCENT, # Use Indigo for high-contrast premium feel
            font=FONT_TITLE
        )
        self.title_lbl.place(x=25, y=12)
        
        # Subtitle
        self.subtitle_lbl = tk.Label(
            self.header_frame,
            text="Naor-Shamir 2-out-of-2 Secret Sharing Cryptosystem (1994)",
            bg="#FFFFFF",
            fg=TEXT_PRIMARY,
            font=FONT_HEADING
        )
        self.subtitle_lbl.place(x=25, y=50)
        
        # Bind resize event to adjust header background gradient
        self.header_frame.bind("<Configure>", self._resize_header_gradient)
        
    def _resize_header_gradient(self, event):
        w = event.width
        h = event.height
        if w <= 0 or h <= 0:
            return
            
        try:
            # Generate a smooth horizontal light linear gradient
            # Start: #FFFFFF (White), End: #F1F5F9 (Slate-100)
            grad = Image.new('RGB', (w, h), (255, 255, 255))
            
            c_left = (255, 255, 255)
            c_right = (241, 245, 249)
            
            for x in range(w):
                t = x / (w - 1)
                
                # Blend left to right
                r = int(c_left[0] + t * (c_right[0] - c_left[0]))
                g = int(c_left[1] + t * (c_right[1] - c_left[1]))
                b = int(c_left[2] + t * (c_right[2] - c_left[2]))
                
                for y in range(h):
                    grad.putpixel((x, y), (r, g, b))
                    
            # Draw thin bottom border Indigo highlight line (79, 70, 229 is #4F46E5)
            draw = ImageDraw.Draw(grad)
            draw.line([(0, h-1), (w-1, h-1)], fill=(79, 70, 229), width=2)
            
            self.gradient_tk = ImageTk.PhotoImage(grad)
            self.header_bg_lbl.configure(image=self.gradient_tk)
            
            # Match child labels back to transparent appearance
            # By reading the pixel color from gradient at label coordinates
            self.title_lbl.configure(bg=self._rgb_to_hex(grad.getpixel((25, 20))))
            self.subtitle_lbl.configure(bg=self._rgb_to_hex(grad.getpixel((25, 55))))
        except Exception:
            pass # Fallback to flat backgrounds if layout math throws temporary zero widths
            
    def _rgb_to_hex(self, rgb):
        return '#{:02x}{:02x}{:02x}'.format(*rgb)
        
    def _build_instructions_bar(self):
        self.inst_frame = tk.Frame(self, bg=ALT_BG, height=35, highlightbackground=BORDER_COLOR, highlightthickness=1)
        self.inst_frame.pack(fill="x", side="top")
        self.inst_frame.pack_propagate(False)
        
        self.inst_lbl = tk.Label(
            self.inst_frame, 
            text="INFO: Awaiting tab initialization...", 
            bg=ALT_BG, 
            fg=CYAN_ACCENT, 
            font=(FONT_BODY[0], 9, "italic")
        )
        self.inst_lbl.pack(padx=20, pady=6, anchor="w")
        
    def _build_tabs(self):
        # Configure Notebook style
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=(15, 20))
        
        # Instantiate Tab modules
        self.tab_encrypt = EncryptTab(self.notebook)
        self.tab_decrypt = DecryptTab(self.notebook)
        self.tab_howitworks = HowItWorksTab(self.notebook)
        
        # Add to Notebook
        self.notebook.add(self.tab_encrypt, text="  ENCRYPT  ")
        self.notebook.add(self.tab_decrypt, text="  DECRYPT  ")
        self.notebook.add(self.tab_howitworks, text="  HOW IT WORKS  ")
        
        # Bind notebook changes to instructions update
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_change)
        
    def _on_tab_change(self, event):
        active_tab = self.notebook.index(self.notebook.select())
        if active_tab == 0:
            self.inst_lbl.configure(
                text="ENCRYPT MODULE: Upload any secret image. Click 'Encrypt' to split into two randomized shares, then save both shares individually.",
                fg=CYAN_ACCENT
            )
        elif active_tab == 1:
            self.inst_lbl.configure(
                text="DECRYPT MODULE: Upload Share 1 and Share 2 images. Click 'Decrypt' to digitally overlay the shares and reconstruct the secret.",
                fg=CYAN_ACCENT
            )
        elif active_tab == 2:
            self.inst_lbl.configure(
                text="HOW IT WORKS: Learn the mathematics of Visual Cryptography Scheme, subpixel expansion matrix, and check out the Python source code.",
                fg=CYAN_ACCENT
            )
            
if __name__ == "__main__":
    app = VCSApp()
    app.mainloop()
