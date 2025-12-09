"""
Circle class for representing and converting DXF circles to WKT points.
"""

from dxf_types import Vertex
from mlogger import MLogger


class Circle:
    """Represents a circle from DXF file with WKT conversion capability."""
    
    def __init__(self, center: Vertex, radius: float, logger: MLogger) -> None:
        self.center: Vertex = center
        self.radius: float = radius
        self._logger: MLogger = logger
        
        self._logger.log(f"Circle created at {center} with radius {radius:.2f}")
    
    def to_wkt(self) -> str:
        """Convert circle to WKT point format (center point only).
        
        Returns:
            POINT WKT representation of the circle's center
        """
        try:
            x, y = self.center
            wkt = f"POINT ({x} {y})"
            self._logger.log(f"Converted circle to POINT at ({x:.2f}, {y:.2f})")
            return wkt
            
        except Exception as e:
            self._logger.log(f"Error converting circle to WKT: {e}", printToTerminal=True)
            return "POINT EMPTY"
    
    def __repr__(self) -> str:
        return f"Circle(center={self.center}, radius={self.radius:.2f})"