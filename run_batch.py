"""
Automated Bug Reproduction Script for JuPedSim Silent Crashes
This script runs the simulation multiple times to trigger and log the intermittent crash.
"""

import faulthandler
import sys
import time
import traceback
from pathlib import Path

# Enable fault handler to catch C++ segfaults
with open("faulthandler_log.txt", "w") as f:
    faulthandler.enable(file=f)
    print("Fault handler enabled, will log to faulthandler_log.txt")

from mlogger import MLogger
from utils import *
from simulation import Simulation
from simulation_run import SimulationRun


def run_single_simulation(run_number: int, master_log: MLogger) -> bool:
    """
    Run a single simulation and return True if successful, False if crashed.

    Args:
        run_number: Which reproduction attempt this is
        master_log: Main logger for tracking all attempts

    Returns:
        True if simulation completed, False if it failed/crashed
    """
    run_identifier = f"Run_{run_number:04d}_{time.strftime('%Y%m%d_%H%M%S')}"

    try:
        master_log.log(f"\n{'=' * 80}")
        master_log.log(f"STARTING REPRODUCTION ATTEMPT #{run_number}")
        master_log.log(f"Identifier: {run_identifier}")
        master_log.log(f"{'=' * 80}")

        # Create a logger for this specific run
        run_logger: MLogger = MLogger(
            printToTerminal=True,
            writeTimeInTerminal=False,
            printToFile=True,
            writeTimeInFile=True,
            filename=f"Log/Reproduction_{run_identifier}.log",
        )

        run_logger.log(f"Reproduction attempt #{run_number} started")

        # Create simulation
        master_log.log(f"[{run_number}] Creating simulation...")
        run_logger.log("Creating simulation...")

        simulation1: Simulation = Simulation(
            dxf_file_path="./DXF/Coldplay/EHS Coldplay v40.dxf",
            simulation_identifier=f"Simulation_Coldplay_EHS_{run_identifier}",
            number_of_agents=100,
            logger=run_logger,
        )

        master_log.log(f"[{run_number}] Simulation created successfully")
        run_logger.log("Simulation object created")

        # Create and add simulation run
        master_log.log(f"[{run_number}] Adding simulation run...")
        run_logger.log("Creating simulation run...")

        simulation_run = SimulationRun(logger=run_logger)
        simulation1.simulation_runs.append(simulation_run)

        master_log.log(f"[{run_number}] Executing simulation run...")
        run_logger.log("Starting simulation execution...")

        # Execute the simulation
        simulation1.execute_simulation_run()

        # CHECK: Verify all agents exited the simulation
        for j, r in enumerate(simulation1.simulation_runs):
            if (
                hasattr(r, "remaining_agents")
                and r.remaining_agents is not None
                and r.remaining_agents > 0
            ):
                error_msg = f"ERROR: Simulation run {j + 1} ended with {r.remaining_agents} agents still in simulation!"
                master_log.log(f"[{run_number}] {error_msg}")
                run_logger.log(error_msg)
                run_logger.close()
                return False

        master_log.log(f"[{run_number}] ✅ SIMULATION COMPLETED SUCCESSFULLY")
        master_log.log(f"[{run_number}] Run time: {run_logger}")
        run_logger.log("Simulation execution completed successfully")
        run_logger.close()

        return True

    except KeyboardInterrupt:
        master_log.log(f"[{run_number}] ⚠️  INTERRUPTED BY USER")
        raise

    except Exception as e:
        master_log.log(f"[{run_number}] ❌ EXCEPTION CAUGHT: {type(e).__name__}")
        master_log.log(f"[{run_number}] Error: {str(e)}")
        master_log.log(f"[{run_number}] Traceback:")
        for line in traceback.format_exc().split("\n"):
            if line.strip():
                master_log.log(f"[{run_number}]   {line}")

        try:
            run_logger.log(f"ERROR: {type(e).__name__}: {str(e)}")
            run_logger.log(traceback.format_exc())
            run_logger.close()
        except:
            pass

        return False


def run_reproduction_batch(num_runs: int = 50):
    """
    Run multiple simulation attempts to trigger the bug.

    Args:
        num_runs: How many times to run the simulation
    """

    # Create master logger
    master_log: MLogger = MLogger(
        printToTerminal=True,
        writeTimeInTerminal=False,
        printToFile=True,
        writeTimeInFile=True,
        filename=f"Log/BugReproduction_Master_{time.strftime('%Y-%m-%d_%H-%M-%S')}.log",
    )

    master_log.log("=" * 80)
    master_log.log("JuPedSim BUG REPRODUCTION BATCH")
    master_log.log("=" * 80)
    master_log.log(f"Running {num_runs} simulations to trigger intermittent crash...")
    master_log.log(f"Start time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    master_log.log("=" * 80)

    successful_runs = 0
    failed_runs = 0
    crashed_runs = []
    successful_runs_list = []

    start_time = time.time()

    try:
        for i in range(1, num_runs + 1):
            try:
                # Run single simulation
                success = run_single_simulation(i, master_log)

                if success:
                    successful_runs += 1
                    successful_runs_list.append(i)
                    master_log.log(
                        f"Progress: {i}/{num_runs} ({successful_runs} successful, {failed_runs} failed)"
                    )
                else:
                    failed_runs += 1
                    crashed_runs.append(i)
                    master_log.log(
                        f"Progress: {i}/{num_runs} ({successful_runs} successful, {failed_runs} failed)"
                    )

                # Small delay between runs to avoid resource exhaustion
                time.sleep(1)

            except KeyboardInterrupt:
                master_log.log("\n" + "=" * 80)
                master_log.log("INTERRUPTED BY USER")
                master_log.log("=" * 80)
                break

            except Exception as e:
                # Unexpected exception outside the simulation (shouldn't happen)
                master_log.log(
                    f"\n❌ UNEXPECTED ERROR in reproduction loop at run {i}:"
                )
                master_log.log(f"   {type(e).__name__}: {str(e)}")
                master_log.log(traceback.format_exc())
                crashed_runs.append(i)
                failed_runs += 1

    except Exception as outer_e:
        master_log.log(f"\n❌ CRITICAL ERROR in batch loop: {outer_e}")
        master_log.log(traceback.format_exc())

    finally:
        # Final report
        elapsed_time = time.time() - start_time

        master_log.log("\n" + "=" * 80)
        master_log.log("FINAL REPORT")
        master_log.log("=" * 80)
        master_log.log(f"Total runs: {successful_runs + failed_runs}")
        master_log.log(f"✅ Successful: {successful_runs}")
        master_log.log(f"❌ Failed: {failed_runs}")
        master_log.log(
            f"Elapsed time: {elapsed_time:.2f} seconds ({elapsed_time / 60:.2f} minutes)"
        )

        if successful_runs + failed_runs > 0:
            success_rate = (successful_runs / (successful_runs + failed_runs)) * 100
            master_log.log(f"Success rate: {success_rate:.1f}%")

        if crashed_runs:
            master_log.log(f"\n⚠️  RUNS THAT FAILED: {crashed_runs}")
            master_log.log(f"\nCheck the following log files for error details:")
            for run_num in crashed_runs:
                master_log.log(f"  - Log/Reproduction_Run_{run_num:04d}_*.log")
        else:
            master_log.log(f"\n✅ All runs completed successfully!")

        master_log.log(f"\nEnd time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        master_log.log("=" * 80)

        master_log.close()

        # Also save a summary to a text file
        summary_file = (
            f"BugReproduction_Summary_{time.strftime('%Y-%m-%d_%H-%M-%S')}.txt"
        )
        with open(summary_file, "w") as f:
            f.write("=" * 80 + "\n")
            f.write("JuPedSim BUG REPRODUCTION SUMMARY\n")
            f.write("=" * 80 + "\n")
            f.write(f"Total runs: {successful_runs + failed_runs}\n")
            f.write(f"✅ Successful: {successful_runs}\n")
            f.write(f"❌ Failed: {failed_runs}\n")
            f.write(f"Elapsed time: {elapsed_time:.2f} seconds\n")
            if successful_runs + failed_runs > 0:
                success_rate = (successful_runs / (successful_runs + failed_runs)) * 100
                f.write(f"Success rate: {success_rate:.1f}%\n")

            if crashed_runs:
                f.write(f"\nRuns that failed: {crashed_runs}\n")

            f.write(f"\nCheck log files in ./Log/ for details\n")

        print(
            f"\n✅ Reproduction batch complete. Check 'Log/' directory for detailed logs."
        )
        print(f"✅ Summary saved to: {summary_file}")


if __name__ == "__main__":
    num_runs = 5
    run_reproduction_batch(num_runs=num_runs)
