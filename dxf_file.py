"""
DXFFile class for representing and processing DXF file contents.
"""

from __future__ import annotations
import os
from ezdxf.document import Drawing
from ezdxf.entities.lwpolyline import LWPolyline as EZDXFLWPolyline
from ezdxf.entities.circle import Circle as EZDXFCircle
from ezdxf.layouts.base import BaseLayout
from typing import Union
from dxf_types import Vertex
from polyline import Polyline
from circle import Circle
from mlogger import MLogger


# Type alias for ezdxf entity types we care about
DXFEntity = Union[EZDXFLWPolyline, EZDXFCircle]


class DXFFile:
    """Represents a loaded DXF file with geometry extraction methods."""
    
    def __init__(self, doc: Drawing, file_path: str, logger: MLogger) -> None:
        self._doc: Drawing | None = doc
        self._file_path: str = file_path
        self._logger: MLogger = logger
        self._modelspace: BaseLayout | None = doc.modelspace()
        
        self._logger.log(f"DXFFile initialized for: {os.path.basename(file_path)}")
        self._logger.log(f"DXF version: {doc.dxfversion}")
    
    def get_polylines_from_layer(self, layer_name: str) -> list[Polyline]:
        """Extract all polylines from specified layer.
        
        Args:
            layer_name: Name of the layer to extract polylines from
            
        Returns:
            List of Polyline objects from the specified layer
        """
        
        self._logger.log(f"Extracting polylines from layer: '{layer_name}'")
        
        polylines: list[Polyline] = []
        
        if self._modelspace is None:
            self._logger.log(f"Error: DXF file was already closed", printToTerminal=True)
            return polylines
        
        try:
            # Query all LWPOLYLINE entities from the specified layer
            entities = self._modelspace.query(f'LWPOLYLINE[layer=="{layer_name}"]')
            
            for entity in entities:
                # Type narrowing: ensure we have a LWPolyline entity
                if not isinstance(entity, EZDXFLWPolyline):
                    continue
                    
                try:
                    vertices: list[Vertex] = []
                    
                    # Get points from the polyline
                    points = entity.get_points()
                    for point in points:
                        # Each point is a tuple with at least 2 elements (x, y)
                        x = float(point[0])
                        y = float(point[1])
                        vertices.append((x, y))
                    
                    # Check if polyline is closed
                    closed = bool(entity.closed)
                    
                    polyline = Polyline(
                        vertices=vertices,
                        closed=closed,
                        logger=self._logger
                    )
                    polylines.append(polyline)
                    
                    self._logger.log(f"  - Extracted polyline with {len(vertices)} vertices")
                    
                except Exception as e:
                    self._logger.log(f"Error processing polyline entity: {e}", printToTerminal=True)
            
            self._logger.log(f"Extracted {len(polylines)} polylines from layer '{layer_name}'")
            
        except Exception as e:
            self._logger.log(f"Error extracting polylines from layer '{layer_name}': {e}", printToTerminal=True)
        
        return polylines
    
    def get_circles_from_layer(self, layer_name: str) -> list[Circle]:
        """Extract all circles from specified layer.
        
        Args:
            layer_name: Name of the layer to extract circles from
            
        Returns:
            List of Circle objects from the specified layer
        """
        
        self._logger.log(f"Extracting circles from layer: '{layer_name}'")
        
        circles: list[Circle] = []
        
        if self._modelspace is None:
            self._logger.log(f"Error: DXF file was already closed", printToTerminal=True)
            return circles
        
        try:
            # Query all CIRCLE entities from the specified layer
            entities = self._modelspace.query(f'CIRCLE[layer=="{layer_name}"]')
            
            for entity in entities:
                # Type narrowing: ensure we have a Circle entity
                if not isinstance(entity, EZDXFCircle):
                    continue
                    
                try:
                    # Extract center and radius
                    center_x = entity.dxf.center.x
                    center_y = entity.dxf.center.y
                    radius = entity.dxf.radius
                    
                    circle_obj = Circle(
                        center=(center_x, center_y),
                        radius=radius,
                        logger=self._logger
                    )
                    circles.append(circle_obj)
                    
                    self._logger.log(f"  - Extracted circle at ({center_x:.2f}, {center_y:.2f})")
                    
                except Exception as e:
                    self._logger.log(f"Error processing circle entity: {e}", printToTerminal=True)
            
            self._logger.log(f"Extracted {len(circles)} circles from layer '{layer_name}'")
            
        except Exception as e:
            self._logger.log(f"Error extracting circles from layer '{layer_name}': {e}", printToTerminal=True)
        
        return circles
    
    def __repr__(self) -> str:
        return f"DXFFile({os.path.basename(self._file_path)})"
    
    def close(self) -> None:
        """Explicitly close the DXF document to release file handle."""
        if self._doc is not None:
            self._logger.log(f"Closing DXF file: {os.path.basename(self._file_path)}")
            self._modelspace = None
            self._doc = None