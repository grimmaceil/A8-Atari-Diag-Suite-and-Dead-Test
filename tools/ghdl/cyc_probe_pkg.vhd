---------------------------------------------------------------------------
-- cyc_probe_pkg.vhd: the cycle dump's own probe signals (the diag
-- project's cross-check of tools/sim.py --cycles against the
-- Atari800_Faults core in GHDL: tools/ghdl/cycledump.py). The sim-only
-- patched copies of address_decoder.vhdl and atari800core.vhd assign them
-- (cycledump.py's CYC_PATCHES); tb_cycledump reads them. They drive
-- nothing in the design.
--   cyc_s4_n, cyc_s5_n, cyc_cctl_n   the emulated cartridge's selects as
--       address_decoder decodes them for the access in hand
--       (emu_cart_s4_n, emu_cart_s5_n, emu_cart_cctl_n;
--       address_decoder.vhdl:1104-1107, :1282, :1372, :1400)
--   cyc_refresh   ANTIC_REFRESH_CYCLE (atari800core.vhd:461): ANTIC's
--       refresh cycle, in which nothing is fetched
--
-- For use with Mark Watson's Atari800 core ((c) 2013 mark watson), under
-- its terms: non-commercial use only. Mark Watson's notice: "I am happy
-- for anyone to use this for non-commercial use. If my vhdl files are used
-- commercially or otherwise sold, please contact me for explicit
-- permission at scrameta (gmail). This applies for source and binary form
-- and derived works."
---------------------------------------------------------------------------
library ieee;
use ieee.std_logic_1164.all;

package cyc_probe_pkg is
	signal cyc_s4_n, cyc_s5_n, cyc_cctl_n, cyc_refresh : std_logic;
end cyc_probe_pkg;
