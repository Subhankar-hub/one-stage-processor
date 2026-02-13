// control_unit.sv
// Decodes opcodes into control signals for data path.
// No sequential logic here - pure combinational decode.

`timescale 1ns/1ps
import isa_defs::*;

module control_unit (
    input  opcode_t         opcode,
    output logic            reg_write,    // write-back enable to register file
    output logic            mem_read,
    output logic            mem_write,
    output logic            alu_src_imm,  // select immediate as ALU operand b
    output isa_defs::alu_op_t alu_op,
    output logic            mem_to_reg     // write to reg from mem (load)
);

    always_comb begin
        // default values
        reg_write   = 1'b0;
        mem_read    = 1'b0;
        mem_write   = 1'b0;
        alu_src_imm = 1'b0;
        alu_op      = isa_defs::ALU_ADD;
        mem_to_reg  = 1'b0;

        unique case (opcode)
            isa_defs::OPC_NOP: begin
                // do nothing
            end
            isa_defs::OPC_ADD: begin
                reg_write = 1'b1;
                alu_src_imm = 1'b0;
                alu_op = isa_defs::ALU_ADD;
                mem_to_reg = 1'b0;
            end
            isa_defs::OPC_SUB: begin
                reg_write = 1'b1;
                alu_src_imm = 1'b0;
                alu_op = isa_defs::ALU_SUB;
                mem_to_reg = 1'b0;
            end
            isa_defs::OPC_ADDI: begin
                reg_write = 1'b1;
                alu_src_imm = 1'b1;
                alu_op = isa_defs::ALU_ADD;
                mem_to_reg = 1'b0;
            end
            isa_defs::OPC_LOAD: begin
                reg_write = 1'b1;
                mem_read = 1'b1;
                alu_src_imm = 1'b1;
                alu_op = isa_defs::ALU_ADD; // compute address
                mem_to_reg = 1'b1;
            end
            isa_defs::OPC_STORE: begin
                mem_write = 1'b1;
                alu_src_imm = 1'b1;
                alu_op = isa_defs::ALU_ADD; // compute address
                reg_write = 1'b0;
            end
            default: begin
                // treat unknown as NOP (safe)
            end
        endcase
    end

endmodule
