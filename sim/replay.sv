module testbench;
    logic clk=0, reset=1, ready=0;
    logic [3:0] request=0;
    wire fixed_valid, fair_valid;
    wire [1:0] fixed_lane, fair_lane;
    integer beats, cycle, mode, policy, seed;
    logic [31:0] state;
    integer lane;
    logic valid;
    arbiter #(.ROUND_ROBIN(0)) fixed_dut(clk,reset,ready,request,fixed_valid,fixed_lane);
    arbiter #(.ROUND_ROBIN(1)) fair_dut(clk,reset,ready,request,fair_valid,fair_lane);

    initial begin
        if (!$value$plusargs("mode=%d",mode) ||
            !$value$plusargs("policy=%d",policy) ||
            !$value$plusargs("beats=%d",beats) ||
            !$value$plusargs("seed=%d",seed)) $fatal(1,"Missing replay controls.");
        state=seed;
        #2 clk=1;
        #2 clk=0;
        reset=0;
        for (cycle=0; cycle<beats; cycle=cycle+1) begin
            state=state ^ (state << 13);
            state=state ^ (state >> 17);
            state=state ^ (state << 5);
            ready=(cycle%5>1);
            // Producers keep asserted requests until the selected output is accepted.
            request=request | (mode==0 ? 4'hF : state[3:0]);
            #1;
            valid=policy ? fair_valid : fixed_valid;
            lane=policy ? fair_lane : fixed_lane;
            $display("%0d,%0d,%0d,%0d,%0d",cycle,request,ready,valid,lane);
            #1 clk=1;
            #1 clk=0;
            if (valid && ready) request[lane]=0;
        end
        $finish(0);
    end
endmodule
