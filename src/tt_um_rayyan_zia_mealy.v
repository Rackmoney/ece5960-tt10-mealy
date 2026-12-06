`default_nettype none
module tt_um_rayyan_zia_mealy (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);
    localparam [2:0] A = 3'b000, B = 3'b001, C = 3'b011,
                     D = 3'b010, E = 3'b100;

    wire x1 = ui_in[0];
    reg [2:0] state, next_state;

    always @* begin
        case (state)
            A: next_state = x1 ? D : B;
            B: next_state = x1 ? E : C;
            D: next_state = x1 ? C : E;
            default: next_state = A;  // C, E, and unused state codes
        endcase
    end

    always @(posedge clk) begin
        state <= rst_n ? next_state : A;
    end

    // Lab 5 gates the Mealy output with the high phase of clk.
    wire z1 = clk & ((state[2] & ~x1) | (state[1] & state[0] & x1));

    assign uo_out = {4'b0, z1, state};
    assign uio_out = 8'b0;
    assign uio_oe = 8'b0;

    wire _unused = &{1'b0, ui_in[7:1], uio_in, ena};
endmodule
`default_nettype wire
