MS42 0110C6 CUSTOM CAN 1.0
Standalone XDF for a matching full 512 KiB BIN (MS42 0110C6).
Do not use MS43 XDF, 0110CA or any other MS42 version.
Select XDF in TunerPro, apply patch once, save a copy and correct the checksums.
Do not force a patch if any old bytes do not match.
Bench tests required before use in a car. This is not a flasher.

CAN: standard 11-bit, 500 kbps, DLC 8, little endian, TX ONLY.
0x6A1 and 0x6A2 nominally 25 Hz each.
Same wire format and scaling as MS430069 CUSTOM CAN 1.5.3 Volty.
No RX, no STOP command, no control logic. Native busy/INIT/bus-off checks skip a scheduled frame without waiting.
DME1 hook cadence: program queues task 0x26 at 0x76D10; task dispatch pointer 0x5055A -> 0x13716.
Counter FB6B decrements and reloads 2; scheduler flag FD28.0 generated every 5 CC26 interrupts (CC26 increment 250, T8 prescaler 64).
From stock BTR 0x4900 and 500 kbps the inferred CPU clock is 16 MHz (CPS=0, 16 tq), hence nominal 10 ms DME1 period and 40 ms per added frame. Verify physically; documentation lists a 20 MHz CPU, and measured transmission frequency is authoritative.
Patch uses CAN message objects 8/9 and one data byte EFA7 in invalid object 10 as phase counter. No new persistent CPU RAM. Do not enable object 10; it remains invalid.
Runtime uses stack for register saves and call return. No wait loops.

FRAME 0x6A1 - Engine Data
B0 CUSTOM 1   AUX2 V     RAW * 5/255            FC9C (ADC10 >> 2)
B1 CUSTOM 9   TPS pct    RAW * 0.398406374502   FAB7 normalized from factory TPS percent scale
B2 CUSTOM 2   AUX1 V     RAW * 5/255            FC9E (ADC10 >> 2)
B3 CUSTOM 14  VBAT V     RAW * 26/255           C422 (stock DS2 battery voltage)
B4 CUSTOM 10  IAT degC   RAW * 0.747058824 - 48  C425
B5 CUSTOM 3   KR max deg RAW * 0.375            C464..C469, largest valid retard magnitude
B6 CUSTOM 4   IGA avg    RAW * 0.5 - 40         E53D..E542 (average 6 cylinders)
B7 CUSTOM 5   TI B1 ms   RAW * 0.1              E39E (native 0.004 ms/count, round(raw/25), saturated 255)
FRAME 0x6A2 - Fuel & VANOS
B0 CUSTOM 6   STFT B1 pct RAW * 0.390625 - 50    E341
B1 CUSTOM 7   STFT B2 pct RAW * 0.390625 - 50    E42B
B2 CUSTOM 11  VANOS IN   RAW * 0.375 + 60        D090
B3 CUSTOM 12  VANOS EX   RAW * -0.375 - 60       D1FE
B4-5 CUSTOM 8 Engine Load RAW * 0.021194781     FA26, unsigned 16-bit LE
B6-7 CUSTOM 13 IGA Load  RAW * 0.021194781      FA28, unsigned 16-bit LE
All other fields unsigned 8-bit. AUX quantization 5/255 V = 19.6 mV.
Verify physical rear-O2 channel assignment by applying a known voltage to each input separately. Do not repurpose an input actively used by the stock ECU diagnostic/emissions functions.

Verification:
15 patch records; apply/revert exact on official clean 0110C6 E46 B20/B25/B28, E39 B28, Z3 B28.
Complete code regions identical across these five files. Boot and calibration unchanged.
Compared all addresses against Community Patchlist v1.7.1: no byte-range overlap.
Applied DS2 Extended Log before and after Custom CAN: both orders byte-identical.
183 instructions assembled/disassembled round trip; zero mismatches.
Functional instruction-slice model: 20,000 payload tests, 864 status/phase tests, 65,536 arithmetic injection codes, 1,000 cadence steps. Healthy transmissions: 250 A and 250 B per 1,000 hook calls. Maximum 153 instructions executed in randomized model. Balanced stack and restored r4/r5/PSW. This model is not a full hardware emulator, does not emulate actual arbitration, ACK, interrupt timing, electrical behavior or CPU load.
Bench verify CAN ID/rate, no ACK and reconnect behavior, DS2 logging, battery, ADC voltage at 0/1/2.5/5 V, injection and loads against known diagnostic data. No guarantee of vehicle stability until hardware tests.

Sources: official firmware https://github.com/ms4x-net/ms42/tree/main/firmware
Community Patchlist reference https://github.com/sostisoft/ecu-definitions/tree/main/BMW/MS42_M52TU
Stock DS2 description https://github.com/ChrisHolmgaard/ALDLdroid
Extended Log packet mapping cross-check: Community Patchlist 1.7.1 and Luca-x64/E46-ESP32-Logger candidate ADX (not official ADX).
Injection 0.004 ms verified against stock ADX and MS42 v0.44 RomRaider minimum-injection map 0x487F2 (stock clamp on E39E).
Disassembler/assembler: https://github.com/therudywolf/MS4X (Apache-2.0).
