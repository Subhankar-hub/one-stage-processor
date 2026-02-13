// regfile.sv
// 16x32 register file with two read ports and one write port.
// Register x0 (addr 0) is hardwired to zero.
// Synchronous write on rising clock. Combinational read ports.
// Debug output: exposes registers array as public unpacked array (u_regfile.regs).

`timescale 1ns/1ps
import isa_defs::*;

module regfile #(
    parameter integer REG_WIDTH = 32,
    parameter integer REG_COUNT = 16
) (
    input  logic                   clk,
    input  logic                   reset,       // synchronous reset (active high)
    input  logic                   we,          // write enable
    input  regaddr_t               waddr,
    input  logic [REG_WIDTH-1:0]   wdata,
    input  regaddr_t               raddr1,
    input  regaddr_t               raddr2,
    output logic [REG_WIDTH-1:0]   rdata1,
    output logic [REG_WIDTH-1:0]   rdata2
);

    // Internal register storage
    logic [REG_WIDTH-1:0] regs [0:REG_COUNT-1];

    // Initialize registers on synchronous reset (zero them)
    integer i;
    always_ff @(posedge clk) begin
        if (reset) begin
            for (i = 0; i < REG_COUNT; i = i + 1)
                regs[i] <= '0;
        end else begin
            if (we && (waddr != '0)) begin
                // x0 is hardwired to zero; prevent writes to 0.
                regs[waddr] <= wdata;
            end
            // keep regs[0] == 0
            regs[0] <= '0;
        end
    end

    // Combinational read ports
    always_comb begin
        rdata1 = regs[raddr1];
        rdata2 = regs[raddr2];
    end

    // Debug: expose regs array symbolically for cocotb access
    // Note: in simulation tests access via hierarchical path (dut.u_regfile.regs[idx])
    // is expected and used by the testbench scoreboard.
endmodule
