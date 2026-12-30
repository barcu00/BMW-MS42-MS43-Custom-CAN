BARTZMOD CUSTOM CAN 1.5.3 FOR CLEAN MS43X001 - UNTESTED
Official reference: https://github.com/ms4x-net/MS43X-Custom-Firmware/tree/main/MS43X001

Choose exactly ONE installation XDF and the matching Hryder JSON.
AUX2: both AUX1 and AUX2 are raw 0-5 V inputs.
NativeFlex: B0 is native MS4X ov_ff (0x91B9), flex fuel blend percentage,
not AUX2 voltage. AUX1 remains 0-5 V in both variants.
AUX1 = E52E (downstream B1); AUX2 = E52C (downstream B2).
Check physical input assignment and existing ECU functions before repurposing.

CAN: standard 11-bit, 500 kbit/s, DLC 8, little endian, nominal 25 Hz per ID.
TX-only, no RX, no START/STOP command, no map switching or engine control.
The patch preserves the original displaced instruction and uses existing
CAN initialization and cyclic CAN hooks. No new persistent CPU RAM.
Message objects 8 and 9 transmit; inactive object 10 data byte EFA7 holds
the modulo-4 phase counter. Object 10 remains invalid. Do not enable it or
combine with another CAN patch that uses these message objects.
Actual timing, bus-off behavior and ECU stability require hardware testing.

Frame 0x6A1 - Engine Data (unsigned 8-bit fields)
B0 CUSTOM 1   AUX2 V: raw * 5/255; NativeFlex: raw * 100/255 pct
B1 CUSTOM 9   TPS pct: raw * 100/251
B2 CUSTOM 2   AUX1 V: raw * 5/255
B3 CUSTOM 14  VBAT V: raw * 26/255
B4 CUSTOM 10  IAT degC: raw * 0.747058824 - 48
B5 CUSTOM 3   Maximum knock retard deg: raw * 0.375
B6 CUSTOM 4   Average ignition angle deg: raw * 0.5 - 40
B7 CUSTOM 5   Bank 1 injection time ms: raw * 0.1

Frame 0x6A2 - Fuel & VANOS
B0 CUSTOM 6   STFT Bank 1 pct: raw * 0.390625 - 50
B1 CUSTOM 7   STFT Bank 2 pct: raw * 0.390625 - 50
B2 CUSTOM 11  VANOS IN deg: raw * 0.375 + 60
B3 CUSTOM 12  VANOS EX deg: raw * -0.375 - 60
B4-5 CUSTOM 8 Engine Load MAF (E330): uint16 LE * 0.04239 mg/stroke
B6-7 CUSTOM 13 Ignition Load (E32C): uint16 LE * 0.04239 mg/stroke

AUX wire resolution is 5/255 V (~19.6 mV). VBAT resolution is 26/255 V.
These are encoding ranges, not permitted electrical limits.
NativeFlex is a blending factor, not necessarily direct measured ethanol.
The X001 ADX confirms the same load scaling as X002, not stock MS430069.

Verified full BIN file offsets:
CAN init hook 0x543C6 -> 0x4F000
DME1 hook 0x55520 -> 0x4F060
CAN object 8 configuration 0x6C504
CAN object 9 configuration 0x6C514
Native logger evidence: 0x44882 VBAT FBD5; 0x4489A flex 91B9;
0x448A2 AUX1 E52E; 0x448AC AUX2 E52C; 0x44792 measured load E330;
0x4477A ignition load E32C.

Installation:
Use a matching full 512 KiB MS43X001 BIN from the official release.
Inspect the firmware identifier (43X001); XDF original-byte matching alone
cannot distinguish X001 and X002 because all 18 patch records are identical.
Do not force mismatched original bytes; do not install both variants.
Save a backup and correct checksums before any flash. Test on a bench.
No full firmware or checksums are distributed here.

Static verification:
Both XDFs have the same 18 address, original-byte and replacement-byte records
as their respective X002 variants; only definition metadata differs.
All 18 original regions matched on all five official X001 references:
E39 B30 EU4, E46 B22 EU4, E46 B25 EU4, E46 B30 EU4 and E46 B30 US.
Apply/revert is exact; boot and calibration unchanged. MO10 remains invalid.
The relevant X001 native logger RAM operands and ADX formulas were checked
against the X002 mapping. Instruction listings round-trip without mismatches.
ADC/VBAT slice model: 262144 combinations per variant; modulo-4 scheduler
model: 250 requests per frame in 1000 healthy hook calls.
Not a complete C167/CAN simulation, not hardware-tested.

Official reference SHA256:
Siemens_MS43_MS43X001_E39_M54B30_EU4_LHD.bin 38d50d347b33913c3911e03795445a69fd157392df3733564254cba92a585355
Siemens_MS43_MS43X001_E46_M54B22_EU4_LHD.bin f240eb62121d36c077e3669c3e543cc92637d0c6379b49f6bb765753a143129f
Siemens_MS43_MS43X001_E46_M54B25_EU4_LHD.bin 3376ea2430a84a772b51bf2a1f2395520bbf467ed6ed0e364c71b168bfd762b3
Siemens_MS43_MS43X001_E46_M54B30_EU4_LHD.bin 143beb46703dce2b6bac46804b8e1f4674b2692083ac07fc248a16f58ab205d9
Siemens_MS43_MS43X001_E46_M54B30_US.bin af72ccb97af36e9d21c485e4e8531add045f0cfb5949546d971e9c680780e39f
