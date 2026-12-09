from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw

DEFAULT_OUTPUT_PATH = Path(__file__).resolve().parents[1] / "outputs"

class Canvas:
    def __init__(self, name = "output", path = DEFAULT_OUTPUT_PATH):
        self.img = Image.new("RGB", (200, 200), "white")
        self.draw = ImageDraw.Draw(self.img)
        self.name = name
        self.path = path
        self.round = 0

    def save(self):
        """Save the current canvas"""
        output_path = Path(self.path)
        output_path.mkdir(parents=True, exist_ok=True)
        self.img.save(output_path / f"{self.name}_{self.round:02d}.png")
        self.round += 1

    def png_bytes(self) -> bytes:
        with BytesIO() as buffer:
            self.img.save(buffer, format="PNG")
            return buffer.getvalue()

    def draw_rectangle(
        self, 
        x1: int, y1: int,
        x2: int, y2: int,
        color: str
    ):
        """Draw a filled rectangle on the canvas.

        Args:
            x1: X-coordinate of the top-left corner.
            y1: Y-coordinate of the top-left corner.
            x2: X-coordinate of the bottom-right corner.
            y2: X-coordinate of the bottom-right corner.
            color: Fill color, e.g. "red" or "#FF0000".
        """
        self.draw.rectangle((x1, y1, x2, y2), fill=color)

    def draw_circle(
        self, 
        x: int, y: int,
        radius: int, color: str
    ):
        """Draw a solid circle on the canvas.

        Args:
            x: X-coordinate of the center.
            y: Y-coordinate of the center.
            radius: Circle radius in pixels.
            color: Fill color, e.g. "red" or "#FF0000".
        """
        self.draw.circle((x, y), radius=radius, fill=color)

    def draw_line(
        self,
        x1: int, y1: int,
        x2: int, y2: int,
        color: str
    ):
        """Draw a straight line on the canvas.

        Args:
            x1: X-coordinate of the starting point.
            y1: Y-coordinate of the starting point.
            x2: X-coordinate of the ending point.
            y2: X-coordinate of the ending point.
            color: Fill color, e.g. "red" or "#FF0000".
        """
        self.draw.line((x1, y1, x2, y2), fill=color)

    def draw_triangle(
        self,
        x1: int, y1: int,
        x2: int, y2: int,
        x3: int, y3: int,
        color: str
    ):
        """Draw a filled triangle on the canvas.

        Args:
            x1: X-coordinate of the first vertex.
            y1: Y-coordinate of the first vertex.
            x2: X-coordinate of the second vertex.
            y2: Y-coordinate of the second vertex.
            x3: X-coordinate of the third vertex.
            y3: Y-coordinate of the third vertex.
            color: Fill color, e.g. "red" or "#FF0000".
        """
        self.draw.polygon([(x1, y1), (x2, y2), (x3, y3)], fill=color)


if __name__ == "__main__":
    canvas = Canvas("test")

    canvas.draw_triangle(100, 10, 100, 100, 10, 100, color="red")

    canvas.save()
