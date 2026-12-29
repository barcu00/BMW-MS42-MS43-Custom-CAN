BARTZMOD CUSTOM CAN 1.5.3 FOR CLEAN MS43X002
Official program from https://github.com/ms4x-net/MS43X-Custom-Firmware/tree/main/MS43X002
Choose ONE installation XDF and matching Hryder JSON; both XDFs are alternatives, not sequential updates.
NativeFlex: B0 is MS4X ov_ff (0x91B9), flex fuel blending percentage; it depends on configured flex calibration and sensor. This is not a raw AUX2 voltage.
AUX2: B0 is the same physical AUX2 ADC as MS430069 1.5.3, for an external 0-5V ethanol converter.
STAG profile: AUX1 AFR = raw * 8.82/255 + 10.29 (existing STAG gasoline AFR calibration).
Volty profile: AUX1 voltage = raw * 5/255. AUX2 mode Volty: B0 raw * 5/255. NativeFlex Volty: B0 remains blend percent.
NativeFlex uses the MS4X EGT pre-cat bank 1 sensor input configured in MS43X, not rear O2 AUX2.
AUX1/2 follow earlier Bartzmod channel naming; AUX1=E52E=downstream B1, AUX2=E52C=downstream B2. Ensure chosen inputs are safe for existing ECU functions.
Both use ID 0x6A1 and 0x6A2, standard 11-bit, DLC 8, little endian, nominal 25 Hz each (100 Hz original hook assumed).
No map switch, RX or control logic. CAN MO 8/9 send; the invalid MO10 reserves one data byte for scheduler counter at EFA7, avoiding the shared FDFB/FDFA word in ECU RAM. MO10 remains invalid, never transmits. No new CPU RAM allocation.
Do not enable MO10 or install a second CAN modification that uses it.
0x6A1
B0 CUSTOM 1   NativeFlex 0.3921568627451*raw pct; AUX2 0.4901960784314*raw-12.5 pct or 5/255 V
B1 CUSTOM 9   TPS pct, 0.398406374502*raw
B2 CUSTOM 2   AUX1 AFR (STAG) or V
B3 CUSTOM 14  VBAT 26/255 V per count (FBD5)
B4 CUSTOM 10  IAT 0.747058824*raw-48 degC
B5 CUSTOM 3   Max knock retard magnitude 0.375 deg per count
B6 CUSTOM 4   Average of six ignition angles 0.5*raw-40 deg
B7 CUSTOM 5   Bank 1 injection time 0.1*raw ms
0x6A2
B0 CUSTOM 6   STFT B1 0.390625*raw-50 pct
B1 CUSTOM 7   STFT B2 0.390625*raw-50 pct
B2 CUSTOM 11  VANOS IN 0.375*raw+60 deg
B3 CUSTOM 12  VANOS EX -0.375*raw-60 deg
B4-5 CUSTOM 8 Engine Load MAF (E330, MAFMES) unsigned LE *0.04239 mg/stk
B6-7 CUSTOM 13 Ignition load (E32C, MAFIGA) unsigned LE *0.04239 mg/stk
IMPORTANT: Official X002 ADX uses 0.04239 mg/stk per count for both load fields, twice the previous stock profile factor. Old JSON is NOT correct for these fields.
Save full 512 KiB backup. Apply one XDF to official clean MS43X002 only, without forcing any mismatched entry. Correct checksum with supported tool before flash. Preserve boot/UIF/calibration outside patch.
Static checks on official B22/B25/B30: all 18 original patch regions match, code region is identical, apply/revert exact, no change to boot or calibration. Changed ADC/VBAT instruction slice exhaustively modeled, scheduler logic modeled. Not a complete C167/CAN simulation, not hardware-tested. Bench verify bus error/no ACK behavior, CPU load, CAN rate, diagnostics and compare all channels against DS2 before vehicle use.
B22 SHA256 f9dc2b4d533339fc176ac1e644ad77bf45177fdd9455e30a8909857a0063334d
B25 SHA256 ed262785d7896c4f3dbd9efca8180ee2736b06978d7a85dd24582f578a55d8da
x002 SHA256 226e268150d3956c3fca76a1779067d51050f1b2281df7a7892e0f3abcb5abb5
