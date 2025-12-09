class Tunnel:
    def __init__(
            self, 
            id: int, 
            name: str, 
            width: float) -> None:
            # reference_point: tuple[float, float], 
            # exit_polygon: Polygon, 
            # us_wypoint_ids: list[int]) -> None:
            # us_waypoints: list[tuple[float, float]]) -> None:
        self.id: int = id
        self.name: str = name
        self.width: float = width
        # self.reference_point: tuple[float, float] = reference_point  # From CAD circle
        # self.exit_polygon: Polygon = exit_polygon
        # self.us_waypoint_ids: list[int] = us_wypoint_ids  # Manually assigned
        # self.us_waypoints: list[tuple[float, float]] = us_waypoints  # Manually assigned
        self.capacity_ratio: float = 1.0  # Calculated from width
        # self.zone_polygon: Polygon | MultiPolygon | None = None
    
    def calculate_capacity_ratio(self, total_width: float) -> None:
        self.capacity_ratio = self.width / total_width