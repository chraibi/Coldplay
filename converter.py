"""
Main converter interface that brings all components together.
"""

from mlogger import MLogger

class DXFToWKTConverter:
    """Main interface class for converting DXF files to WKT format."""
    
    def __init__(self, logger: MLogger) -> None:
        self._logger: MLogger = logger
        self._logger.log("DXFToWKTConverter initialized")
    
    def convert_file(self, dxf_path: str, output_mapping: dict[str, list[str]]) -> dict[str, list[str]]:
        """Convert a DXF file to WKT strings based on layer mapping.
        
        Args:
            dxf_path: Path to the DXF file
            output_mapping: Dictionary mapping layer names to output types
                          Example: {'WALKABLE_AREA': ['polyline'], 'WAYPOINTS': ['circle']}
        
        Returns:
            Dictionary with WKT strings for each requested output type
        """
        from dxf_processor import DXFProcessor
        
        self._logger.log(f"Starting conversion of: {dxf_path}")
        
        results: dict[str, list[str]] = {}
        
        try:
            dxf_file = DXFProcessor.load_dxf(dxf_path, self._logger)
            
            for layer_name, output_types in output_mapping.items():
                self._logger.log(f"Processing layer: {layer_name} for outputs: {output_types}")
                
                for output_type in output_types:
                    if output_type == 'polyline':
                        polylines = dxf_file.get_polylines_from_layer(layer_name)
                        wkt_strings = [polyline.to_wkt() for polyline in polylines]
                        key = f"{layer_name}_polylines"
                        results[key] = wkt_strings
                        self._logger.log(f"Generated {len(wkt_strings)} WKT strings for {key}")
                    
                    elif output_type == 'circle':
                        circles = dxf_file.get_circles_from_layer(layer_name)
                        wkt_strings = [circle.to_wkt() for circle in circles]
                        key = f"{layer_name}_circles"
                        results[key] = wkt_strings
                        self._logger.log(f"Generated {len(wkt_strings)} WKT strings for {key}")
            
            self._logger.log("Conversion completed successfully")
            
        except Exception as e:
            self._logger.log(f"Conversion failed: {e}", printToTerminal=True)
            raise
        
        return results