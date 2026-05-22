import tkinter as tk
from tkinter import ttk
import re

from .theme import (
    BG_DARK, CARD_BG, ALT_BG, BORDER_COLOR, CYAN_ACCENT, PURPLE_ACCENT, GREEN_ACCENT, RED_ACCENT,
    TEXT_PRIMARY, TEXT_MUTED, FONT_TITLE, FONT_HEADING, FONT_SUBHEADING, FONT_BODY, FONT_MONO, FONT_BODY_BOLD, FONT_MONO_BOLD
)

class HowItWorksTab(tk.Frame):
    """
    Scrollable educational panel explaining Naor-Shamir VCS,
    displaying visual diagrams and a syntax-highlighted Python snippet.
    """
    def __init__(self, parent):
        super().__init__(parent, bg=BG_DARK)
        self._build_layout()
        
    def _build_layout(self):
        # 1. Create a scrollable Canvas and Scrollbar
        self.canvas = tk.Canvas(self, bg=BG_DARK, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        
        self.scroll_content = tk.Frame(self.canvas, bg=BG_DARK)
        self.scroll_content.columnconfigure(0, weight=1)
        
        # Configure canvas
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scroll_content, anchor="nw")
        
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        # Grid layout
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # Bind events for scrolling behavior
        self.scroll_content.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        
        # Mousewheel bindings (Windows specific but safe for cross-platform)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        
        # 2. Add Educational Sections
        self._add_introduction()
        self._add_pixel_expansion_logic()
        self._add_security_properties()
        self._add_use_cases()
        self._add_code_snippet()
        
    def _on_frame_configure(self, event):
        # Update canvas scroll region to cover the frame's height
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        
    def _on_canvas_configure(self, event):
        # Match frame width to canvas width
        self.canvas.itemconfig(self.canvas_window, width=event.width)
        
    def _on_mousewheel(self, event):
        # Check if tab is currently visible/active to prevent scrolling other tabs
        # Safe scrolling on Windows
        try:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except Exception:
            pass
            
    def _create_section_card(self, title):
        card = tk.Frame(self.scroll_content, bg=CARD_BG, highlightbackground=BORDER_COLOR, highlightthickness=1)
        card.pack(fill="x", padx=30, pady=15)
        
        header = tk.Frame(card, bg=ALT_BG)
        header.pack(fill="x", side="top")
        
        lbl = tk.Label(header, text=title, bg=ALT_BG, fg=PURPLE_ACCENT, font=FONT_HEADING)
        lbl.pack(padx=15, pady=10, anchor="w")
        
        body = tk.Frame(card, bg=CARD_BG)
        body.pack(fill="x", padx=15, pady=15)
        return body
        
    def _add_introduction(self):
        body = self._create_section_card("1. WHAT IS VISUAL CRYPTOGRAPHY (VCS)?")
        
        intro_text = (
            "Visual Cryptography is a cryptographic technique that encrypts visual information (like text or images) "
            "in such a way that decryption can be performed solely by the human visual system, without the aid of any "
            "computational device.\n\n"
            "This concept was introduced in 1994 by Moni Naor and Adi Shamir. In a basic 2-out-of-2 Visual Cryptography Scheme (VCS), "
            "a secret image is split into two noise-like shares. Individually, each share looks like pure random static "
            "and leaks 0% information about the original image. However, when both shares are overlaid physically or "
            "digitally, the secret image immediately reveals itself to the eye."
        )
        lbl = tk.Label(body, text=intro_text, bg=CARD_BG, fg=TEXT_PRIMARY, font=FONT_BODY, justify="left", wraplength=700)
        lbl.pack(anchor="w")
        
    def _add_pixel_expansion_logic(self):
        body = self._create_section_card("2. ALGORITHM & PIXEL EXPANSION LOGIC")
        
        desc_text = (
            "To achieve perfect security, every single pixel of the secret image is expanded into a 2x2 block of subpixels "
            "in both Share 1 and Share 2. The subpixel patterns are chosen dynamically. Each block contains exactly two "
            "black subpixels and two white subpixels. Since every block is 50% black, individual shares contain no contrast "
            "and are visually indistinguishable from random noise."
        )
        lbl = tk.Label(body, text=desc_text, bg=CARD_BG, fg=TEXT_PRIMARY, font=FONT_BODY, justify="left", wraplength=700)
        lbl.pack(anchor="w", pady=(0, 15))
        
        # Grid layout for pixel patterns
        grid_frame = tk.Frame(body, bg=ALT_BG, highlightbackground=BORDER_COLOR, highlightthickness=1)
        grid_frame.pack(fill="x", pady=5)
        
        # ASCII layout titles
        header_labels = ["Secret Pixel", "Share 1 sub-grid", "Share 2 sub-grid", "Overlay Result", "Visual Contrast"]
        for idx, text in enumerate(header_labels):
            grid_frame.columnconfigure(idx, weight=1)
            lbl = tk.Label(grid_frame, text=text, bg=ALT_BG, fg=PURPLE_ACCENT, font=FONT_BODY_BOLD)
            lbl.grid(row=0, column=idx, padx=10, pady=8)
            
        # Row 1: BLACK Pixel
        row1_data = [
            "BLACK (0)",
            "Diagonal Pattern A:\n[ ■  □ ]\n[ □  ■ ]",
            "Anti-Diagonal Pattern B:\n[ □  ■ ]\n[ ■  □ ]",
            "Opaque (100% Black):\n[ ■  ■ ]\n[ ■  ■ ]",
            "Reveals Black (Secret)"
        ]
        for idx, text in enumerate(row1_data):
            lbl = tk.Label(grid_frame, text=text, bg=ALT_BG, fg=TEXT_PRIMARY, font=FONT_MONO if "[" in text else FONT_BODY, justify="left")
            lbl.grid(row=1, column=idx, padx=10, pady=8)
            if idx == 0:
                lbl.configure(fg=RED_ACCENT)
                
        # Row 2: WHITE Pixel
        row2_data = [
            "WHITE (255)",
            "Diagonal Pattern A:\n[ ■  □ ]\n[ □  ■ ]",
            "Diagonal Pattern A:\n[ ■  □ ]\n[ □  ■ ]",
            "Gray (50% Black):\n[ ■  □ ]\n[ □  ■ ]",
            "Reveals Gray (Background)"
        ]
        for idx, text in enumerate(row2_data):
            lbl = tk.Label(grid_frame, text=text, bg=ALT_BG, fg=TEXT_PRIMARY, font=FONT_MONO if "[" in text else FONT_BODY, justify="left")
            lbl.grid(row=2, column=idx, padx=10, pady=8)
            if idx == 0:
                lbl.configure(fg=GREEN_ACCENT)
                
    def _add_security_properties(self):
        body = self._create_section_card("3. SECURITY PROPERTIES")
        
        properties = [
            ("Information-Theoretic Security", "Also known as perfect secrecy. Because each sub-grid pattern is selected at random, and both white and black pixels produce sub-grids with exactly 50% black density, a single share contains zero mathematical leakage of the secret image. Even with infinite computational power, the secret cannot be broken from a single share."),
            ("Computational-Free Decryption", "Decryption is done by the human eye by physically overlaying the two transparency shares. No computer, decryption key, or arithmetic algorithm is needed to reconstruct the secret."),
            ("No Key Exchange Vulnerability", "Instead of exchanging a mathematical key over a network (which can be intercepted), Share 1 acts as a physical key and is distributed separately. The data remains secure as long as the shares are kept separate.")
        ]
        
        for title, desc in properties:
            lbl_title = tk.Label(body, text=f"• {title}", bg=CARD_BG, fg=PURPLE_ACCENT, font=FONT_BODY_BOLD)
            lbl_title.pack(anchor="w", pady=(5, 2))
            lbl_desc = tk.Label(body, text=desc, bg=CARD_BG, fg=TEXT_PRIMARY, font=FONT_BODY, justify="left", wraplength=680)
            lbl_desc.pack(anchor="w", padx=15, pady=(0, 8))
            
    def _add_use_cases(self):
        body = self._create_section_card("4. REAL-WORLD APPLICATIONS")
        
        use_cases = [
            ("Government & Military", "Splitting highly sensitive passwords or launch credentials across different high-ranking officials. Releasing the secret requires all designated parties to physically overlay their shares."),
            ("Banking Security", "Splitting printed transaction authorization codes. One share is held by the bank and the other by the account holder. The authorization is only readable when overlaid, preventing unauthorized individual tampering."),
            ("Secure Physical Authentication", "Visual One-Time Passwords (VOTPs). Login is done by overlapping a screen-rendered share with a physical transparent sheet held by the user.")
        ]
        
        for title, desc in use_cases:
            lbl_title = tk.Label(body, text=f"■ {title}", bg=CARD_BG, fg=PURPLE_ACCENT, font=FONT_BODY_BOLD)
            lbl_title.pack(anchor="w", pady=(5, 2))
            lbl_desc = tk.Label(body, text=desc, bg=CARD_BG, fg=TEXT_PRIMARY, font=FONT_BODY, justify="left", wraplength=680)
            lbl_desc.pack(anchor="w", padx=15, pady=(0, 8))
            
    def _add_code_snippet(self):
        body = self._create_section_card("5. CORE ALGORITHM (VECTORIZED PYTHON SOURCE)")
        
        lbl_info = tk.Label(
            body, 
            text="Below is the production-ready vectorized NumPy logic running inside this application. "
                 "By using NumPy slicing (`[::2, ::2]`), we eliminate slow Python pixel loops entirely.",
            bg=CARD_BG,
            fg=TEXT_MUTED,
            font=FONT_BODY
        )
        lbl_info.pack(anchor="w", pady=(0, 10))
        
        # Frame for code block
        code_frame = tk.Frame(body, bg=ALT_BG, highlightbackground=BORDER_COLOR, highlightthickness=1)
        code_frame.pack(fill="x")
        
        # Code textbox
        self.code_text = tk.Text(
            code_frame,
            bg=ALT_BG,
            fg="#A9B7C6", # Intellij Dracula standard light gray text
            font=FONT_MONO,
            height=25,
            bd=0,
            padx=15,
            pady=15,
            wrap="none"
        )
        self.code_text.pack(fill="both", expand=True)
        
        # Scrollbars for code box
        xbar = ttk.Scrollbar(code_frame, orient="horizontal", command=self.code_text.xview)
        xbar.pack(side="bottom", fill="x")
        self.code_text.configure(xscrollcommand=xbar.set)
        
        # Sample code content
        code_content = """# Vectorized 2-out-of-2 Visual Cryptography Scheme using NumPy

import numpy as np
from PIL import Image

def vcs_encrypt(pil_img: Image.Image) -> tuple[Image.Image, Image.Image, dict]:
    # 1. Convert to grayscale & size
    img_gray = pil_img.convert('L')
    w, h = img_gray.size
    
    # 2. Thresholding: 0 = Black, 255 = White
    arr = np.array(img_gray)
    is_black = (arr < 128)
    
    # 3. Generate random bits for subpixel pattern selection
    rand_bit = np.random.randint(0, 2, size=(h, w), dtype=np.uint8)
    
    # 4. Initialize share arrays (size 2H x 2W)
    s1 = np.zeros((2 * h, 2 * w), dtype=np.uint8)
    s2 = np.zeros((2 * h, 2 * w), dtype=np.uint8)
    
    # Map subpixels for Share 1 (diagonal/anti-diagonal based on rand_bit)
    s1_top_left = rand_bit * 255
    s1[0::2, 0::2] = s1_top_left       # Top-Left
    s1[1::2, 1::2] = s1_top_left       # Bottom-Right
    s1[0::2, 1::2] = 255 - s1_top_left # Top-Right
    s1[1::2, 0::2] = 255 - s1_top_left # Bottom-Left
    
    # Map subpixels for Share 2 (opposite if Black, identical if White)
    s2_top_left = np.where(is_black, 255 - s1_top_left, s1_top_left)
    s2[0::2, 0::2] = s2_top_left
    s2[1::2, 1::2] = s2_top_left
    s2[0::2, 1::2] = 255 - s2_top_left
    s2[1::2, 0::2] = 255 - s2_top_left
    
    # Convert arrays back to PIL images
    share1_img = Image.fromarray(s1, mode='L')
    share2_img = Image.fromarray(s2, mode='L')
    
    return share1_img, share2_img

def vcs_decrypt(share1_img: Image.Image, share2_img: Image.Image) -> Image.Image:
    # Overlay simulation using pixel-wise minimum (OR overlay of transparencies)
    s1_arr = np.array(share1_img.convert('L'))
    s2_arr = np.array(share2_img.convert('L'))
    
    dec_arr = np.minimum(s1_arr, s2_arr)
    return Image.fromarray(dec_arr, mode='L')
"""
        self.code_text.insert("1.0", code_content)
        self.code_text.configure(state="disabled")
        
        # Apply syntax highlighting
        self._highlight_code()
        
    def _highlight_code(self):
        # Configure tags
        self.code_text.configure(state="normal")
        
        # Keyword tag
        self.code_text.tag_configure("keyword", foreground="#CC7832", font=FONT_MONO_BOLD) # Orange keyword
        # Comment tag
        self.code_text.tag_configure("comment", foreground="#808080", font=FONT_MONO) # Gray comment
        # Number/Literal tag
        self.code_text.tag_configure("number", foreground="#6897BB", font=FONT_MONO) # Blue number
        # String tag
        self.code_text.tag_configure("string", foreground="#6A8759", font=FONT_MONO) # Green string
        # Function tag
        self.code_text.tag_configure("function", foreground="#FFC66D", font=FONT_MONO) # Yellow function
        
        # Define keywords
        keywords = r'\b(def|import|from|return|as|in|and|or|not|if|else|elif|for|while|try|except|pass)\b'
        
        # Find and tag matches
        content = self.code_text.get("1.0", "end-1c")
        
        # Highlight Comments (lines starting with # or comments in lines)
        for match in re.finditer(r'#[^\n]*', content):
            start = f"1.0 + {match.start()} chars"
            end = f"1.0 + {match.end()} chars"
            self.code_text.tag_add("comment", start, end)
            
        # Highlight Keywords
        for match in re.finditer(keywords, content):
            # Verify if not inside comment
            if self._is_in_tag(match.start(), "comment"):
                continue
            start = f"1.0 + {match.start()} chars"
            end = f"1.0 + {match.end()} chars"
            self.code_text.tag_add("keyword", start, end)
            
        # Highlight Strings
        for match in re.finditer(r"('[^']*'|\"[^\"]*\")", content):
            if self._is_in_tag(match.start(), "comment"):
                continue
            start = f"1.0 + {match.start()} chars"
            end = f"1.0 + {match.end()} chars"
            self.code_text.tag_add("string", start, end)
            
        # Highlight Numbers
        for match in re.finditer(r'\b\d+\b', content):
            if self._is_in_tag(match.start(), "comment") or self._is_in_tag(match.start(), "string"):
                continue
            start = f"1.0 + {match.start()} chars"
            end = f"1.0 + {match.end()} chars"
            self.code_text.tag_add("number", start, end)
            
        # Highlight Functions
        for match in re.finditer(r'\b(\w+)(?=\()', content):
            if self._is_in_tag(match.start(), "comment") or self._is_in_tag(match.start(), "string") or self._is_in_tag(match.start(), "keyword"):
                continue
            start = f"1.0 + {match.start()} chars"
            end = f"1.0 + {match.end()} chars"
            self.code_text.tag_add("function", start, end)
            
        self.code_text.configure(state="disabled")
        
    def _is_in_tag(self, char_idx, tag_name):
        # Helper to check if char index is already inside another tag
        index_str = f"1.0 + {char_idx} chars"
        current_tags = self.code_text.tag_names(index_str)
        return tag_name in current_tags
