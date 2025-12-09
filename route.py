class Route:
    def __init__(self, id: int,
                 switch_drawing_id: int,
                 exit_drawing_id: int,
                 waypoint_drawing_ids: tuple[list[int | list[int]], list[int | list[int]], list[int | list[int]]]) -> None:
        self.id: int = id

        self.exit_drawing_id: int = exit_drawing_id
        self.switch_drawing_id: int = switch_drawing_id
        self.waypoint_drawing_ids: tuple[list[int | list[int]], list[int | list[int]], list[int | list[int]]] = waypoint_drawing_ids # Waypoint ids per type: (upstage, tunnel entry, tunnel exit)
        
        self.exit_stage_id: int = -1
        self.switch_stage_id: int = -1
        self.waypoint_stage_ids: tuple[list[int | list[int]], list[int | list[int]], list[int | list[int]]] = ([], [], []) # Waypoint ids per type: (upstage, tunnel entry, tunnel exit)
        
        self.journey_id: int = -1
    
    def __str__(self) -> str:
        return f"Route {self.id}"
    
    def get_first_stage_id(self) -> int:
        return self.switch_stage_id
    
    def get_all_stage_ids(self) -> list[int]:
        stage_ids: list[int] = [self.switch_stage_id]
        
        for i in range(len(self.waypoint_stage_ids)):
            for waypoint_list in self.waypoint_stage_ids[i]:
                if type(waypoint_list) is int:
                    stage_ids.append(waypoint_list)
                elif type(waypoint_list) is list:
                    for waypoint_id in waypoint_list:
                        stage_ids.append(waypoint_id)

        stage_ids.append(self.exit_stage_id)
        return stage_ids