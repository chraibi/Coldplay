from mlogger import MLogger
import time


class SimulationRun:
    def __init__(
        self,
        startTime: str = "",
        logger: MLogger | None = None,
        simulationDuration: float = -1,
        endTime: str = "",
    ):
        self.startTime: str = startTime
        self.simulationDuration: float = simulationDuration
        self.endTime: str = endTime
        self.remaining_agents: int = -1

        # Create the logger
        if logger:
            self.log: MLogger = logger
        else:
            self.log: MLogger = MLogger(
                printToTerminal=True,
                writeTimeInTerminal=False,
                printToFile=True,
                writeTimeInFile=True,
                filename=f"Log/SimulationRun {time.strftime('%Y-%m-%d %H:%M:%S')}.log",
            )
