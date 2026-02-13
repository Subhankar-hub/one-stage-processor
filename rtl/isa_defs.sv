// isa_defs.sv
// Package with ISA constants and typedefs

package isa_defs;

    // Opcode width and types
    typedef logic [5:0] opcode_t;
    typedef logic [3:0] regaddr_t;     // 4-bit register address (16 registers)
    typedef logic [13:0] imm14_t;      // 14-bit immediate field

    // Opcodes
    parameter opcode_t OPC_NOP   = 6'd0;
    parameter opcode_t OPC_ADD   = 6'd1;
    parameter opcode_t OPC_SUB   = 6'd2;
    parameter opcode_t OPC_ADDI  = 6'd3;
    parameter opcode_t OPC_LOAD  = 6'd4;
    parameter opcode_t OPC_STORE = 6'd5;

    // ALU ops (for control signals)
    typedef enum logic [1:0] {
        ALU_ADD = 2'd0,
        ALU_SUB = 2'd1,
        ALU_PASS = 2'd2
    } alu_op_t;

endpackage : isa_defs
