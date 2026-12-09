from PIL import Image, ImageDraw

DEFAULT_OUTPUT_PATH = "../outputs"

class Canvas:
    def __init__(self, name = "output", path = DEFAULT_OUTPUT_PATH):
        self.img = Image.new("RGB", (200, 200), "white")
        self.draw = ImageDraw.Draw(self.img)
        self.name = name
        self.path = path
        self.round = 0

    def save(self):
        """Save the current canvas"""
        img_name = f"{self.path}/{self.name}_{self.round:02d}.png"
        self.img.save(img_name)
        self.round += 1

    def draw_rectangle(
        self, 
        x1: int, y1: int,
        x2: int, y2: int,
        color: str
    ):
        """Draw a rectangle on the canvas.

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


if __name__ == "__main__":
    canvas = Canvas("test")

    canvas.draw_line(10, 20, 100, 150, color="red")

    canvas.draw_rectangle(10, 10, 50, 50, color="red")
    canvas.draw_rectangle(110, 110, 150, 150, color="green")
    canvas.draw_circle(40, 40, radius=20, color="green")
