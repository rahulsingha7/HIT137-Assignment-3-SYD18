import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import cv2

from image_processor import ImageProcessor
from game_logic import GameLogic


class FindDifferenceApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Find the Differences Game - HIT137 Assignment 3")
        self.root.geometry("1100x700")
        self.root.resizable(False, False)

        self.original_image = None
        self.modified_image = None

        self.original_photo = None
        self.modified_photo = None

        self.image_processor = ImageProcessor()
        self.game_logic = GameLogic()
        self.differences = []

        self.setup_gui()

    def setup_gui(self):
        title_label = tk.Label(
            self.root,
            text="Find the Differences Game",
            font=("Arial", 22, "bold")
        )
        title_label.pack(pady=10)

        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)

        load_button = tk.Button(
            button_frame,
            text="Load Image",
            font=("Arial", 12),
            width=15,
            command=self.load_image
        )
        load_button.grid(row=0, column=0, padx=10)

        self.reveal_button = tk.Button(
            button_frame,
            text="Reveal",
            font=("Arial", 12),
            width=15,
            state=tk.DISABLED,
            command=self.reveal_differences
        )
        self.reveal_button.grid(row=0, column=1, padx=10)

        self.status_label = tk.Label(
            self.root,
            text="Please load an image to start.",
            font=("Arial", 12)
        )
        self.status_label.pack(pady=5)

        self.counter_label = tk.Label(
            self.root,
            text="Remaining: 0    Mistakes: 0 / 3",
            font=("Arial", 12, "bold")
        )
        self.counter_label.pack(pady=5)

        image_frame = tk.Frame(self.root)
        image_frame.pack(pady=20)

        left_frame = tk.Frame(image_frame)
        left_frame.grid(row=0, column=0, padx=20)

        right_frame = tk.Frame(image_frame)
        right_frame.grid(row=0, column=1, padx=20)

        original_text = tk.Label(
            left_frame,
            text="Original Image",
            font=("Arial", 14, "bold")
        )
        original_text.pack()

        modified_text = tk.Label(
            right_frame,
            text="Modified Image",
            font=("Arial", 14, "bold")
        )
        modified_text.pack()

        self.original_label = tk.Label(
            left_frame,
            width=500,
            height=400,
            bg="lightgray",
            text="Original image will appear here"
        )
        self.original_label.pack(pady=10)

        self.modified_label = tk.Label(
            right_frame,
            width=500,
            height=400,
            bg="lightgray",
            text="Modified image will appear here"
        )
        self.modified_label.pack(pady=10)

        # Player can only click on the modified/right-side image
        self.modified_label.bind("<Button-1>", self.handle_image_click)

    def load_image(self):
        file_path = filedialog.askopenfilename(
            title="Select an image",
            filetypes=[
                ("Image Files", "*.jpg *.jpeg *.png *.bmp"),
                ("JPEG Files", "*.jpg *.jpeg"),
                ("PNG Files", "*.png"),
                ("BMP Files", "*.bmp")
            ]
        )

        if not file_path:
            return

        image = cv2.imread(file_path)

        if image is None:
            messagebox.showerror("Error", "Could not load the selected image.")
            return

        # Convert OpenCV BGR image to RGB for Tkinter/Pillow display
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        # Resize image using ImageProcessor class
        image = self.image_processor.resize_image(
            image,
            max_width=500,
            max_height=400
        )

        self.original_image = image.copy()

        # Create modified image and generate 5 differences
        self.modified_image, self.differences = self.image_processor.create_modified_image(
            self.original_image
        )

        # Start/reset game logic for the new image
        self.game_logic.start_new_game(self.differences)

        self.display_images()

        self.reveal_button.config(state=tk.NORMAL)
        self.status_label.config(
            text="Image loaded successfully. Click the modified image to find 5 differences."
        )
        self.counter_label.config(text=self.game_logic.get_status_text())

    def handle_image_click(self, event):
        if self.original_image is None or self.modified_image is None:
            messagebox.showinfo("No Image", "Please load an image first.")
            return

        click_x = event.x
        click_y = event.y

        result, difference = self.game_logic.check_click(click_x, click_y)

        if result == "correct":
            self.draw_circle_on_difference(difference, color=(255, 0, 0))
            self.status_label.config(text="Correct! You found a difference.")

        elif result == "completed":
            if difference is not None:
                self.draw_circle_on_difference(difference, color=(255, 0, 0))

            self.status_label.config(
                text="Congratulations! You found all 5 differences."
            )
            self.reveal_button.config(state=tk.DISABLED)
            messagebox.showinfo(
                "Game Complete",
                "Congratulations! You found all 5 differences."
            )

        elif result == "wrong":
            self.status_label.config(text="Wrong click. Try again.")

        elif result == "locked":
            self.status_label.config(
                text="Game locked. You reached 3 mistakes."
            )
            self.reveal_button.config(state=tk.DISABLED)
            messagebox.showwarning(
                "Game Over",
                "You reached 3 mistakes. No more guesses allowed."
            )

        self.counter_label.config(text=self.game_logic.get_status_text())
        self.display_images()

    def draw_circle_on_difference(self, difference, color):
        center_x, center_y = difference.get_center()
        radius = max(difference.width, difference.height) // 2 + 8

        cv2.circle(
            self.original_image,
            (center_x, center_y),
            radius,
            color,
            3
        )

        cv2.circle(
            self.modified_image,
            (center_x, center_y),
            radius,
            color,
            3
        )

    def reveal_differences(self):
        if self.original_image is None or self.modified_image is None:
            messagebox.showinfo("No Image", "Please load an image first.")
            return

        unfound_differences = self.game_logic.reveal_all()

        for difference in unfound_differences:
            self.draw_circle_on_difference(difference, color=(0, 0, 255))

        self.status_label.config(
            text="All unfound differences have been revealed in blue."
        )
        self.counter_label.config(text=self.game_logic.get_status_text())
        self.reveal_button.config(state=tk.DISABLED)

        self.display_images()

    def display_images(self):
        if self.original_image is None or self.modified_image is None:
            return

        original_pil = Image.fromarray(self.original_image)
        modified_pil = Image.fromarray(self.modified_image)

        self.original_photo = ImageTk.PhotoImage(original_pil)
        self.modified_photo = ImageTk.PhotoImage(modified_pil)

        self.original_label.config(image=self.original_photo, text="")
        self.modified_label.config(image=self.modified_photo, text="")

    def run(self):
        self.root.mainloop()