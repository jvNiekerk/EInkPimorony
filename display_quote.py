import os
import textwrap
import openai
from inky.auto import auto
from PIL import Image, ImageDraw, ImageFont

# 1. Initialize Inky Impression display
inky_display = auto()  # Auto-detects the Inky Impression display:contentReference[oaicite:3]{index=3}
WIDTH, HEIGHT = inky_display.width, inky_display.height

# 2. Prepare a new PIL image canvas with white background
img = Image.new("P", (WIDTH, HEIGHT), color=inky_display.WHITE)  # "P" mode for palette images:contentReference[oaicite:4]{index=4}
draw = ImageDraw.Draw(img)

# 3. Define font and size for the quote text
try:
    from font_fredoka_one import FredokaOne  # Pimoroni's example font (already installed with Inky library):contentReference[oaicite:5]{index=5}
    font = ImageFont.truetype(FredokaOne, 40)  # 40-point FredokaOne font
except ImportError:
    font = ImageFont.load_default()

# 4. Generate an inspirational quote via OpenAI ChatGPT API
openai.api_key = os.getenv("OPENAI_API_KEY")  # ensure your API key is set in the environment:contentReference[oaicite:6]{index=6}
prompt = ("Provide an inspirational quote about thoughtful decision-making, "
          "inspired by Daniel Kahneman's 'Thinking, Fast and Slow'. "
          "Keep it concise and do not add any commentary or attribution.")
response = openai.ChatCompletion.create(
    model="gpt-3.5-turbo",  # or 'gpt-4' if available
    messages=[{"role": "user", "content": prompt}],
    max_tokens=100,
    temperature=0.7
)
quote_text = response["choices"][0]["message"]["content"].strip()  # extract the generated quote text:contentReference[oaicite:7]{index=7}

# 5. Optional: Wrap text to fit the display width
max_width = int(WIDTH * 0.9)  # margin of 5% on each side
lines = []
if quote_text:
    # Use textwrap to break the quote into multiple lines that fit the screen width
    for line in textwrap.wrap(quote_text, width=40):  # 40 chars approx per line as a fallback
        # Refine each wrapped line to not exceed max pixel width
        while font.getlength(line) > max_width:  # getlength gives pixel width in PIL
            # If line is too long in pixels, reduce one word and put it on next line
            *first_parts, last_word = line.split(" ")
            if not first_parts: 
                break
            line = " ".join(first_parts)
            overflow = last_word  # this word will go to next line
        lines.append(line)
        # If a word was split off (overflow), start a new line with it
        if 'overflow' in locals():
            lines.append(overflow)
            overflow = None
else:
    lines = ["(No quote received)"]

# 6. Calculate text position to center it (horizontal & vertical)
line_height = font.getbbox("Ay")[3]  # approximate line height in pixels:contentReference[oaicite:8]{index=8}
total_text_height = line_height * len(lines)
y_start = (HEIGHT - total_text_height) // 2  # start vertically centered
for i, line in enumerate(lines):
    # Center each line horizontally
    text_width = font.getlength(line)
    x = (WIDTH - text_width) / 2
    y = y_start + i * line_height
    # Draw the text line in black
    draw.text((x, y), line, fill=inky_display.BLACK, font=font)  # draw each line of quote:contentReference[oaicite:9]{index=9}

# 7. Send the image to the e-ink display
inky_display.set_image(img)    # Load the PIL image into the Inky display buffer:contentReference[oaicite:10]{index=10}
inky_display.show()           # Refresh the physical display to show the new image:contentReference[oaicite:11]{index=11}

