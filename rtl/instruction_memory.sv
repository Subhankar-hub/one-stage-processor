// instruction_memory.sv
// Simple behavioral instruction memory (word addressed).
// Preloaded at time 0 from sim/program.hex using $readmemh.

`timescale 1ns/1ps
module instruction_memory #(
    parameter IMEM_DEPTH = 256
) (
    input  logic [$clog2(IMEM_DEPTH)-1:0] addr, // word-index address (pc)
    output logic [31:0]                    instr
);

    // memory array
    logic [31:0] mem [0:IMEM_DEPTH-1];

    // Combinational read (asynchronous)
    always_comb begin
        instr = mem[addr];
    end

    // Initialize memory from file (hex, 32-bit words)
    initial begin
        // Default zero
        integer i;
        for (i = 0; i < IMEM_DEPTH; i = i + 1) mem[i] = 32'h00000000;
        // load program
        $readmemh("sim/program.hex", mem);
    end

endmodule
