// alu.sv
// Simple ALU supporting add, sub, and pass-through.
// Combinational outputs only.

`timescale 1ns/1ps
import isa_defs::*;

module alu (
    input  logic [31:0]     a,
    input  logic [31:0]     b,
    input  alu_op_t         op,
    output logic [31:0]    result
);

    always_comb begin
        case (op)
            ALU_ADD:  result = a + b;
            ALU_SUB:  result = a - b;
            default:  result = a; // pass-through
        endcase
    end

endmodule
