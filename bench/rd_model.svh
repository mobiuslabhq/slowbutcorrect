// upstream requester + downstream memory model for the AXI read subset
  reg clk = 0, rst_n = 0;
  reg s_arvalid = 0, m_arready = 1, s_rready = 1, m_rvalid = 0, m_rlast = 0;
  reg [3:0] s_arid = 0, m_rid = 0; reg [7:0] s_arlen = 0; reg [31:0] s_araddr = 0;
  wire s_arready, s_rvalid, s_rlast, m_arvalid, m_rready; wire [31:0] s_rdata, m_araddr; wire [3:0] s_rid, m_arid; wire [7:0] m_arlen;
  dut u(.*, .m_rdata(32'h0));
  always #5 clk = ~clk;
  reg used [0:63]; reg [3:0] qid [0:63]; integer beats [0:63], seq [0:63];
  integer pending = 0, nseq = 0, cur = -1, bad = 0, f, j;
  reg ar_done = 0, r_taken = 0;
  always @(posedge clk) if (rst_n) begin
    if (m_arvalid && m_arready) begin
      f = -1; for (j = 63; j >= 0; j = j - 1) if (!used[j]) f = j;
      if (f >= 0) begin used[f] = 1; qid[f] = m_arid; beats[f] = m_arlen; seq[f] = nseq; nseq = nseq + 1; pending = pending + 1; end
    end
    if (s_arvalid && s_arready) ar_done = 1;
    if (m_rvalid && m_rready) begin
      r_taken = 1;
      if (beats[cur] == 0) begin used[cur] = 0; pending = pending - 1; end else beats[cur] = beats[cur] - 1;
    end
  end
  // one negedge of stimulus; want/answer/ready are percentages
  task step(input integer want, input integer answer, input integer ready, input integer ids, input integer maxlen);
    integer a, b, pick, ok;
    begin
      @(negedge clk);
      if (!s_arvalid || ar_done) begin
        ar_done = 0; s_arvalid = ($urandom % 100) < want && pending < 40;
        s_arid = $urandom % ids; s_arlen = $urandom % maxlen;
      end
      if (r_taken) begin m_rvalid = 0; r_taken = 0; end
      if (!m_rvalid && pending > 0 && ($urandom % 100) < answer) begin
        pick = -1;
        for (a = 0; a < 40; a = a + 1) begin
          b = $urandom % 64;
          if (pick < 0 && used[b]) begin
            ok = 1; for (j = 0; j < 64; j = j + 1) if (used[j] && qid[j] == qid[b] && seq[j] < seq[b]) ok = 0;
            if (ok) pick = b;
          end
        end
        if (pick < 0) for (b = 0; b < 64; b = b + 1) if (used[b]) begin
          ok = 1; for (j = 0; j < 64; j = j + 1) if (used[j] && qid[j] == qid[b] && seq[j] < seq[b]) ok = 0;
          if (ok && pick < 0) pick = b;
        end
        cur = pick; m_rvalid = 1; m_rid = qid[pick]; m_rlast = beats[pick] == 0;
      end
      s_rready = ($urandom % 100) < ready;
    end
  endtask
  task reset_all;
    integer a;
    begin
      @(negedge clk); rst_n = 0; s_arvalid = 0; m_rvalid = 0; s_rready = 1; ar_done = 0; r_taken = 0; pending = 0;
      for (a = 0; a < 64; a = a + 1) used[a] = 0;
      repeat (3) @(negedge clk); rst_n = 1;
    end
  endtask
  task run_random(input integer n); integer c; begin for (c = 0; c < n; c = c + 1) step(70, 70, 75, 4, 4); end endtask
  task fill(input integer n, input integer ids);
    integer c; begin for (c = 0; c < 40 && pending < n; c = c + 1) step(100, 0, 100, ids, 2); end
  endtask
  task drain; integer c; begin for (c = 0; c < 600 && (pending > 0 || s_arvalid || c < 12); c = c + 1) step(0, 100, 100, 1, 1); end endtask
  task probe;
    integer c; begin
      for (c = 0; c < 30; c = c + 1) step(100, 0, 100, 4, 1);
      if (pending < 4) bad = 1;
      drain;
    end
  endtask
