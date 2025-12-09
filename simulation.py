from route import Route
from human import Human
from mlogger import MLogger
import shapely
import time
from shapely import Polygon, from_wkt  # type: ignore
import pedpy  # type: ignore
from matplotlib.axes import Axes
import jupedsim as jps  # type: ignore
from jupedsim.internal.notebook_utils import animate, read_sqlite_file  # type: ignore
import matplotlib.pyplot as plt
from utils import *
from tunnel import Tunnel
from dxf_processor import DXFProcessor
from dxf_file import DXFFile
from polyline import Polyline
from circle import Circle
from simulation_run import SimulationRun
import pathlib
import random
from pathlib import Path


class Simulation:
    def __init__(
        self,
        dxf_file_path: str,
        number_of_agents: int = 1000,
        distribution_distance_to_agents: float = 0.4,
        distribution_distance_to_polygon: float = 0.2,
        min_agent_speed: float = 1.0,
        max_agent_speed: float = 1.5,
        min_agent_time_gap: float = 0.5,
        max_agent_time_gap: float = 1.5,
        min_agent_repulsion_strength: float = 1.0,
        max_agent_repulsion_strength: float = 2.0,
        simulation_identifier: str = "Simulation",
        trajectory_directory: str = "Outputs/",
        trajectory_data_filename_add_time: bool = False,
        export_directory: str = "Exports/",
        export_mp4: bool = True,
        mp4_filename_add_time: bool = True,
        mp4_agent_color_boarding_group: bool = False,
        show_animation_in_browser: bool = False,
        logger: MLogger | None = None,
    ):
        # Create necessary directories if they don't exist
        Path("Log").mkdir(exist_ok=True)
        Path(trajectory_directory).mkdir(exist_ok=True)
        Path(export_directory).mkdir(exist_ok=True)
        # Create the logger
        if logger:
            self.log: MLogger = logger
        else:
            self.log: MLogger = MLogger(
                printToTerminal=True,
                writeTimeInTerminal=False,
                printToFile=True,
                writeTimeInFile=True,
                filename=f"Log/Simulation {time.strftime('%Y-%m-%d %H:%M:%S')}.log",
            )

        # Create logfile for WKT output
        self.wkt_logfile: MLogger = MLogger(
            printToTerminal=False,
            writeTimeInTerminal=False,
            printToFile=True,
            writeTimeInFile=False,
            filename=f"Log/Simulation WKT {time.strftime('%Y-%m-%d %H:%M:%S')}.log",
        )

        # Create file with drawing calculations
        self.drawing_calculations: MLogger = MLogger(
            printToTerminal=False,
            writeTimeInTerminal=False,
            printToFile=True,
            writeTimeInFile=False,
            filename=f"Log/Simulation Drawing Calculations {time.strftime('%Y-%m-%d %H:%M:%S')}.log",
        )

        self.dxf_file_path: str = dxf_file_path
        self.number_of_agents: int = number_of_agents
        self.distribution_distance_to_agents: float = distribution_distance_to_agents
        self.distribution_distance_to_polygon: float = distribution_distance_to_polygon
        self.min_agent_speed: float = min_agent_speed
        self.max_agent_speed: float = max_agent_speed
        self.min_agent_time_gap: float = min_agent_time_gap
        self.max_agent_time_gap: float = max_agent_time_gap
        self.min_agent_repulsion_strength: float = min_agent_repulsion_strength
        self.max_agent_repulsion_strength: float = max_agent_repulsion_strength

        self.us_waypoint_distance: float = 1.0  # Distance to upstage waypoints
        self.tunnel_waypoint_distance: float = (
            1.0  # Distance to tunnel reference waypoints
        )
        self.switch_waypoint_distance: float = 10.0  # Distance to switch waypoint

        # Define simulation options
        self.simulation_identifier: str = simulation_identifier
        self.trajectory_data_filename = (
            f"{trajectory_directory}Trajectory {self.simulation_identifier}.sqlite"
        )
        self.trajectory_data_filename_add_time = trajectory_data_filename_add_time
        self.export_mp4 = export_mp4
        self.mp4_filename = (
            f"{export_directory}Animation {self.simulation_identifier}.mp4"
        )
        self.mp4_filename_add_time = mp4_filename_add_time
        self.mp4_agent_color_boarding_group = mp4_agent_color_boarding_group
        self.show_animation_in_browser = show_animation_in_browser

        # Fix simulation options
        self.trajectory_file = createFilename(
            filepath=self.trajectory_data_filename,
            addDateTime=self.trajectory_data_filename_add_time,
        )  # File to save the trajectory data

        self.frame_rate: int = 10  # default by JuPedSim: 10 frames per second
        self.frame_step: int = 5  # default by JuPedSim: 5 frames per step
        self.simulation_dt: float = 0.01  # default by JuPedSim: 0.01 seconds per iteration. This will not be set so adjust if changed!
        self.agent_strength_neighbor_repulsion: float = 8.0  # default by JuPedSim: 8.0
        self.agent_range_neighbor_repulsion: float = (
            0.1  # default by JuPedSim: 0.1 meters
        )

        self.simulation_runs: list[SimulationRun] = []

        # Set tunnel specifics
        tunnel_specifics: list[tuple[str, float]] = []
        tunnel_specifics.append(("Tunnel 1", 4.0))
        tunnel_specifics.append(("Tunnel 2", 3.7))
        tunnel_specifics.append(("Tunnel 3", 3.5))
        tunnel_specifics.append(("Tunnel 4", 2.9))
        tunnel_specifics.append(("Tunnel 5", 5.2))
        tunnel_specifics.append(("Tunnel 6", 2.9))
        tunnel_specifics.append(("Tunnel 7", 3.5))
        tunnel_specifics.append(("Tunnel 8", 3.4))
        tunnel_specifics.append(("Tunnel 9", 5.6))
        tunnel_specifics.append(("Tunnel 10", 3.6))
        tunnel_specifics.append(("Tunnel 11", 3.5))
        tunnel_specifics.append(("Tunnel 12a", 2.7))
        tunnel_specifics.append(("Tunnel 12b", 2.7))
        tunnel_specifics.append(("Tunnel 13", 2.9))
        tunnel_specifics.append(("Tunnel 14", 3.5))

        # Set route specifics
        # [0]Switch, [1]Exit, [2]Waypoint ids per type: ([2][0]upstage, [2][1]tunnel entry, [2][2]tunnel exit)
        route_specifics: list[
            tuple[
                int,
                int,
                list[int | list[int]],
                list[int | list[int]],
                list[int | list[int]],
            ]
        ] = []
        route_specifics.append((0, 0, [], [[0, 1, 2]], [[0, 1, 2]]))  # Tunnel 1
        route_specifics.append((1, 1, [], [[3, 4, 5]], [[3, 4, 5]]))  # Tunnel 2
        route_specifics.append((2, 2, [], [[6, 7, 8]], [[6, 7, 8]]))  # Tunnel 3
        route_specifics.append(
            (3, 3, [], [[9, 10, 11]], [[9, 10, 11], [45, 46]])
        )  # Tunnel 4 fork
        route_specifics.append((4, 4, [], [[12, 13, 14]], [[12, 13, 14]]))  # Tunnel 5
        route_specifics.append(
            (5, 5, [], [[15, 16, 17]], [[15, 16, 17], [47, 48]])
        )  # Tunnel 6 fork
        route_specifics.append((6, 6, [], [[18, 19, 20]], [[18, 19, 20]]))  # Tunnel 7
        route_specifics.append((7, 7, [], [[21, 22, 23]], [[21, 22, 23]]))  # Tunnel 8
        route_specifics.append((8, 8, [], [[24, 25, 26]], [[24, 25, 26]]))  # Tunnel 9
        route_specifics.append((9, 9, [], [[27, 28, 29]], [[27, 28, 29]]))  # Tunnel 10
        route_specifics.append(
            (10, 10, [[0, 1, 2]], [[30, 31, 32]], [[30, 31, 32]])
        )  # Tunnel 11
        route_specifics.append(
            (11, 11, [[3, 4, 5], [6, 7, 8]], [[33, 34, 35]], [[33, 34, 35]])
        )  # Tunnel 12a
        route_specifics.append(
            (
                12,
                12,
                [[21, 22, 23], [12, 13, 14], [9, 10, 11]],
                [[36, 37, 38]],
                [[36, 37, 38]],
            )
        )  # Tunnel 12b
        route_specifics.append(
            (
                13,
                13,
                [[18, 19, 20], [12, 13, 14]],
                [[39, 40, 41]],
                [[39, 40, 41], [49, 50]],
            )
        )  # Tunnel 13 fork
        route_specifics.append(
            (14, 14, [[15, 16, 17]], [[42, 43, 44]], [[42, 43, 44], [51, 52]])
        )  # Tunnel 14 fork

        # Create and work with tunnels
        self.tunnels: list[Tunnel] = []
        self.routes: list[Route] = []
        total_tunnel_width: float = 0.0
        for i in range(len(tunnel_specifics)):
            total_tunnel_width += tunnel_specifics[i][1]
            self.tunnels.append(
                Tunnel(id=i, name=tunnel_specifics[i][0], width=tunnel_specifics[i][1])
            )

        for tunnel in self.tunnels:
            tunnel.calculate_capacity_ratio(total_tunnel_width)
            self.routes.append(
                Route(
                    id=tunnel.id,
                    switch_drawing_id=route_specifics[tunnel.id][0],
                    exit_drawing_id=route_specifics[tunnel.id][1],
                    waypoint_drawing_ids=(
                        route_specifics[tunnel.id][2],
                        route_specifics[tunnel.id][3],
                        route_specifics[tunnel.id][4],
                    ),
                )
            )

        self.log.log(f"Total tunnel width: {total_tunnel_width} meters.")

        self.create_geometry()
        self.log.log(f"Simulation '{self.simulation_identifier}' created.")

        self.humans: list[Human] = []
        self.create_humans()
        self.log.log(f"Created {len(self.humans)} humans for simulation.")

    def __str__(self) -> str:
        return self.simulation_identifier

    def create_geometry(self):
        # Load DXF file
        dxf_file: DXFFile = DXFProcessor.load_dxf(self.dxf_file_path, self.log)

        # Extract polylines from relevant layers
        complete_area_polylines: list[Polyline] = dxf_file.get_polylines_from_layer(
            "Full Area"
        )
        wall_polylines: list[Polyline] = dxf_file.get_polylines_from_layer(
            "Stadium Walls simple"
        )
        production_obstacles_polylines: list[Polyline] = (
            dxf_file.get_polylines_from_layer("Production Obstacles")
        )
        stage_obstacle_polyline: list[Polyline] = dxf_file.get_polylines_from_layer(
            "Stage Obstacle"
        )
        spawning_area_polylines: list[Polyline] = dxf_file.get_polylines_from_layer(
            "Spawning Area full"
        )

        exit_polylines: list[Polyline] = []
        double_tunnel_iterater: int = 0
        for i in range(15):
            exit_polylines.append(
                dxf_file.get_polylines_from_layer(f"Exit {i + double_tunnel_iterater}")[
                    0
                ]
            )
            if (
                i == 11
            ):  # The exit 12 has two tunnels (left and right half of tunnel 12), so we need to add Exit 12 two times
                double_tunnel_iterater = -1

        switch_waypoint_circles: list[Circle] = []
        for i in range(15):
            switch_waypoint_circles.append(
                dxf_file.get_circles_from_layer(f"Switch Waypoint {i}")[0]
            )

        tunnel_entry_circles: list[Circle] = []
        for i in range(45):
            tunnel_entry_circles.append(
                dxf_file.get_circles_from_layer(f"Tunnel Entry {i}")[0]
            )

        tunnel_exit_circles: list[Circle] = []
        for i in range(53):
            tunnel_exit_circles.append(
                dxf_file.get_circles_from_layer(f"Tunnel Exit {i}")[0]
            )

        us_waypoint_circles: list[Circle] = []  # "US" = "Upstage"
        for i in range(24):
            us_waypoint_circles.append(
                dxf_file.get_circles_from_layer(f"US Waypoint {i}")[0]
            )

        zone_polylines: list[Polyline] = []
        for i in range(15):
            zone_polylines.append(dxf_file.get_polylines_from_layer(f"Zone {i}")[0])

        # Close the DXF file
        dxf_file.close()
        del dxf_file  # Release reference for garbage collection

        # Create shapely polygons from polylines
        # Complete area to have a starting point
        if complete_area_polylines[0].closed:
            # self.log.log(f"Complete area: {complete_area_polylines[0].to_wkt()}")
            self.wkt_logfile.log(
                f"Complete area: {complete_area_polylines[0].to_wkt()}"
            )
            self.complete_area_polygon: Polygon = from_wkt(
                complete_area_polylines[0].to_wkt()
            )  # type: ignore

        # Obstacles
        self.obstacles_polygons: list[Polygon] = []
        # Stadium walls
        for polyline in wall_polylines:
            if polyline.closed:
                # self.log.log(f"Stadium Wall Obstacle: {polyline.to_wkt()}")
                self.wkt_logfile.log(f"Stadium Wall Obstacle: {polyline.to_wkt()}")
                self.obstacles_polygons.append(from_wkt(polyline.to_wkt()))  # type: ignore
        # Production obstacles
        for polyline in production_obstacles_polylines:
            if polyline.closed:
                # self.log.log(f"Production Obstacle: {polyline.to_wkt()}")
                self.wkt_logfile.log(f"Production Obstacle: {polyline.to_wkt()}")
                self.obstacles_polygons.append(from_wkt(polyline.to_wkt()))  # type: ignore
        # Stage obstacle
        for polyline in stage_obstacle_polyline:
            if polyline.closed:
                # self.log.log(f"Stage Obstacle: {polyline.to_wkt()}")
                self.wkt_logfile.log(f"Stage Obstacle: {polyline.to_wkt()}")
                self.obstacles_polygons.append(from_wkt(polyline.to_wkt()))  # type: ignore

        # Exits
        self.exit_polygons: list[Polygon] = []
        for i, polyline in enumerate(exit_polylines):
            if polyline.closed:
                # self.log.log(f"Exit {i}: {polyline.to_wkt()}")
                self.wkt_logfile.log(f"Exit {i}: {polyline.to_wkt()}")
                self.exit_polygons.append(from_wkt(polyline.to_wkt()))  # type: ignore

        # Switch waypoints
        self.switch_waypoints: list[tuple[float, float]] = []
        for i, circle in enumerate(switch_waypoint_circles):
            # self.log.log(f"Switch Waypoint {i} point: {circle.to_wkt()}")
            self.wkt_logfile.log(f"Switch Waypoint {i} point: {circle.to_wkt()}")
            self.switch_waypoints.append(circle.center)  # type: ignore

        # Tunnel entry points
        self.tunnel_entry_points: list[tuple[float, float]] = []
        for i, circle in enumerate(tunnel_entry_circles):
            # self.log.log(f"Tunnel Entry {i} point: {circle.to_wkt()}")
            self.wkt_logfile.log(f"Tunnel Entry {i} point: {circle.to_wkt()}")
            self.tunnel_entry_points.append(circle.center)  # type: ignore

        # Tunnel exit points
        self.tunnel_exit_points: list[tuple[float, float]] = []
        for i, circle in enumerate(tunnel_exit_circles):
            # self.log.log(f"Tunnel Exit {i} point: {circle.to_wkt()}")
            self.wkt_logfile.log(f"Tunnel Exit {i} point: {circle.to_wkt()}")
            self.tunnel_exit_points.append(circle.center)  # type: ignore

        # Upstage ("US") Waypoints
        self.us_waypoints: list[tuple[float, float]] = []
        for i, circle in enumerate(us_waypoint_circles):
            # self.log.log(f"Upstage Waypoint {i} point: {circle.to_wkt()}")
            self.wkt_logfile.log(f"US Waypoint {i} point: {circle.to_wkt()}")
            self.us_waypoints.append(circle.center)  # type: ignore

        # Spawning area
        if spawning_area_polylines[0].closed:
            # self.log.log(f"Spawning area before subtracting obstacles: {spawning_area_polylines[0].to_wkt()}")
            self.wkt_logfile.log(
                f"Spawning area before subtracting obstacles: {spawning_area_polylines[0].to_wkt()}"
            )
            # The spawning area is the part of the pitch from where there is sight to the stage, so we need to subtract the obstacles from it
            self.spawning_area_polygon: Polygon = shapely.difference(
                from_wkt(spawning_area_polylines[0].to_wkt()),
                shapely.union_all(self.obstacles_polygons),
            )  # type: ignore

        self.log.log(
            f"Total area of spawning area: {self.spawning_area_polygon.area:.4f}"
        )

        # Zones
        self.zone_polygons: list[Polygon] = []
        for i, polyline in enumerate(zone_polylines):
            if polyline.closed:
                # self.log.log(f"Zone {i + 1}: {polyline.to_wkt()}")
                self.wkt_logfile.log(f"Zone {i}: {polyline.to_wkt()}")
                zone_polygon: Polygon = shapely.difference(
                    from_wkt(polyline.to_wkt()),
                    shapely.union_all(self.obstacles_polygons),
                )  # type: ignore
                self.zone_polygons.append(zone_polygon)
                # Assign zone polygon to tunnel
                # self.tunnels[i].zone_polygon = zone_polygon

        # Create pedpy walkable area by subtracting obstacles from complete area
        self.walkable_area = pedpy.WalkableArea(
            shapely.difference(
                self.complete_area_polygon, shapely.union_all(self.obstacles_polygons)
            )
        )  # type: ignore

        self.log.log(f"Geometry created from DXF file: {self.dxf_file_path}")

        # for tunnel in self.tunnels:
        #     if tunnel.zone_polygon:
        #         self.wkt_logfile.log(f"{tunnel.name} zone polygon: {tunnel.zone_polygon.wkt}")
        #         self.log.log(f"{tunnel.name} zone polygon: {tunnel.zone_polygon.area:.4f} m². Capacity ratio: {tunnel.capacity_ratio:.4f} vs. actual area ratio: {(tunnel.zone_polygon.area / self.spawning_area_polygon.area):.4f}")

    def calculate_drawing_calculations(self):
        self.drawing_calculations.log(
            f"Center of spawning area: {self.spawning_area_polygon.centroid.wkt}"
        )
        ratio_sum: float = 0.0
        for tunnel in self.tunnels:
            ratio_sum += tunnel.capacity_ratio
            self.drawing_calculations.log(
                f"{tunnel.name} (Width: {tunnel.width:.2f}, Ratio: {tunnel.capacity_ratio:.4f}): Zone area: {self.spawning_area_polygon.area * tunnel.capacity_ratio:.4f} m², Angle: {360 * tunnel.capacity_ratio:.2f}°"
            )
        self.drawing_calculations.log(f"Sum of capacity ratios: {ratio_sum:.4f}")
        self.log.log("Drawing calculations completed and written to file.")

    def plot_geometry(self, plot_markings: bool = True):
        # Plotting the walkable area
        axes: Axes = pedpy.plot_walkable_area(walkable_area=self.walkable_area)
        axes.set_title(self.simulation_identifier)  # type: ignore
        axes.set_aspect("equal")

        for i, exit in enumerate(self.exit_polygons):
            axes.fill(*exit.exterior.xy, color="red", alpha=0.5, edgecolor="darkred")  # type: ignore
            if plot_markings:
                axes.text(  # type: ignore
                    exit.centroid.x,
                    exit.centroid.y,
                    str(i),
                    ha="center",
                    va="center",
                    fontsize=8,
                    fontweight="bold",
                    color="white",
                    bbox=dict(boxstyle="circle,pad=0.2", facecolor="red"),
                )

        axes.fill(
            *self.spawning_area_polygon.exterior.xy,
            color="green",
            alpha=0.5,
            edgecolor="darkgreen",
        )  # type: ignore

        for i, point in enumerate(self.switch_waypoints):
            axes.plot(
                [float(point[0])],
                [float(point[1])],
                marker="s",
                color="blue",
                markersize=5,
            )  # type: ignore
            if plot_markings:
                axes.text(  # type: ignore
                    float(point[0]) + 0.8,
                    float(point[1]) + 0.8,
                    str(i),
                    ha="center",
                    va="center",
                    fontsize=8,
                    fontweight="bold",
                    color="black",
                    bbox=dict(boxstyle="round,pad=0.2", facecolor="blue"),
                )

        for i, point in enumerate(self.tunnel_entry_points):
            axes.plot(
                [float(point[0])],
                [float(point[1])],
                marker="x",
                color="black",
                markersize=5,
            )  # type: ignore
            if plot_markings:
                axes.text(  # type: ignore
                    float(point[0]) + 0.8,
                    float(point[1]) + 0.8,
                    str(i),
                    ha="center",
                    va="center",
                    fontsize=8,
                    fontweight="bold",
                    color="black",
                    bbox=dict(boxstyle="round,pad=0.2", facecolor="yellow"),
                )

        for i, point in enumerate(self.tunnel_exit_points):
            axes.plot(
                [float(point[0])],
                [float(point[1])],
                marker="x",
                color="black",
                markersize=5,
            )  # type: ignore
            if plot_markings:
                axes.text(  # type: ignore
                    float(point[0]) + 0.8,
                    float(point[1]) + 0.8,
                    str(i),
                    ha="center",
                    va="center",
                    fontsize=8,
                    fontweight="bold",
                    color="black",
                    bbox=dict(boxstyle="round,pad=0.2", facecolor="yellow"),
                )

        for i, point in enumerate(self.us_waypoints):
            axes.plot(
                [float(point[0])],
                [float(point[1])],
                marker="o",
                color="orange",
                markersize=3,
            )  # type: ignore
            if plot_markings:
                axes.text(  # type: ignore
                    float(point[0]) + 0.8,
                    float(point[1]) + 0.8,
                    str(i),
                    ha="center",
                    va="center",
                    fontsize=8,
                    fontweight="bold",
                    color="black",
                    bbox=dict(boxstyle="round,pad=0.2", facecolor="orange"),
                )

        for i, zone in enumerate(self.zone_polygons):  # type: ignore
            # axes.fill(*zone.exterior.xy, color="blue", alpha=0.3, edgecolor="black") # type: ignore
            if zone.geom_type == "Polygon":
                axes.fill(*zone.exterior.xy, color="blue", alpha=0.3, edgecolor="black")  # type: ignore
            elif zone.geom_type == "MultiPolygon":
                for poly_item in zone.geoms:  # type: ignore
                    axes.fill(
                        *poly_item.exterior.xy,
                        color="blue",
                        alpha=0.3,
                        edgecolor="black",
                    )  # type: ignore
            if plot_markings:
                axes.text(  # type: ignore
                    zone.centroid.x,
                    zone.centroid.y,
                    str(i),
                    ha="center",
                    va="center",
                    fontsize=8,
                    fontweight="bold",
                    color="white",
                    bbox=dict(boxstyle="circle,pad=0.2", facecolor="blue"),
                )

        # Show the geometry to check
        plt.show()  # type: ignore

    def execute_simulation_run(self):
        self.log.log(
            f"## Execute {len(self.simulation_runs)} simulation runs (in simulation environment {self.simulation_identifier}) ..."
        )
        for i, r in enumerate(self.simulation_runs):
            self.log.log(
                f"## Starting simulation run {i + 1} of {len(self.simulation_runs)} ({r}) (in simulation environment {self.simulation_identifier}) ..."
            )
            r.startTime = time.strftime("%Y-%m-%d %H:%M:%S")
            self.run_simulation(r)
            self.log.log(
                f"## Simulation run run {i + 1} of {len(self.simulation_runs)} ({r}) (in simulation environment {self.simulation_identifier}) finished."
            )

    def create_humans(self) -> None:
        positions: list[tuple[float, float]] = jps.distribute_by_number(
            polygon=self.spawning_area_polygon,
            number_of_agents=self.number_of_agents,
            distance_to_agents=self.distribution_distance_to_agents,
            seed=12,
            distance_to_polygon=self.distribution_distance_to_polygon,
        )

        for i in range(self.number_of_agents):
            human: Human = Human(
                human_id=i,
                speed=random.uniform(self.min_agent_speed, self.max_agent_speed),
                time_gap=random.uniform(
                    self.min_agent_time_gap, self.max_agent_time_gap
                ),
                repulsion_strength=random.uniform(
                    self.min_agent_repulsion_strength, self.max_agent_repulsion_strength
                ),
                position=positions[i],
                zone_id=self.calculate_zone_by_position(positions[i]),
                route_id=self.calculate_zone_by_position(positions[i]),
            )
            self.humans.append(human)

    def calculate_zone_by_position(self, position: tuple[float, float]) -> int:
        point = shapely.Point(position)  # type: ignore
        for i, zone in enumerate(self.zone_polygons):
            if zone.contains(point):
                return i
        return -1

    def run_simulation(self, run: SimulationRun):
        # Create a JPS simulation
        run.log.log(self.trajectory_file)

        run.log.log(f"About to start iteration loop")
        run.log.log(f"Walkable area valid: {self.walkable_area.polygon.is_valid}")

        simulation = jps.Simulation(
            model=jps.CollisionFreeSpeedModelV2(),
            geometry=self.walkable_area.polygon,
            trajectory_writer=jps.SqliteTrajectoryWriter(  # type: ignore
                output_file=pathlib.Path(self.trajectory_file)
            ),
        )

        # Add exit stages
        self.exit_stage_ids: dict[int, int] = dict()
        for i, polygon in enumerate(self.exit_polygons):
            exit_id: int = simulation.add_exit_stage(polygon)
            self.exit_stage_ids[i] = exit_id

        # Add switch waypoints as stages
        self.switch_waypoint_stage_ids: dict[int, int] = dict()
        for i, point in enumerate(self.switch_waypoints):
            self.switch_waypoint_stage_ids[i] = simulation.add_waypoint_stage(
                point, self.switch_waypoint_distance
            )  # type: ignore

        # Add waypoints: upstage waypoints, tunnel entry and exit points
        self.waypoint_stage_ids: list[dict[int, int]] = [dict(), dict(), dict()]
        for i, point in enumerate(self.us_waypoints):
            self.waypoint_stage_ids[0][i] = simulation.add_waypoint_stage(
                point, self.us_waypoint_distance
            )  # type: ignore
        for i, point in enumerate(self.tunnel_entry_points):
            self.waypoint_stage_ids[1][i] = simulation.add_waypoint_stage(
                point, self.tunnel_waypoint_distance
            )  # type: ignore
        for i, point in enumerate(self.tunnel_exit_points):
            self.waypoint_stage_ids[2][i] = simulation.add_waypoint_stage(
                point, self.tunnel_waypoint_distance
            )  # type: ignore

        run.log.log("=" * 80)
        run.log.log("AGENT CONFIGURATION BEFORE ITERATION")
        run.log.log("=" * 80)
        # Finalizy routes with stage id assignments
        for i, route in enumerate(self.routes):
            route.exit_stage_id = self.exit_stage_ids[route.exit_drawing_id]
            route.switch_stage_id = self.switch_waypoint_stage_ids[
                route.switch_drawing_id
            ]
            run.log.log(
                f"Route {i}: journey_id={route.journey_id}, exit_stage_id={route.exit_stage_id}"
            )
            for i in range(len(route.waypoint_drawing_ids)):
                for waypoint_list in route.waypoint_drawing_ids[i]:
                    if type(waypoint_list) is int:
                        route.waypoint_stage_ids[i].append(
                            self.waypoint_stage_ids[i][waypoint_list]
                        )
                    elif type(waypoint_list) is list:
                        trans_waypoint_stage_ids: list[int] = []
                        for waypoint in waypoint_list:
                            trans_waypoint_stage_ids.append(
                                self.waypoint_stage_ids[i][waypoint]
                            )
                        route.waypoint_stage_ids[i].append(trans_waypoint_stage_ids)

        # Add journeys
        self.journey_ids: dict[int, int] = dict()

        # straight_tunnel_ids: list[int] = [0, 1, 2, 4, 6, 7, 8, 9, 10, 11, 12]
        # fork_tunnel_ids: list[int] = [3, 5, 13, 14]

        # for i, route in enumerate(self.routes):
        #     journey = jps.JourneyDescription(route.get_all_stage_ids())

        #     # Handle case with upstage waypoints
        #     if len(route.waypoint_stage_ids[0]) > 0:
        #         for j, us_waypoint in enumerate(route.waypoint_stage_ids[0]):
        #             if j == 0:
        #                 if type(us_waypoint) is list:
        #                     journey.set_transition_for_stage(
        #                             route.switch_stage_id,
        #                             jps.Transition.create_least_targeted_transition(us_waypoint)
        #                     )
        #                 elif type(us_waypoint) is int:
        #                     journey.set_transition_for_stage(
        #                             route.switch_stage_id,
        #                             jps.Transition.create_fixed_transition(us_waypoint)
        #                     )
        #             else:
        #                 previous_us_waypoint: int | list[int] = route.waypoint_stage_ids[0][j - 1]
        #                 if type(us_waypoint) is list and type(previous_us_waypoint) is list:
        #                     for k, waypoint in enumerate(us_waypoint):
        #                         journey.set_transition_for_stage(
        #                                 previous_us_waypoint[k],
        #                                 jps.Transition.create_fixed_transition(waypoint)
        #                         )
        #                 elif type(us_waypoint) is list and type(previous_us_waypoint) is int:
        #                     journey.set_transition_for_stage(
        #                             previous_us_waypoint,
        #                             jps.Transition.create_least_targeted_transition(us_waypoint)
        #                     )
        #                 elif type(us_waypoint) is int and type(previous_us_waypoint) is list:
        #                     for k, previous_waypoint in enumerate(previous_us_waypoint):
        #                         journey.set_transition_for_stage(
        #                                 previous_waypoint,
        #                                 jps.Transition.create_fixed_transition(us_waypoint)
        #                         )
        #                 elif type(us_waypoint) is int and type(previous_us_waypoint) is int:
        #                     journey.set_transition_for_stage(
        #                             previous_us_waypoint,
        #                             jps.Transition.create_fixed_transition(us_waypoint)
        #                     )

        #         # Handle transition from last upstage waypoint to tunnel entry waypoints
        #         if type(route.waypoint_stage_ids[1][0]) is list:
        #             if type(route.waypoint_stage_ids[0][-1]) is list:
        #                     for j, us_waypoint in enumerate(route.waypoint_stage_ids[0][-1]):
        #                         journey.set_transition_for_stage(
        #                                 us_waypoint,
        #                                 jps.Transition.create_fixed_transition(route.waypoint_stage_ids[1][0][j])
        #                         )
        #             elif type(route.waypoint_stage_ids[0][-1]) is int:
        #                 journey.set_transition_for_stage(
        #                         route.waypoint_stage_ids[0][-1],
        #                         jps.Transition.create_least_targeted_transition(route.waypoint_stage_ids[1][0])
        #                 )
        #         elif type(route.waypoint_stage_ids[1][0]) is int:
        #             if type(route.waypoint_stage_ids[0][-1]) is list:
        #                 for j, us_waypoint in enumerate(route.waypoint_stage_ids[0][-1]):
        #                     journey.set_transition_for_stage(
        #                             us_waypoint,
        #                             jps.Transition.create_fixed_transition(route.waypoint_stage_ids[1][0])
        #                     )
        #             elif type(route.waypoint_stage_ids[0][-1]) is int:
        #                 journey.set_transition_for_stage(
        #                         route.waypoint_stage_ids[0][-1],
        #                         jps.Transition.create_fixed_transition(route.waypoint_stage_ids[1][0])
        #                 )

        #     if i in straight_tunnel_ids:
        #         if (type(route.waypoint_stage_ids[1][0]) is list
        #                 and type(route.waypoint_stage_ids[2][0]) is list
        #                 and len(route.waypoint_stage_ids[1][0]) == len(route.waypoint_stage_ids[2][0])):

        #             # Handle case with no upstage waypoints
        #             if len(route.waypoint_stage_ids[0]) == 0:
        #                 journey.set_transition_for_stage(
        #                         route.switch_stage_id,
        #                         jps.Transition.create_least_targeted_transition(route.waypoint_stage_ids[1][0])
        #                 )

        #             # Handle tunnel entry to exit transitions
        #             for j, entry_waypoint in enumerate(route.waypoint_stage_ids[1][0]):
        #                 journey.set_transition_for_stage(
        #                         entry_waypoint,
        #                         jps.Transition.create_fixed_transition(route.waypoint_stage_ids[2][0][j])
        #                 )

        #             # Handle tunnel exit to final exit transitions
        #             for end_waypoint in route.waypoint_stage_ids[2][0]:
        #                 journey.set_transition_for_stage(
        #                         end_waypoint,
        #                         jps.Transition.create_fixed_transition(route.exit_stage_id)
        #                 )
        #     elif i in fork_tunnel_ids:
        #         if (type(route.waypoint_stage_ids[1][0]) is list
        #                 and type(route.waypoint_stage_ids[2][0]) is list
        #                 and type(route.waypoint_stage_ids[2][1]) is list
        #                 and len(route.waypoint_stage_ids[1][0]) == len(route.waypoint_stage_ids[2][0])):

        #             # Handle case with no upstage waypoints
        #             if len(route.waypoint_stage_ids[0]) == 0:
        #                 journey.set_transition_for_stage(
        #                         route.switch_stage_id,
        #                         jps.Transition.create_least_targeted_transition(route.waypoint_stage_ids[1][0])
        #                 )

        #             # Handle tunnel entry to first set of exit stages (fork in the middle of the tunnel)
        #             for j, entry_waypoint in enumerate(route.waypoint_stage_ids[1][0]):
        #                 journey.set_transition_for_stage(
        #                         entry_waypoint,
        #                         jps.Transition.create_fixed_transition(route.waypoint_stage_ids[2][0][j])
        #                 )

        #             # Handle first set of exit stage (fork) to second set of exit stages (tunnel exit)
        #             for j, end_waypoint in enumerate(route.waypoint_stage_ids[2][0]):
        #                 if j != 1:  # Skip the middle exit waypoint to create the fork
        #                     journey.set_transition_for_stage(
        #                             end_waypoint,
        #                             jps.Transition.create_fixed_transition(route.waypoint_stage_ids[2][1][0 if j == 0 else 1])
        #                     )
        #                 else:  # Middle exit splits to both options
        #                     journey.set_transition_for_stage(
        #                             end_waypoint,
        #                             jps.Transition.create_least_targeted_transition(route.waypoint_stage_ids[2][1])
        #                     )

        #             # Handle tunnel exit to final exit transitions
        #             for end_waypoint in route.waypoint_stage_ids[2][1]:
        #                 journey.set_transition_for_stage(
        #                         end_waypoint,
        #                         jps.Transition.create_fixed_transition(route.exit_stage_id)
        #                 )

        #     route.journey_id = simulation.add_journey(journey)
        #     self.journey_ids[i] = route.journey_id
        #     run.log.log(f"Route [{i}]: Journey {route.journey_id} with stage ids: {route.get_all_stage_ids()}")

        for i, route in enumerate(self.routes):
            journey = jps.JourneyDescription([route.exit_stage_id])
            route.journey_id = simulation.add_journey(journey)
            self.journey_ids[i] = route.journey_id
            run.log.log(
                f"Route [{i}]: Simple-Journey {route.journey_id} with stage ids: {route.exit_stage_id}"
            )

        # Add agents for every human
        agents_by_route = {}
        agents_outside_zones = 0
        run.log.log(
            f"Simulation agent count before iterate: {simulation.agent_count()}"
        )

        for human in self.humans:
            if human.zone_id == -1:
                agents_outside_zones += 1
            if human.route_id not in agents_by_route:
                agents_by_route[human.route_id] = 0
            agents_by_route[human.route_id] += 1

        run.log.log(f"\nAgents outside zones: {agents_outside_zones}")
        run.log.log("\nAgent distribution by route:")
        for route_id in sorted(agents_by_route.keys()):
            count = agents_by_route[route_id]
            run.log.log(f"  Route {route_id}: {count} agents")

        # Check for problematic agents
        problematic = 0
        for human in self.humans:
            if human.route_id < 0 or human.route_id >= len(self.routes):
                run.log.log(
                    f"  PROBLEM: Human {human.human_id} route_id={human.route_id} (zone_id={human.zone_id})"
                )
                problematic += 1

        run.log.log(f"\nProblematic agents: {problematic}")
        run.log.log("=" * 80)

        run.log.log("Verifying exit stages exist in simulation...")
        for i, exit_stage_id in enumerate(self.exit_stage_ids.values()):
            run.log.log(f"Exit stage {i}: {exit_stage_id}")

        run.log.log("Verifying journey creation...")
        for i, route in enumerate(self.routes):
            run.log.log(
                f"Route {i}: journey_id={route.journey_id}, exit_stage_id={route.exit_stage_id}, type(journey_id)={type(route.journey_id)}"
            )
            if route.journey_id < 0:
                run.log.log(
                    f"ERROR: Route {i} has invalid journey_id: {route.journey_id}"
                )

        for human in self.humans:
            if human.route_id == -1:
                run.log.log(
                    f"WARNING: Human {human.human_id} has no valid route assigned (zone id: {human.zone_id}, position: {human.position}), skipping ..."
                )
            run.log.log(
                f"Adding agent {human.human_id}: route_id={human.route_id}, journey_id={route.journey_id}, exit_stage_id={route.exit_stage_id}"
            )

            route = self.routes[human.route_id]
            simulation.add_agent(
                jps.CollisionFreeSpeedModelV2AgentParameters(
                    time_gap=human.time_gap,
                    desired_speed=human.speed,
                    journey_id=route.journey_id,
                    strength_neighbor_repulsion=human.repulsion_strength,
                    range_neighbor_repulsion=self.agent_range_neighbor_repulsion,
                    # stage_id=self.routes[human.route_id].get_first_stage_id(),
                    stage_id=route.exit_stage_id,
                    position=human.position,
                )
            )

        run.log.log(f"Simulation initialized with {self.number_of_agents} agents.")

        current_agent_count: int = simulation.agent_count()
        agent_count_change_iteration: int = -1

        import jupedsim

        # Try just ONE iteration to see if it crashes immediately
        try:
            simulation.iterate()
            run.log.log(
                f"First iteration successful! JuPedSim version {jupedsim.__version__}"
            )
        except Exception as e:
            run.log.log(f"CRASH on first iteration: {e}")
            raise

        # Run the simulation
        try:
            while (
                simulation.agent_count() > 0 and simulation.iteration_count() < 100000
            ):
                simulation.iterate()

                if simulation.iteration_count() % 100 == 0:
                    run.log.log(
                        f"Simulation iteration {simulation.iteration_count()}, remaining agents: {simulation.agent_count()} ..."
                    )
                run.remaining_agents = simulation.agent_count()

                if simulation.agent_count() != current_agent_count:
                    current_agent_count = simulation.agent_count()
                    agent_count_change_iteration = simulation.iteration_count()

                if (
                    agent_count_change_iteration > 0
                    and simulation.iteration_count() - agent_count_change_iteration
                    > 10000
                ):
                    run.log.log(
                        f"WARNING: No change in agent count for too many iterations, stopping simulation to prevent infinite loop. Remaining agents: {simulation.agent_count()}."
                    )
                    break

        except Exception as e:
            run.log.log(f"ERROR during simulation: {type(e).__name__}: {str(e)}")
            import traceback

            run.log.log(traceback.format_exc())
            raise

        run.log.log(
            f"Simulation finished after {simulation.iteration_count()} iterations."
        )

        run.endTime = time.strftime("%Y-%m-%d %H:%M:%S")
        run.simulationDuration = simulation.elapsed_time()
        if run.remaining_agents > 0:
            run.log.log(
                f"WARNING: Simulation ended with {run.remaining_agents} agents still in simulation!"
            )

        # run.log.log(
        #     f"Simulation finished, reading trajectory data: {self.trajectory_file} ..."
        # )
        # trajectory_data, walkable_area = read_sqlite_file(self.trajectory_file)

        # anim = animate(trajectory_data, walkable_area, every_nth_frame=self.frame_rate)  # type: ignore
        # run.log.log("Animation created.")

        # if self.show_animation_in_browser:
        #     run.log.log("Showing animation in browser ...")
        #     anim.show(renderer="browser")  # type: ignore

        # if self.export_mp4:
        #     run.log.log("Creating .mp4-Video ...")
        #     mp4File = createFilename(
        #         filepath=self.mp4_filename, addDateTime=self.mp4_filename_add_time
        #     )
        #     export_to_mp4(
        #         data=trajectory_data,
        #         area=walkable_area,
        #         filename=mp4File,
        #         fps=10,
        #         every_nth_frame=self.frame_rate,
        #     )
        #     run.log.log(f".mp4-Video exported: {mp4File}")

        # Clean up large objects immediately after use
        # del trajectory_data
        # del walkable_area
        # del anim

        # Closing MLogger
        if run.log:
            run.log.close()
