"""
Polyline class for representing and converting DXF polylines to WKT.
"""

from dxf_types import Vertex
from mlogger import MLogger

class Polyline:
    """Represents a polyline from DXF file with WKT conversion capability."""
    
    def __init__(self, vertices: list[Vertex], closed: bool, logger: MLogger) -> None:
        self.vertices: list[Vertex] = vertices
        self.closed: bool = closed
        self._logger: MLogger = logger
        
        self._logger.log(f"Polyline created with {len(vertices)} vertices, closed: {closed}")
    
    def to_wkt(self) -> str:
        """Convert polyline to WKT format.
        
        Returns:
            POLYGON for closed polylines, LINESTRING for open polylines
        """
        try:
            if not self.vertices:
                self._logger.log("Warning: Empty polyline encountered", printToTerminal=True)
                return "LINESTRING EMPTY"
            
            if self.closed:
                # ADD THIS BLOCK: Auto-close only if the polyline is marked as closed
                if len(self.vertices) >= 3:
                    # Check if already closed (first and last vertex are the same)
                    first_x, first_y = self.vertices[0]
                    last_x, last_y = self.vertices[-1]
                    
                    # Use tolerance for floating point comparison
                    is_already_closed = (abs(first_x - last_x) < 1e-9 and 
                                    abs(first_y - last_y) < 1e-9)
                    
                    if not is_already_closed:
                        # Not closed - add first vertex at the end for WKT compliance
                        closed_vertices = self.vertices + [self.vertices[0]]
                        coord_string = ", ".join(f"{x} {y}" for x, y in closed_vertices)
                        self._logger.log(f"Auto-closed polyline for WKT compliance")
                    else:
                        # Already closed - use as is
                        coord_string = ", ".join(f"{x} {y}" for x, y in self.vertices)
                else:
                    # Not enough vertices - use as is but log warning
                    coord_string = ", ".join(f"{x} {y}" for x, y in self.vertices)
                    self._logger.log("Warning: Closed polyline has fewer than 3 vertices", printToTerminal=True)
                
                wkt = f"POLYGON (({coord_string}))"
                self._logger.log(f"Converted closed polyline to POLYGON with {len(self.vertices)} points")
            else:
                # Open polylines remain as LINESTRING - no changes needed here
                coord_string = ", ".join(f"{x} {y}" for x, y in self.vertices)
                wkt = f"LINESTRING ({coord_string})"
                self._logger.log(f"Converted open polyline to LINESTRING with {len(self.vertices)} points")
                
            return wkt
            
        except Exception as e:
            self._logger.log(f"Error converting polyline to WKT: {e}", printToTerminal=True)
            return "LINESTRING EMPTY"
    
    # def to_wkt(self) -> str:
    #     """Convert polyline to WKT format.
        
    #     Returns:
    #         POLYGON for closed polylines, LINESTRING for open polylines
    #     """
    #     try:
    #         if not self.vertices:
    #             self._logger.log("Warning: Empty polyline encountered", printToTerminal=True)
    #             return "LINESTRING EMPTY"
            
    #         # Format vertices as space-separated coordinates
    #         coord_string = ", ".join(f"{x} {y}" for x, y in self.vertices)
            
    #         if self.closed:
    #             wkt = f"POLYGON (({coord_string}))"
    #             self._logger.log(f"Converted closed polyline to POLYGON with {len(self.vertices)} points")
    #         else:
    #             wkt = f"LINESTRING ({coord_string})"
    #             self._logger.log(f"Converted open polyline to LINESTRING with {len(self.vertices)} points")
                
    #         return wkt
            
    #     except Exception as e:
    #         self._logger.log(f"Error converting polyline to WKT: {e}", printToTerminal=True)
    #         return "LINESTRING EMPTY"
    
    def __repr__(self) -> str:
        return f"Polyline(vertices={len(self.vertices)}, closed={self.closed})"