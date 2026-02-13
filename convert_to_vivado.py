#!/usr/bin/env python3
"""
convert_to_vivado.py

Create a Vivado project from a local folder of Verilog/SystemVerilog files.
Generates a Tcl script and (optionally) invokes Vivado in batch mode to create the .xpr project.

Usage examples:
  # generate the TCL only
  python3 convert_to_vivado.py --src /path/to/rtl --out /path/to/project_dir --name one_stage_proj --part xc7a35tcpg236-1

  # generate and run Vivado (if vivado is in PATH or XILINX_VIVADO points to bin)
  python3 convert_to_vivado.py --src /mnt/data/one-stage-processor_unzipped --out /home/smith/vivado_projects/one_stage_proj --name one_stage_proj --part xc7a35tcpg236-1 --run

Arguments:
  --src       Folder containing .v/.sv files (recursive)
  --out       Output project folder (will be created if missing)
  --name      Vivado project name
  --part      Target part name (pick any 7-Series part for simulation-only)
  --top       Top module name (optional — script will try to guess)
  --run       If set, try to run Vivado to create the project (requires vivado in PATH or XILINX_VIVADO env)
  --tcl       Path to write the generated TCL (default: <out>/create_vivado_proj.tcl)
  --noprompt  Do not prompt before running vivado
  --verbose   More logging
"""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path
from textwrap import dedent

VERILOG_EXTS = ('.v', '.sv', '.vh', '.svh')

def find_verilog_files(src_dir):
    files = []
    for root, dirs, filenames in os.walk(src_dir):
        for f in filenames:
            if f.lower().endswith(VERILOG_EXTS):
                files.append(os.path.join(root, f))
    return sorted(files)

def guess_top_module(verilog_files):
    # heuristic: prefer names containing top, cpu, processor, one_stage, tb detection for testbench
    module_regex = re.compile(r'^\s*(?:module|interface)\s+([A-Za-z_][A-Za-z0-9_]*)', re.MULTILINE)
    modules = []
    for vf in verilog_files:
        try:
            txt = open(vf, 'r', encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        for m in module_regex.findall(txt):
            modules.append((m, vf))
    if not modules:
        return None
    priority = ['top', 'cpu', 'processor', 'one_stage', 'core', 'system']
    for p in priority:
        for m, vf in modules:
            if p in m.lower():
                # prefer non-testbench files
                if 'tb' in os.path.basename(vf).lower():
                    continue
                return m
    # fallback: first non-tb module
    for m, vf in modules:
        if 'tb' not in os.path.basename(vf).lower():
            return m
    # last fallback: first module
    return modules[0][0]

def partition_sources(verilog_files):
    sim_files = []
    design_files = []
    for f in verilog_files:
        name = os.path.basename(f).lower()
        # heuristics: testbench names usually contain tb or are inside folders named testbench/sim
        if 'tb' in name or 'testbench' in f.lower() or 'sim' in f.lower() and not name.endswith('.vh'):
            sim_files.append(f)
        else:
            design_files.append(f)
    # avoid empty design_files: if sim files detected and no design files, swap
    if not design_files and sim_files:
        design_files, sim_files = sim_files, []
    return design_files, sim_files

def make_tcl(project_dir, project_name, part_name, top_module, design_files, sim_files, tcl_path):
    # create relative paths in Tcl using absolute paths to avoid issues
    lines = []
    lines.append("# Auto-generated Vivado TCL script")
    lines.append(f'set PROJECT_DIR [file normalize "{project_dir}"]')
    lines.append(f'set PROJECT_NAME "{project_name}"')
    lines.append(f'set PART_NAME "{part_name}"')
    lines.append(f'set TOP_MODULE "{top_module}"')
    lines.append("")
    lines.append('if {[file exists $PROJECT_DIR/$PROJECT_NAME.xpr]} {')
    lines.append('    puts "Project exists, opening existing project."')
    lines.append('} else {')
    lines.append('    file mkdir $PROJECT_DIR')
    lines.append('    create_project $PROJECT_NAME $PROJECT_DIR -part $PART_NAME -in_memory false -force')
    lines.append('}')
    lines.append("")
    # Add design files
    lines.append("# Add design sources")
    for f in design_files:
        lines.append(f'add_files "{f}"')
    lines.append("")
    if sim_files:
        lines.append("# Add simulation sources to the sim fileset (sim_1)")
        for f in sim_files:
            lines.append(f'add_files -fileset sim_1 "{f}"')
        lines.append("")
    # Set top module on simulation fileset (so simulation uses correct top)
    lines.append("# Set top module for simulation")
    lines.append('if {[llength [get_filesets sim_1]] > 0} {')
    lines.append('    set_property top $TOP_MODULE [get_filesets sim_1]')
    lines.append('} else {')
    lines.append('    # fallback to current fileset (if sim_1 not present yet)')
    lines.append('    set_property top $TOP_MODULE [current_fileset]')
    lines.append('}')
    lines.append("")
    lines.append("save_project")
    lines.append("puts \"TCL script complete. Run:\\n  vivado -mode batch -source {0}\"".format(tcl_path))
    # write file
    with open(tcl_path, 'w') as f:
        f.write('\\n'.join(lines))
    return tcl_path

def find_vivado_executable():
    # check common env var
    env_path = os.environ.get("XILINX_VIVADO")
    if env_path and os.path.isfile(env_path):
        return env_path
    # check PATH
    for candidate in ("vivado", "/opt/Xilinx/Vivado/bin/vivado", str(Path.home()/\"xilinx\"/\"2025.2\"/\"Vivado\"/\"bin\"/\"vivado\")):
        if shutil.which(candidate):
            return candidate
    # fallback: rely on PATH 'vivado'
    return "vivado"

def run_vivado_batch(tcl_path, vivado_bin="vivado", noprompt=False, verbose=False):
    cmd = [vivado_bin, "-mode", "batch", "-source", tcl_path]
    if verbose:
        print("Running:", " ".join(cmd))
    if not noprompt:
        proc = subprocess.run(cmd)
    else:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return proc.returncode

def main():
    parser = argparse.ArgumentParser(description="Convert a folder of Verilog files into a Vivado project (Tcl)")
    parser.add_argument("--src", required=True, help="Source directory with Verilog/SystemVerilog files")
    parser.add_argument("--out", required=True, help="Output project directory")
    parser.add_argument("--name", required=True, help="Vivado project name")
    parser.add_argument("--part", required=True, help="Target part (pick any 7-Series part for simulation-only)")
    parser.add_argument("--top", help="Top module name (optional). If missing, the script will try to guess.")
    parser.add_argument("--run", action="store_true", help="If set, invoke Vivado in batch mode to create the project")
    parser.add_argument("--tcl", help="Tcl script path to write (default: <out>/create_vivado_proj.tcl)")
    parser.add_argument("--noprompt", action="store_true", help="Do not interactively prompt before running Vivado")
    parser.add_argument("--verbose", action="store_true", help="Verbose output")
    args = parser.parse_args()

    src = os.path.abspath(args.src)
    out = os.path.abspath(args.out)
    project_name = args.name
    part = args.part
    tcl_path = args.tcl or os.path.join(out, "create_vivado_proj.tcl")

    if not os.path.isdir(src):
        print("ERROR: src directory does not exist:", src, file=sys.stderr)
        sys.exit(2)
    os.makedirs(out, exist_ok=True)

    files = find_verilog_files(src)
    if not files:
        print("No Verilog/SystemVerilog files found in", src, file=sys.stderr)
        sys.exit(3)

    design_files, sim_files = partition_sources(files)
    guessed_top = guess_top_module(files)
    top = args.top or guessed_top
    if not top:
        print("ERROR: could not determine a top module. Supply --top <module_name>", file=sys.stderr)
        sys.exit(4)

    if args.verbose:
        print("Found files:", len(files))
        print("Design files:", len(design_files))
        print("Simulation files:", len(sim_files))
        print("Guessed top module:", guessed_top)

    # Ensure Tcl path directory exists
    os.makedirs(os.path.dirname(tcl_path), exist_ok=True)

    created_tcl = make_tcl(out, project_name, part, top, design_files, sim_files, tcl_path)
    print("Created TCL script at:", created_tcl)

    if args.run:
        # try to locate vivado
        vivado_bin = os.environ.get("XILINX_VIVADO") or "vivado"
        print("Attempting to run Vivado batch to create the project...")
        if not args.noprompt:
            ok = input("Run Vivado now? [y/N] ").strip().lower()
            if ok not in ("y", "yes"):
                print("Skipping Vivado run.")
                return
        ret = run_vivado_batch(created_tcl, vivado_bin=vivado_bin, noprompt=args.noprompt, verbose=args.verbose)
        if ret != 0:
            print("Vivado returned non-zero exit code:", ret)
            print("You can run manually: vivado -mode batch -source", created_tcl)
            sys.exit(ret)
        else:
            print("Vivado project created successfully. Open the project with Vivado GUI if needed.")

if __name__ == '__main__':
    # avoid heavy imports used in functions
    import shutil
    main()
