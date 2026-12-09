module arbiter #(parameter ROUND_ROBIN=1) (
    input logic clk, reset, ready,
    input logic [3:0] request,
    output logic valid,
    output logic [1:0] lane
);
    logic [1:0] turn, reserved;
    logic stalled;
    integer offset;
    logic [1:0] candidate;

    always @* begin
        valid = stalled;
        lane = reserved;
        candidate = 0;
        if (!stalled) begin
            for (offset=0; offset<4; offset=offset+1) begin
                candidate = (ROUND_ROBIN ? turn : 2'd0) + offset;
                if (!valid && request[candidate]) begin
                    valid = 1;
                    lane = candidate;
                end
            end
        end
    end

    always_ff @(posedge clk) begin
        if (reset) begin
            turn <= 0;
            reserved <= 0;
            stalled <= 0;
        end else if (valid && ready) begin
            turn <= lane + 2'd1;
            stalled <= 0;
        end else if (valid && !ready) begin
            reserved <= lane;
            stalled <= 1;
        end
    end
endmodule
