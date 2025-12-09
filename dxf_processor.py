"""
Main DXFProcessor factory class for loading DXF files.
"""
import os
import ezdxf
from ezdxf.document import Drawing
from ezdxf.lldxf.const import DXFError
from mlogger import MLogger
from dxf_file import DXFFile


class DXFProcessor:
    """Main factory class for loading and processing DXF files."""
    
    @staticmethod
    def load_dxf(file_path: str, logger: MLogger) -> 'DXFFile':
        """Load a DXF file and return a DXFFile instance.
        
        Args:
            file_path: Path to the DXF file
            logger: MLogger instance for logging
            
        Returns:
            DXFFile instance for the loaded DXF file
            
        Raises:
            FileNotFoundError: If DXF file doesn't exist
            ezdxf.DXFError: If DXF file is invalid or corrupted
        """
        
        logger.log(f"Loading DXF file: {file_path}")
        
        if not os.path.exists(file_path):
            error_msg = f"DXF file not found: {file_path}"
            logger.log(error_msg, printToTerminal=True)
            raise FileNotFoundError(error_msg)
        
        try:
            doc: Drawing = ezdxf.readfile(file_path) # type: ignore
            logger.log("DXF file loaded successfully")
            
            dxf_file = DXFFile(doc, file_path, logger)
            logger.log("DXFFile instance created successfully")
            
            return dxf_file
            
        except DXFError as e:
            error_msg = f"Failed to load DXF file: {e}"
            logger.log(error_msg, printToTerminal=True)
            raise
        except Exception as e:
            error_msg = f"Unexpected error loading DXF file: {e}"
            logger.log(error_msg, printToTerminal=True)
            raise