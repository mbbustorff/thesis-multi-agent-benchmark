from pathlib import Path
from src.environment.runner import SimulationRunner

def main():
    print("Initializing Multi-Agent POC Benchmark Run...")
    
    # 1. Ensure outputs directory exists
    output_dir = Path("outputs")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 2. Determine the default sequential filename beforehand
    existing_runs = list(output_dir.glob("trajectory_run_*.json"))
    next_index = len(existing_runs) + 1
    default_filename = f"trajectory_run_{next_index:03d}.json"
    
    # 3. Prompt the user for filename BEFORE running the simulation
    print(f"\nDefault output file: outputs/{default_filename}")
    user_input = input("Enter a custom filename (or press Enter to accept default): ").strip()
    
    if user_input:
        if not user_input.endswith(".json"):
            user_input += ".json"
        output_path = output_dir / user_input
    else:
        output_path = output_dir / default_filename
        
    print(f"\nStarting simulation... Output will be saved to: {output_path}\n")
    
    # 4. Point to your HIDDENBENCH scenario JSON and run the simulation
    scenario_file = "data/scenarios/hiddenbench1.json"
    runner = SimulationRunner(scenario_path=scenario_file)
    
    trajectory_result = runner.run_simulation()
    
    # 5. Save the Pydantic trajectory model to JSON when finished
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(trajectory_result.model_dump_json(indent=2))
        
    print(f"\nSimulation complete! Trajectory saved successfully to: {output_path}")

if __name__ == "__main__":
    main()