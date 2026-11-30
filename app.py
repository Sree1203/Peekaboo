from PIL import Image, ImageTk, ImageGrab
from google import genai
from config import GEMINI_API_KEY
import customtkinter as ctk
import random

client = genai.Client(
    api_key=GEMINI_API_KEY
)

selected_image = None

ctk.set_appearance_mode("light")

app = ctk.CTk()
app.title("Peekaboo")
app.geometry("400x600")

bubble = ctk.CTkLabel(
    app,
    text="",
    font=("Comic Sans MS", 18),
    fg_color="#FFF2A5",
    corner_radius=20,
    text_color="#333333",
    wraplength=320,
    width=320,
    height=100
)

def start_selection():

    select_button.pack_forget()

    cat.configure(image=crayon_cat)

    bubble.configure(
        text="Draw! 🖍️"
    )

    bubble.pack(before=cat, pady=(10, 5))

    app.grid_rowconfigure(0, weight=1)

    desktop_image = ImageGrab.grab()
    desktop_image.save("test_screenshot.png")
    desktop_photo = ImageTk.PhotoImage(desktop_image)
    draw_window = ctk.CTkToplevel(app)
    draw_window.title("Peekaboo Drawing Mode")

    draw_window.state("zoomed")

    canvas = ctk.CTkCanvas(
        draw_window,
        bg="white"
    )
    canvas.pack(fill="both", expand=True)

    canvas.desktop_photo = desktop_photo

    canvas.create_image(
        0,
        0,
        anchor="nw",
        image=desktop_photo
    )

    cat_photo = ImageTk.PhotoImage(
        Image.open("assets/cat_crayon.png").resize((150, 150))
    )

    canvas.cat_photo = cat_photo

    cat_cursor = canvas.create_image(
        300,
        200,
        image=cat_photo
    )

    last_x = None
    last_y = None

    start_x = None
    start_y = None

    points_drawn = 0

    min_x = None
    min_y = None

    max_x = None
    max_y = None


    def start_draw(event):
        nonlocal last_x, last_y, start_x, start_y
        nonlocal min_x, min_y, max_x, max_y

        points_drawn = 0

        start_x = event.x
        start_y = event.y

        min_x = event.x
        min_y = event.y

        max_x = event.x
        max_y = event.y

        last_x = event.x
        last_y = event.y


    def draw(event):
        nonlocal last_x, last_y, points_drawn
        nonlocal min_x, min_y, max_x, max_y

        canvas.coords(
            cat_cursor,
            event.x + 40,
            event.y + 40
        )

        canvas.create_line(
            last_x,
            last_y,
            event.x,
            event.y,
            fill="#4A90E2",
            width=8,
            smooth=True
        )

        last_x = event.x
        last_y = event.y
        points_drawn += 1

        min_x = min(min_x, event.x)
        min_y = min(min_y, event.y)

        max_x = max(max_x, event.x)
        max_y = max(max_y, event.y)

        if start_x is not None:

            distance = (
                (event.x - start_x) ** 2 +
                (event.y - start_y) ** 2
            ) ** 0.5

            print("Distance:", distance)

            if distance < 25 and points_drawn > 40:

                print("CIRCLE DETECTED!")
                print("Selected Area:")
                print("Left:", min_x)
                print("Top:", min_y)
                print("Right:", max_x)
                print("Bottom:", max_y)

                screenshot = ImageGrab.grab()

                canvas_left = canvas.winfo_rootx()
                canvas_top = canvas.winfo_rooty()

                global selected_image

                cropped = screenshot.crop(
                    (
                        canvas_left + min_x,
                        canvas_top + min_y,
                        canvas_left + max_x,
                        canvas_top + max_y
                    )
                )

                selected_image = cropped

                # canvas.delete("all")

                # draw_window.destroy()

                bubble.configure(
                    text=f"Nice circle! 👀"
                )

                bubble.pack(
                    before=cat,
                    pady=(10, 5)
                )

                explain_button.pack(before=cat, pady=3)
                retry_button.pack(before=cat, pady=3)

                cat.configure(image=normal_cat)

    def move_cat(event):

        canvas.coords(
            cat_cursor,
            event.x + 20,
            event.y + 8
        )

    canvas.bind("<Button-1>", start_draw)
    canvas.bind("<B1-Motion>", draw)
    canvas.bind("<Motion>", move_cat)

select_button = ctk.CTkButton(
    app,
    text="✏️ Start Selecting",
    command=start_selection
)

from google import genai
from config import GEMINI_API_KEY

client = genai.Client(
    api_key=GEMINI_API_KEY
)

def explain_selection():

    global selected_image

    if selected_image is None:

        bubble.configure(
            text="🐱 I don't see anything to explain yet!"
        )
        return

    bubble.configure(
        text="🐱 Let me think..."
    )

    app.update()

    try:

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                """
                You are Peekaboo, a cute study cat.

                Explain what is shown in the image.

                Use simple student-friendly language.

                Use at most 3 short sentences.

                If it is:
                - a diagram, explain the concept
                - code, explain the code
                - a puzzle, explain the pattern
                """,
                selected_image
            ]
        )

        bubble.configure(
            text=response.text
        )

    except Exception as e:

        bubble.configure(
            text=f"🐾 Oops!\n{e}"
        )

def try_again():
    bubble.configure(
        text="Circle something else! 🖍️"
    )

explain_button = ctk.CTkButton(
    app,
    text="✨ Explain",
    command=explain_selection
)

retry_button = ctk.CTkButton(
    app,
    text="🔄 Try Again",
    command=try_again
)

# Load your cat image
normal_cat = ctk.CTkImage(
    light_image=Image.open("assets/cat.png"),
    size=(220, 220)
)

crayon_cat = ctk.CTkImage(
    light_image=Image.open("assets/cat_crayon.png"),
    size=(220, 220)
)

cat = ctk.CTkLabel(
    app,
    image=normal_cat,
    text=""
)

cat.pack(side="bottom", pady=20)


def hide_bubble():
    bubble.pack_forget()
    select_button.pack_forget()

    explain_button.pack_forget()
    retry_button.pack_forget()


def pet_clicked(event):

    messages = [
        "Peekaboo! What needs explaining? ✏️",
        "Found something confusing? 👀",
        "I'll help you figure it out! 🐾",
        "Circle it and I'll take a look! ✨",
        "What caught your attention? 🌸"
    ]

    bubble.configure(
        text=random.choice(messages)
    )

    bubble.pack(before=cat, pady=(10, 5))

    select_button.pack(before=cat, pady=5)

    app.after(3000, hide_bubble)

cat.bind("<Double-Button-1>", pet_clicked)

app.mainloop()