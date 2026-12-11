import re
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw

DEFAULT_OUTPUT_PATH = Path(__file__).resolve().parent / "output"

class Canvas:
    def __init__(self, name = "round", path = DEFAULT_OUTPUT_PATH):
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
        top_left: list[int],
        bottom_right: list[int],
        color: str
    ):
        """Draw a filled rectangle on the canvas.

        Args:
            top_left: Top-left corner as [x, y].
            bottom_right: Bottom-right corner as [x, y].
            color: Seven-character RGB hex color, e.g. #FFFFFF.
        """
        self.draw.rectangle(
            [tuple(top_left), tuple(bottom_right)],
            fill=color
        )

    def draw_circle(
        self,
        center: list[int],
        radius: int,
        color: str
    ):
        """Draw a filled circle on the canvas.

        Args:
            center: Center point as [x, y].
            radius: Circle radius in pixels.
            color: Seven-character RGB hex color, e.g. #FFFFFF.
        """
        self.draw.circle(
            tuple(center),
            radius=radius,
            fill=color
        )

    def draw_line(
        self,
        start: list[int],
        end: list[int],
        color: str,
        width: int = 1
    ):
        """Draw a straight line on the canvas.

        Args:
            start: Starting point as [x, y].
            end: Ending point as [x, y].
            color: Seven-character RGB hex color, e.g. #FFFFFF.
            width: Line thickness in pixels. Defaults to 1.
        """
        self.draw.line(
            [tuple(start), tuple(end)],
            fill=color,
            width=width
        )

    def draw_triangle(
        self,
        vertex1: list[int],
        vertex2: list[int],
        vertex3: list[int],
        color: str
    ):
        """Draw a filled triangle using exactly three vertices.

        Args:
            vertex1: First vertex as [x, y].
            vertex2: Second vertex as [x, y].
            vertex3: Third vertex as [x, y].
            color: Seven-character RGB hex color, e.g. #FFFFFF.
        """
        self.draw.polygon(
            [tuple(vertex1), tuple(vertex2), tuple(vertex3)],
            fill=color
        )

if __name__ == "__main__":
    canvas = Canvas("test")

    canvas.draw_triangle(100, 10, 100, 100, 10, 100, color="red")

    canvas.save()
