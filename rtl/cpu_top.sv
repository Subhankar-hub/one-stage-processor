// cpu_top.sv 
// Top-level single-cycle CPU: fetch + decode + execute + writeback in a single clock.
// Synchronous reset. No pipelining. Instruction memory preloaded.
// Instance names: u_imem, u_ctrl, u_regfile, u_alu, u_dmem
// Designed for clean verification access to internal memories and register file.

`timescale 1ns / 1ps
import isa_defs::*;

module cpu_top #(
    parameter IMEM_DEPTH = 256,
    parameter DMEM_DEPTH = 256
) (
    input logic clk,
    input logic reset  // synchronous reset (active high)

);

  // program counter (word-addressed)
  logic              [$clog2(IMEM_DEPTH)-1:0] pc;
  logic              [$clog2(IMEM_DEPTH)-1:0] pc_next;

  // Instruction Fields
  opcode_t                                    opcode;
  regaddr_t                                   rd;
  regaddr_t                                   rs1;
  regaddr_t                                   rs2;
  imm14_t                                     imm14;

  // Register file signals
  logic              [                  31:0] rs1_data;
  logic              [                  31:0] rs2_data;
  logic              [                  31:0] write_back_data;
  logic                                       reg_write_en;

  // Control Signals
  logic                                       mem_read;
  logic                                       mem_write;
  logic                                       alu_src_imm;
  isa_defs::alu_op_t                          alu_op;
  logic                                       mem_to_reg;

  // ALU wires 
  logic              [                  31:0] alu_b;
  logic              [                  31:0] alu_results;

  // Data memory wires 
  logic              [                  31:0] dmem_rdata;
  logic              [$clog2(DMEM_DEPTH)-1:0] dmem_addr;
  logic              [                  31:0] dmem_write;

  // Instantiate instruction memory 
  instruction_memory #(
      .IMEM_DEPTH(IMEM_DEPTH)
  ) u_imem (
      .addr (pc),
      .instr(instr)
  );

  // Decode instruction fileds
  always_comb begin
    opcode = instr[31:26];
    rd = instr[25:22];
    rs1 = instr[21:18];
    rs2 = instr[17:14];
    imm14 = instr[13:0];
  end

  // sign-extend imm14 to 32 bits
  function automatic logic [31:0] signext_imm14(input imm14_t imm);
    signext_imm14 = {{18{imm[13]}}, imm};
  endfunction

  // Instantiate control unit 
  control_unit u_ctrl (
      .opcode(opcode),
      .reg_write(reg_write_en),
      .mem_write(mem_write),
      .alu_src_imm(alu_src_imm),
      .alu_op(alu_op),
      .mem_to_reg(mem_to_reg)

  );

  // Instantiate register file 
  regfile u_regfile (
      .clk(clk),
      .reset(reset),
      .we(reg_write_en),
      .waddr(rd),
      .wdata(write_back_data),
      .raddr1(rs1),
      .raddr2(rs2),
      .rdata1(rs1_data),
      .rdata2(rs2_data),
  );

  // ALU operand B selection
  always_comb begin
    if (alu_src_imm) alu_b = signext_imm14(imm14);
    else alu_b = rs2_data;
  end

  // ALU 
  alu u_alu (
      .a(rs1_data),
      .b(alu_b),
      .op(alu_op),
      .result(alu_result)
  );

  // Data memory address and write data (word-indexed)
  // Because memory is word-indexed, address is the ALU result lower bits.

  always_comb begin
    // Truncate down to DMEM width
    dmem_addr  = alu_result[$clog2(DMEM_DEPTH)-1:0];
    dmem_wdata = rs2_data;
  end

  // Data memory 
  data_memory #(
      .DMEM_DEPTH(DMEM_DEPTH)
  ) u_dmem (
      .clk(clk),
      .we(mem_write),
      .addr(dmem_addr),
      .wdata(dmem_wdata),
      .rdata(dmem_rdata)
  );

  // Write-back selection: from ALU or from memory 
  always_comb begin
    if (mem_to_reg) write_back_data = dmem_rdata;
    else write_back_data = alu_result;
  end

  // Next PC (simple increment)
  always_comb begin
    pc_next = pc + 1;
  end

  // PC register (synchronous reset)
  always_ff @(posedge clk) begin
    if (reset) begin
      pc <= '0;
    end else begin
      pc <= pc_next;
    end
  end
endmodule





















