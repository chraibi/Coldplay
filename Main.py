from mlogger import MLogger
from utils import *
import time
from simulation import Simulation
from simulation_run import SimulationRun

m: MLogger = MLogger(
    printToTerminal=True,
    writeTimeInTerminal=False,
    printToFile=True,
    writeTimeInFile=True,
    filename=f"Log/Session {time.strftime('%Y-%m-%d %H-%M-%S')}.log",
)

m.log("### Starting sission ###")

simulations: list[Simulation] = []

simulation1: Simulation = Simulation(
    dxf_file_path="./DXF/Coldplay/EHS Coldplay v40.dxf",
    simulation_identifier="Simulation Coldplay EHS",
    number_of_agents=100,
    logger=m,
)

simulations.append(simulation1)

# simulation1.calculate_drawing_calculations()

# simulation1.plot_geometry()
# simulation1.plot_journeys()

# Sometimes you only need to see the geometry without starting the simulation
# stop_execution()

simulation1.simulation_runs.append(SimulationRun(logger=m))

simulations.append(simulation1)
simulations.append(simulation1)
simulations.append(simulation1)
simulations.append(simulation1)
simulations.append(simulation1)
simulations.append(simulation1)


m.log(f"### Session data:")
m.log(f"### Simulations ({len(simulations)}): {[str(si) for si in simulations]}")

# Initialize simulations and run them
for i, si in enumerate(simulations):
    m.log(
        f"### Simulation {si.simulation_identifier}, {i + 1} of {len(simulations)} initialized. "
    )
    m.log(
        f"### Simulation runs ({len(simulation1.simulation_runs)}): {[str(sr) for sr in si.simulation_runs]}"
    )
    m.log(f"### Starting executing the simulation runs ...")

    si.execute_simulation_run()

    m.log(
        f"### Simulation {si.simulation_identifier}, {i + 1} of {len(simulations)} finished."
    )

    m.log(
        f"### Simulation {si.simulation_identifier}, {i + 1} of {len(simulations)} simulation runs:"
    )
    for j, r in enumerate(si.simulation_runs):
        m.log(
            f"- Run {j + 1}: Start: {r.startTime}, End: {r.endTime}, Simulation duration: {convertSecondsToTimeString(r.simulationDuration)}"
        )


m.log("### End of sission ###")
# Closing logger
m.close()
