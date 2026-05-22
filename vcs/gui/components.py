import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from .theme import (
    CARD_BG, ALT_BG, BORDER_COLOR, CYAN_ACCENT, PURPLE_ACCENT, RED_ACCENT, GREEN_ACCENT,
    TEXT_PRIMARY, TEXT_MUTED, FONT_BODY_BOLD, FONT_HEADING, FONT_SUBHEADING, FONT_BODY
)

def make_thumbnail(pil_img, max_size=(240, 240)):
    """
    Resizes a PIL image to fit within max_size while maintaining aspect ratio.
    """
    img = pil_img.copy()
    img.thumbnail(max_size, Image.Resampling.LANCZOS)
    return img

class StyledButton(tk.Frame):
    """
    A flat styled button with smooth hover effects and responsive visual states.
    """
    def __init__(self, parent, text, command, bg_color=PURPLE_ACCENT, hover_color=None, fg_color=None, font=FONT_BODY_BOLD, padding=(16, 8), **kwargs):
        # Dynamically set clean text and hover colors depending on button background
        if bg_color == PURPLE_ACCENT:
            if fg_color is None: fg_color = "#FFFFFF"
            if hover_color is None: hover_color = "#3730A3" # Darker Indigo
        elif bg_color == RED_ACCENT:
            if fg_color is None: fg_color = "#FFFFFF"
            if hover_color is None: hover_color = "#DC2626" # Darker Red
        elif bg_color == GREEN_ACCENT:
            if fg_color is None: fg_color = "#FFFFFF"
            if hover_color is None: hover_color = "#059669" # Darker Emerald
        elif bg_color == ALT_BG or bg_color == "#F1F5F9":
            if fg_color is None: fg_color = TEXT_PRIMARY
            if hover_color is None: hover_color = "#E2E8F0" # Darker Slate-100 to Slate-200
        else:
            if fg_color is None: fg_color = TEXT_PRIMARY
            if hover_color is None: hover_color = ALT_BG

        super().__init__(parent, bg=bg_color, highlightbackground=BORDER_COLOR, highlightthickness=1, **kwargs)
        self.command = command
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.fg_color = fg_color
        self._disabled = False
        
        self.label = tk.Label(self, text=text, bg=bg_color, fg=fg_color, font=font, cursor="hand2")
        px, py = padding
        self.label.pack(fill="both", expand=True, padx=px, pady=py)
        
        self.bind_events(self)
        self.bind_events(self.label)
        
    def bind_events(self, widget):
        widget.bind("<Enter>", self._on_enter)
        widget.bind("<Leave>", self._on_leave)
        widget.bind("<Button-1>", self._on_press)
        widget.bind("<ButtonRelease-1>", self._on_release)
        
    def _on_enter(self, event):
        if self._disabled:
            return
        self.configure(bg=self.hover_color)
        self.label.configure(bg=self.hover_color)
        
    def _on_leave(self, event):
        if self._disabled:
            return
        self.configure(bg=self.bg_color)
        self.label.configure(bg=self.bg_color)
        
    def _on_press(self, event):
        if self._disabled:
            return
        self.configure(highlightbackground=CYAN_ACCENT)
        
    def _on_release(self, event):
        if self._disabled:
            return
        self.configure(highlightbackground=BORDER_COLOR)
        if self.command:
            self.command()
            
    def set_text(self, text):
        self.label.configure(text=text)
        
    def configure_button(self, state=None, bg=None):
        if bg:
            self.bg_color = bg
            # Dynamically adjust fg and hover colors if bg is updated
            if bg == PURPLE_ACCENT:
                self.fg_color = "#FFFFFF"
                self.hover_color = "#3730A3"
            elif bg == RED_ACCENT:
                self.fg_color = "#FFFFFF"
                self.hover_color = "#DC2626"
            elif bg == GREEN_ACCENT:
                self.fg_color = "#FFFFFF"
                self.hover_color = "#059669"
            elif bg == ALT_BG or bg == "#F1F5F9":
                self.fg_color = TEXT_PRIMARY
                self.hover_color = "#E2E8F0"
            self.configure(bg=bg)
            self.label.configure(bg=bg)

        if state == "disabled":
            self._disabled = True
            self.label.configure(cursor="arrow", fg=TEXT_MUTED)
        elif state == "normal":
            self._disabled = False
            self.label.configure(cursor="hand2", fg=self.fg_color)

class CardFrame(tk.Frame):
    """
    A custom layout frame with a thin border and structured title header.
    """
    def __init__(self, parent, title=None, **kwargs):
        super().__init__(parent, bg=CARD_BG, highlightbackground=BORDER_COLOR, highlightthickness=1, **kwargs)
        if title:
            self.header = tk.Frame(self, bg=ALT_BG, highlightbackground=BORDER_COLOR, highlightthickness=1)
            self.header.pack(fill="x", side="top")
            self.title_lbl = tk.Label(self.header, text=title, bg=ALT_BG, fg=PURPLE_ACCENT, font=FONT_HEADING) # Use Indigo for high-contrast title
            self.title_lbl.pack(padx=12, pady=8, anchor="w")

class ImageBox(tk.Frame):
    """
    A placeholder display container that keeps a fixed size and handles aspect-ratio correct thumbnails.
    """
    def __init__(self, parent, width=280, height=280, title="IMAGE CONTAINER", placeholder_text="No Image Loaded\nClick Upload Below", **kwargs):
        super().__init__(parent, bg=CARD_BG, width=width, height=height, highlightbackground=BORDER_COLOR, highlightthickness=1, **kwargs)
        self.pack_propagate(False)
        self.width = width
        self.height = height
        self.placeholder_text = placeholder_text
        self.pil_image = None
        self.tk_image = None
        
        # Header Label
        self.title_lbl = tk.Label(self, text=title, bg=CARD_BG, fg=PURPLE_ACCENT, font=FONT_SUBHEADING) # Use Indigo for high-contrast subtitle
        self.title_lbl.pack(fill="x", pady=(8, 4))
        
        # Inner Frame for Image Display
        self.preview_lbl = tk.Label(self, text=placeholder_text, bg=ALT_BG, fg=TEXT_MUTED, font=FONT_BODY, highlightbackground=BORDER_COLOR, highlightthickness=1, justify="center")
        self.preview_lbl.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        
    def set_image(self, pil_img):
        self.pil_image = pil_img
        if pil_img:
            # Account for margins in max_size calculation
            thumb = make_thumbnail(pil_img, max_size=(self.width - 32, self.height - 64))
            self.tk_image = ImageTk.PhotoImage(thumb)
            self.preview_lbl.configure(image=self.tk_image, text="")
        else:
            self.tk_image = None
            self.preview_lbl.configure(image="", text=self.placeholder_text)
            
    def get_image(self):
        return self.pil_image
