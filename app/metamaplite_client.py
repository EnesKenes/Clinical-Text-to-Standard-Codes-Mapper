import subprocess
import platform
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
METAMAP_DIR = BASE_DIR / "public_mm_lite"

def run_metamap_lite(text: str) -> str:
    # Detect Operating System
    system_platform = platform.system()
    
    if system_platform == "Windows":
        script_name = "metamaplite.bat"
        # On Windows, shell=True is often required to execute batch files via subprocess
        use_shell = True
        # Ensure we point to the file correctly
        command_executable = str(METAMAP_DIR / script_name)
    else:
        # Linux/MacOS
        script_name = "./metamaplite.sh"
        use_shell = False
        command_executable = script_name

    # Construct the full command arguments
    # Note: We pass the command as a list. On Windows with shell=True, 
    # subprocess handles the conversion to a command string.
    command = [
        command_executable,
        "--pipe",
        "--outputformat=json",
        "--restrict_to_sources=SNOMEDCT_US,RXNORM",
        "--usecontext"
    ]

    try:
        process = subprocess.run(
            command,
            input=text,
            text=True,
            capture_output=True,
            cwd=METAMAP_DIR,
            shell=use_shell
        )
    except FileNotFoundError:
         raise RuntimeError(f"Could not find the script {script_name} in {METAMAP_DIR}. Make sure it exists.")

    if process.returncode != 0:
        raise RuntimeError(f"MetaMapLite Error: {process.stderr}")

    return process.stdout