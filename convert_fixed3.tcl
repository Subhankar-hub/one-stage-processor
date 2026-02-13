# convert_fixed3.tcl - create Vivado project for one-stage-processor (fixed save)
set PROJECT_DIR [file normalize "/home/smith/vivado_projects/one_stage_processor"]
set PROJECT_NAME "one_stage_processor"
set PART_NAME "xc7k70tfbv676-1"
set TOP_MODULE "cpu_top"

set RTL_DIR  "/home/smith/Desktop/project/one-stage-processor/rtl"
set TB_DIR   "/home/smith/Desktop/project/one-stage-processor/tb"
set SIM_DIR  "/home/smith/Desktop/project/one-stage-processor/sim"

if {[file exists $PROJECT_DIR/$PROJECT_NAME.xpr]} {
    puts "Opening existing project: $PROJECT_DIR/$PROJECT_NAME.xpr"
    open_project $PROJECT_DIR/$PROJECT_NAME.xpr
} else {
    file mkdir -p $PROJECT_DIR
    create_project $PROJECT_NAME $PROJECT_DIR -part $PART_NAME
}

# Add design sources
foreach f [glob -nocomplain -directory $RTL_DIR -type f *.sv *.v] {
    add_files $f
}

# Add simulation sources
foreach f [glob -nocomplain -directory $TB_DIR -type f *.sv *.v] {
    add_files -fileset sim_1 $f
}

# Add program.hex if present
if {[file exists "$SIM_DIR/program.hex"]} {
    add_files -fileset sim_1 "$SIM_DIR/program.hex"
}

# Set include dirs (apply to sim fileset if exists)
if {[llength [get_filesets sim_1]] > 0} {
    set_property verilog_include_dirs [list $RTL_DIR] [get_filesets sim_1]
} else {
    set_property verilog_include_dirs [list $RTL_DIR] [current_fileset]
}

# Set top for simulation
if {[llength [get_filesets sim_1]] > 0} {
    set_property top $TOP_MODULE [get_filesets sim_1]
} else {
    set_property top $TOP_MODULE [current_fileset]
}

# Explicitly save the project to disk with a name
save_project_as $PROJECT_NAME $PROJECT_DIR

puts "Project created or updated: $PROJECT_DIR/$PROJECT_NAME.xpr"
