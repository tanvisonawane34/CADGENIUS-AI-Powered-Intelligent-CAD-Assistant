import ezdxf
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from pathlib import Path

def generate_dxf_preview(file_path):
    """Generate a preview image from a DXF drawing."""

    file_path = Path(file_path)

    try:
        doc = ezdxf.readfile(file_path)
        modelspace = doc.modelspace()

        fig, ax = plt.subplots(figsize=(8, 5))

        for entity in modelspace:
            if entity.dxftype() == "LINE":
                start = entity.dxf.start
                end = entity.dxf.end

                ax.plot(
                    [start.x, end.x],
                    [start.y, end.y]
                )

            elif entity.dxftype() == "CIRCLE":
                center = entity.dxf.center
                radius = entity.dxf.radius

                circle = plt.Circle(
                    (center.x, center.y),
                    radius,
                    fill=False
                )
                ax.add_patch(circle)

            elif entity.dxftype() == "ARC":
                import numpy as np

                center = entity.dxf.center
                radius = entity.dxf.radius

                start = entity.dxf.start_angle
                end = entity.dxf.end_angle

                angles = np.linspace(
                    start, end, 100
                )

                x = center.x + radius * np.cos(np.radians(angles))
                y = center.y + radius * np.sin(np.radians(angles))

                ax.plot(x, y)

        ax.set_aspect("equal", adjustable="datalim")
        ax.autoscale()
        ax.axis("off")

        preview_dir = file_path.parent / "previews"
        preview_dir.mkdir(exist_ok=True)

        preview_path = preview_dir / f"{file_path.stem}.png"

        fig.savefig(
            preview_path,
            bbox_inches="tight",
            dpi=120
        )

        plt.close(fig)

        return str(preview_path)

    except Exception as error:
        print("Preview generation error:", error)
        return None