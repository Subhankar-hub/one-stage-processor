// data_memory.sv
// Behavioral data memory; word-addressed.
// Asynchronous read, synchronous write at posedge clk.

`timescale 1ns/1ps
module data_memory #(
    parameter DMEM_DEPTH = 256
) (
    input  logic                 clk,
    input  logic                 we,        // write enable
    input  logic [$clog2(DMEM_DEPTH)-1:0] addr,
    input  logic [31:0]          wdata,
    output logic [31:0]         rdata
);

    logic [31:0] mem [0:DMEM_DEPTH-1];

    // asynchronous read
    always_comb begin
        if (addr < DMEM_DEPTH)
            rdata = mem[addr];
        else
            rdata = 32'h00000000;
    end

    // synchronous write
    integer i;
    always_ff @(posedge clk) begin
        if (we) begin
            if (addr < DMEM_DEPTH)
                mem[addr] <= wdata;
        end
    end

    // Initialize to zeros for deterministic behavior
    initial begin
        for (i = 0; i < DMEM_DEPTH; i = i + 1) mem[i] = 32'h00000000;
    end

    // Note: tests access memory via hierarchical path (dut.u_dmem.mem[idx]).
endmodule
