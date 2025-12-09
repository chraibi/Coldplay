from __future__ import annotations
import time
from typing import Optional, Dict, List
import plotly.graph_objects as go # type: ignore
import pedpy # type: ignore
from pedpy import TrajectoryData, WalkableArea, SpeedCalculation  # type: ignore
import pandas as pd  # type: ignore
import matplotlib.pyplot as plt  # type: ignore
import matplotlib.animation as animation  # type: ignore
import matplotlib.patches as patches  # type: ignore
import matplotlib.animation as animation  # type: ignore
from matplotlib.colors import Normalize  # type: ignore
from matplotlib.cm import get_cmap  # type: ignore
from matplotlib.colorbar import ColorbarBase  # type: ignore
import numpy as np  # type: ignore
import pandas as pd  # type: ignore
import datetime

def createFilename(filepath: str, nowFormat: str = "%Y%m%d-%H%M%S", addDateTime: bool = True, seperator: str = " ") -> str:
    if addDateTime:
        filepath = f"{filepath[:filepath.rfind(".")]}{seperator}{time.strftime(nowFormat)}{filepath[filepath.rfind("."):]}"
    return filepath

def convertSecondsToTimeString(seconds: float) -> str:
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    seconds = int(seconds % 60)
    return f"{hours:02}:{minutes:02}:{seconds:02}"

def stop_execution() -> None:
    import sys
    sys.exit()

def export_to_mp4(   # by ChatGPT Funktioniert schnell, geht direkt
    data: TrajectoryData,
    area: WalkableArea,
    filename: str = "simulation.mp4",
    every_nth_frame: int = 1,
    fps: int = 20,
    show_frame_text: bool = True,
    margin: float = 0.5,
    agent_colors: Optional[Dict[int, str]] = None,
    radius: float = 0.2,
    direction_scale: float = 1.0,
    simulation_dt: float = 0.01,
    iteration_frame_step: int = 4,
) -> None:
    """
    Exportiert die Simulation als MP4 ähnlich wie Plotly animate().

    Simulationszeit (in s) = (Aktueller Frame/Iterationswert) / simulation_dt
    """
    # --- Daten vorbereiten ---
    df: pd.DataFrame = data.data.copy()  # type: ignore
    speed_df: pd.DataFrame = pedpy.compute_individual_speed(  # type: ignore
        traj_data=data,  # type: ignore
        frame_step=5,
        speed_calculation=SpeedCalculation.BORDER_SINGLE_SIDED,  # type: ignore
    )
    df = df.merge(speed_df, on=["id", "frame"], how="left")
    df["radius"] = radius

    # Frames sortiert (sicher monotone Zeitachse)
    frames: np.ndarray = np.sort(df["frame"].unique())[::every_nth_frame]  # type: ignore
    min_speed: float = float(df["speed"].min())  # type: ignore
    max_speed: float = float(df["speed"].max())  # type: ignore

    # Farbskalen
    cmap_speed = get_cmap("jet_r")  # type: ignore
    # Schutz gegen vmin==vmax
    if min_speed == max_speed:
        max_speed = min_speed + 1e-9
    norm_speed = Normalize(vmin=min_speed, vmax=max_speed)  # type: ignore

    # Figurgröße proportional zur WalkableArea
    minx, miny, maxx, maxy = area.bounds
    width = (maxx - minx) + 2 * margin
    height = (maxy - miny) + 2 * margin
    aspect_ratio = width / height
    fig_height = 8
    fig_width = fig_height * aspect_ratio

    fig, ax = plt.subplots(figsize=(fig_width, fig_height))  # type: ignore
    # Platz für Kopfzeile (Overlays) und Colorbar reservieren
    fig.subplots_adjust(top=0.92, right=0.88)  # type: ignore
    ax.set_aspect("equal", adjustable="box")

    # Walkable Area & Obstacles
    x, y = area.polygon.exterior.xy
    ax.plot(x, y, color="grey", linewidth=2)  # type: ignore
    for interior in area.polygon.interiors:
        xi, yi = zip(*interior.coords)
        ax.plot(xi, yi, color="grey", linewidth=2)  # type: ignore

    # Colorbar (automatisch positioniert; Beschriftung bleibt sichtbar)
    if agent_colors is None:
        sm = plt.cm.ScalarMappable(cmap=cmap_speed, norm=norm_speed)  # type: ignore
        sm.set_array([])  # type: ignore
        fig.colorbar(sm, ax=ax, orientation="vertical", pad=0.02, fraction=0.05, label="Speed [m/s]")  # type: ignore

    # Frame-/Zeit-Texte wieder in Axes-Koordinaten (wie vorher, gut sichtbar)
    frame_text = ax.text(0.01, 1.02, "", transform=ax.transAxes,  # type: ignore
                         fontsize=12, ha="left", va="bottom")
    time_text = ax.text(0.99, 1.02, "", transform=ax.transAxes,  # type: ignore
                        fontsize=12, ha="right", va="bottom")

    ax.set_xlim(minx - margin, maxx + margin)
    ax.set_ylim(miny - margin, maxy + margin)

    # Kreise und Richtungslinien speichern
    circles: List[patches.Circle] = []
    lines: List[plt.Line2D] = []  # type: ignore

    def init():  # type: ignore
        for c in circles:
            c.remove()
        circles.clear()
        for l in lines:
            l.remove()
        lines.clear()
        frame_text.set_text("")  # type: ignore
        time_text.set_text("")  # type: ignore
        return []  # type: ignore

    def update(frame_num: int):
        frame_data: pd.DataFrame = df[df["frame"] == frame_num]  # type: ignore

        # alte Kreise/Lines entfernen
        for c in circles:
            c.remove()
        circles.clear()
        for l in lines:
            l.remove()
        lines.clear()

        for _, row in frame_data.iterrows():
            x0, y0 = float(row["x"]), float(row["y"])
            r = float(row["radius"])

            # Farbe
            if agent_colors is not None:
                color = agent_colors.get(int(row["id"]), "#808080")  # type: ignore
            else:
                color = cmap_speed(norm_speed(float(row["speed"])))  # type: ignore

            # Kreis (nur Füllung, keine Outline)
            circ = patches.Circle((x0, y0), radius=r, facecolor=color,
                                  edgecolor=None, alpha=0.8)  # type: ignore
            ax.add_patch(circ)
            circles.append(circ)

            # Richtungslinie proportional zum Radius
            dx = float(row["ox"]) * r * direction_scale  # type: ignore
            dy = float(row["oy"]) * r * direction_scale  # type: ignore
            line = ax.plot([x0, x0 + dx], [y0, y0 + dy],  # type: ignore
                           color="black", linewidth=1)
            lines.extend(line)

        if show_frame_text:
            # Frame-Zähler (links)
            frame_text.set_text(f"Frame: {int(frame_num)} / {int(frames[-1])}")  # type: ignore
            # Simulationszeit (rechts): Iterationen / simulation_dt
            sim_seconds = float(frame_num) * float(simulation_dt) * float(iteration_frame_step)
            time_str = str(datetime.timedelta(seconds=int(sim_seconds)))
            if time_str.count(":") == 1:
                time_str = "0:" + time_str
            time_text.set_text(f"Time: {time_str}")  # type: ignore

        return circles + lines + [frame_text, time_text]

    ani: animation.FuncAnimation = animation.FuncAnimation(  # type: ignore
        fig, update, frames=frames, init_func=init, blit=True
    )
    ani.save(filename, writer=animation.FFMpegWriter(fps=fps), dpi=150)  # type: ignore
    plt.close(fig)