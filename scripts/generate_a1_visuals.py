"""Create small, readable A1 grammar cards using Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "a1"
FONT_CANDIDATES = (
    "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/System/Library/Fonts/AppleSDGothicNeo.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
)

CARDS = {
    "greetings": ("BE: AM / IS / ARE", "Займенник підказує форму дієслова be.", [
        ("I", "AM", "I am Anna."), ("HE · SHE · IT", "IS", "She is happy."),
        ("YOU · WE · THEY", "ARE", "They are friends.")]),
    "family": ("FAMILY: РОДИНА Й СТОСУНКИ", "Родичі, множина та належність: my brother's name.", [
        ("PARENTS", "MOTHER + FATHER", "My parents are at home."),
        ("SIBLINGS", "BROTHER · SISTER", "I have two brothers and a sister."),
        ("COUSINS", "AUNT → COUSIN", "My aunt's son is my cousin.")]),
    "food": ("PRESENT SIMPLE: ЗВИЧКИ", "Для I / you / we / they дієслово без закінчення -s.", [
        ("ТВЕРДЖЕННЯ", "WE + EAT", "We eat apples every day."),
        ("ЗАПЕРЕЧЕННЯ", "WE + DON'T + EAT", "We don't eat apples."),
        ("ЗАПИТАННЯ", "DO + WE + EAT?", "Do we eat apples?")]),
    "home": ("THERE IS / THERE ARE", "IS — одна річ. ARE — дві або більше.", [
        ("ОДНА ЛАМПА", "THERE IS", "There is a lamp."),
        ("ДВІ КНИГИ", "THERE ARE", "There are two books."),
        ("ЗАПИТАННЯ", "IS → THERE", "Is there a lamp?")]),
    "routine": ("HE / SHE / IT: ДОДАЙ -S", "У Present Simple в ствердженні до дієслова додаємо -s.", [
        ("I", "GET UP", "I get up at seven."),
        ("HE", "GETS UP", "He gets up at seven."),
        ("ЗАПЕРЕЧЕННЯ", "DOESN'T + GET", "He doesn't get up early.")]),
    "school": ("THEY: ДІЄСЛОВО БЕЗ -S", "They — множина, тому дієслово має звичайну форму.", [
        ("ТВЕРДЖЕННЯ", "THEY + STUDY", "They study English."),
        ("ЗАПЕРЕЧЕННЯ", "THEY + DON'T + STUDY", "They don't study today."),
        ("ЗАПИТАННЯ", "DO + THEY + STUDY?", "Do they study English?")]),
    "travel": ("TO = КУДИ · BY = ЧИМ", "TO показує напрямок. BY вказує на транспорт.", [
        ("НАПРЯМОК", "GO TO WORK", "I go to work."),
        ("ТРАНСПОРТ", "BY BUS", "I go by bus."),
        ("РАЗОМ", "TO + МІСЦЕ · BY + ТРАНСПОРТ", "I go to work by bus.")]),
    "weather": ("ПОГОДА: IT IS + ОПИС", "Для погоди в англійській потрібне it.", [
        ("ТВЕРДЖЕННЯ", "IT IS", "It is sunny today."),
        ("ЗАПЕРЕЧЕННЯ", "IT ISN'T", "It isn't sunny."),
        ("ЗАПИТАННЯ", "IS + IT?", "Is it sunny today?")]),
    "shopping": ("HOW MUCH? · HOW MANY?", "Про ціну питаємо how much, навіть якщо предметів кілька.", [
        ("ЦІНА", "HOW MUCH?", "How much are these shoes?"),
        ("КІЛЬКІСТЬ", "HOW MANY?", "How many shoes do you have?"),
        ("ЗВЕРНИ УВАГУ", "SHOES = МНОЖИНА", "Ціна: How much are these shoes?")]),
    "free_time": ("CAN + ДІЄСЛОВО", "Після can дієслово йде без to та без -s.", [
        ("ТВЕРДЖЕННЯ", "CAN + RIDE", "She can ride a bike."),
        ("ЗАПЕРЕЧЕННЯ", "CAN'T + RIDE", "She can't ride a bike."),
        ("ЗАПИТАННЯ", "CAN + SHE + RIDE?", "Can she ride a bike?")]),
}


def font(size: int) -> ImageFont.FreeTypeFont:
    for candidate in FONT_CANDIDATES:
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size)
    raise RuntimeError("Install a font with Cyrillic support to build the A1 image cards.")


def fit_text(draw: ImageDraw.ImageDraw, text: str, target_font, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    line = ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if draw.textlength(candidate, font=target_font) <= max_width:
            line = candidate
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def draw_icon(draw: ImageDraw.ImageDraw, topic: str, center_x: int, center_y: int) -> None:
    navy, blue, orange = "#14294B", "#3678D4", "#F29D38"
    draw.ellipse((center_x - 48, center_y - 48, center_x + 48, center_y + 48), fill="#E6F0FF")
    if topic in {"greetings", "family"}:
        draw.ellipse((center_x - 13, center_y - 31, center_x + 13, center_y - 5), fill=orange)
        draw.rounded_rectangle((center_x - 25, center_y + 2, center_x + 25, center_y + 37), radius=15, fill=blue)
        if topic == "greetings":
            draw.ellipse((center_x + 23, center_y - 23, center_x + 43, center_y - 3), fill=blue)
            draw.rounded_rectangle((center_x + 21, center_y + 3, center_x + 44, center_y + 29), radius=10, fill=orange)
    elif topic == "food":
        draw.ellipse((center_x - 27, center_y - 25, center_x + 27, center_y + 31), fill="#F06C65")
        draw.ellipse((center_x + 3, center_y - 37, center_x + 24, center_y - 20), fill="#4E9E6B")
        draw.line((center_x, center_y - 24, center_x + 3, center_y - 39), fill=navy, width=5)
    elif topic == "routine":
        draw.ellipse((center_x - 33, center_y - 33, center_x + 33, center_y + 33), outline=blue, width=7)
        draw.line((center_x, center_y, center_x, center_y - 22), fill=navy, width=6)
        draw.line((center_x, center_y, center_x + 20, center_y + 8), fill=orange, width=6)
    elif topic == "weather":
        draw.ellipse((center_x - 31, center_y - 30, center_x + 1, center_y + 3), fill=orange)
        draw.ellipse((center_x - 28, center_y + 4, center_x + 27, center_y + 28), fill=blue)
        draw.ellipse((center_x - 7, center_y - 4, center_x + 29, center_y + 28), fill=blue)
        draw.rounded_rectangle((center_x - 29, center_y + 9, center_x + 28, center_y + 29), radius=10, fill=blue)
    elif topic == "home":
        draw.polygon([(center_x - 29, center_y - 6), (center_x, center_y - 32), (center_x + 29, center_y - 6)], fill=orange)
        draw.rectangle((center_x - 23, center_y - 7, center_x + 23, center_y + 31), fill=blue)
        draw.rectangle((center_x - 7, center_y + 7, center_x + 7, center_y + 31), fill="white")
    elif topic == "school":
        draw.polygon([(center_x - 32, center_y - 24), (center_x - 3, center_y - 17), (center_x - 3, center_y + 27), (center_x - 32, center_y + 19)], fill="white", outline=blue)
        draw.polygon([(center_x + 32, center_y - 24), (center_x + 3, center_y - 17), (center_x + 3, center_y + 27), (center_x + 32, center_y + 19)], fill="white", outline=blue)
        draw.line((center_x, center_y - 17, center_x, center_y + 27), fill=orange, width=5)
    elif topic == "travel":
        draw.rounded_rectangle((center_x - 34, center_y - 24, center_x + 34, center_y + 19), radius=8, fill=blue)
        draw.rectangle((center_x - 25, center_y - 16, center_x + 25, center_y - 1), fill="white")
        draw.ellipse((center_x - 25, center_y + 12, center_x - 9, center_y + 29), fill=navy)
        draw.ellipse((center_x + 9, center_y + 12, center_x + 25, center_y + 29), fill=navy)
    elif topic == "shopping":
        draw.polygon([(center_x - 28, center_y - 29), (center_x + 5, center_y - 29), (center_x + 30, center_y - 4), (center_x - 4, center_y + 31), (center_x - 30, center_y + 5)], fill=orange)
        draw.ellipse((center_x - 14, center_y - 17, center_x - 4, center_y - 7), fill="white")
        draw.text((center_x - 8, center_y - 5), "$", font=font(30), fill=navy)
    elif topic == "free_time":
        draw.ellipse((center_x - 38, center_y + 6, center_x - 4, center_y + 40), outline=blue, width=5)
        draw.ellipse((center_x + 8, center_y + 6, center_x + 42, center_y + 40), outline=blue, width=5)
        draw.line((center_x - 21, center_y + 23, center_x, center_y - 8, center_x + 25, center_y + 23, center_x - 21, center_y + 23), fill=orange, width=5)
        draw.line((center_x, center_y - 8, center_x + 10, center_y - 8), fill=navy, width=5)
    else:
        draw.ellipse((center_x - 24, center_y - 24, center_x + 24, center_y + 24), fill=orange)


def create_card(slug: str, title: str, note: str, rows: list[tuple[str, str, str]]) -> None:
    image = Image.new("RGB", (1080, 1080), "#F1F5FC")
    draw = ImageDraw.Draw(image)
    navy, blue, orange = "#14294B", "#3678D4", "#F29D38"
    draw.rounded_rectangle((44, 38, 1036, 168), radius=30, fill=navy)
    draw.text((78, 58), "EASY ENGLISH  ·  РІВЕНЬ A1", font=font(29), fill="#BBD7FF")
    draw.text((78, 100), title, font=font(42), fill="white")

    y = 194
    card_height = 202
    for index, (label, pattern, example) in enumerate(rows):
        draw.rounded_rectangle((54, y, 1026, y + card_height), radius=27, fill="white", outline="#DCE5F1", width=2)
        color = blue if index % 2 == 0 else orange
        draw.rounded_rectangle((78, y + 23, 338, y + 69), radius=19, fill=color)
        label_lines = fit_text(draw, label, font(22), 230)
        draw.text((93, y + 32), label_lines[0], font=font(22), fill="white")
        draw.text((362, y + 24), pattern, font=font(31), fill=navy)
        example_lines = fit_text(draw, example, font(32), 800)
        for line_idx, line in enumerate(example_lines[:2]):
            draw.text((88, y + 100 + line_idx * 43), line, font=font(32), fill="#293B54")
        draw_icon(draw, slug, 954, y + 105)
        y += card_height + 17

    draw.rounded_rectangle((54, 864, 1026, 1034), radius=27, fill="#E1EEFF")
    note_lines = fit_text(draw, note, font(29), 860)
    for index, line in enumerate(note_lines[:3]):
        draw.text((88, 893 + index * 39), line, font=font(29), fill=navy)
    OUT.mkdir(parents=True, exist_ok=True)
    image.save(OUT / f"{slug}.png", optimize=True)


if __name__ == "__main__":
    for key, (title, note, rows) in CARDS.items():
        create_card(key, title, note, rows)
    print(f"Created {len(CARDS)} A1 grammar cards in {OUT}")
