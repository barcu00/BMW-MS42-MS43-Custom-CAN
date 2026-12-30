# BMW MS42 / MS43 Custom CAN

**Bartzmod — additional CAN telemetry for Siemens BMW engine control units.**

Follow project updates on Instagram: [@bartz_mod](https://www.instagram.com/bartz_mod/).

Two additional CAN frames provide engine and tuning data for aftermarket displays and data loggers, including Hryder and D-Dash. Factory CAN traffic is retained. The patches are transmission-only (TX only): no CAN command reception, map switching or external engine control.

## Supported firmware

| ECU / firmware | Patch version | Test status | Files |
|---|---|---|---|
| MS43 / MS430069 (stock) | 1.5.3 | **TESTED** | [XDF and Hryder profile](MS43_0069/) |
| MS43 / MS43X001 (MS4X Custom Firmware) | 1.5.3 | **UNTESTED** | [XDF and Hryder profiles](MS43X001/) |
| MS43 / MS43X002 (MS4X Custom Firmware) | 1.5.3 | **UNTESTED** | [XDF and Hryder profiles](MS43X002/) |
| MS42 / 0110C6 | 1.0 | **UNTESTED** | [XDF and Hryder profile](MS42_0110C6/) |

TESTED means vehicle operation of the MS430069 Custom CAN implementation has been reported by the project owner. It does not certify every calibration or hardware configuration. UNTESTED means not yet verified on physical ECU hardware; static checks and software models have been performed.

## CAN settings

- Classical CAN, standard 11-bit identifiers
- Bit rate: 500 kbit/s
- IDs: `0x6A1` and `0x6A2`
- DLC: 8 bytes per frame
- Nominal transmission rate: 25 Hz per ID (40 ms interval); verify actual timing on hardware, especially MS42, MS43X001 and MS43X002.
- Byte order: little endian for 16-bit fields
- All raw fields are unsigned. Apply the multiplier and offset after decoding.
- No multiplexing, no prefix, no additional RX messages required for the application. Normal CAN hardware acknowledgement still applies.

## CAN frame 0x6A1 — Engine Data

| Byte | Hryder slot | Signal | Unit | Decoding (raw = x) |
|---|---|---|---|---|
| B0 | CUSTOM 1 | AUX2 | V | x × 5 / 255 |
| B1 | CUSTOM 9 | Throttle position (TPS) | % | x × 100 / 251 |
| B2 | CUSTOM 2 | AUX1 | V | x × 5 / 255 |
| B3 | CUSTOM 14 | ECU supply voltage (VBAT) | V | x × 26 / 255 |
| B4 | CUSTOM 10 | Intake air temperature (IAT) | °C | x × 0.747058824 − 48 |
| B5 | CUSTOM 3 | Maximum knock retard (all six cylinders) | ° | x × 0.375 |
| B6 | CUSTOM 4 | Average ignition angle (six cylinders) | ° | x × 0.5 − 40 |
| B7 | CUSTOM 5 | Injection time, bank 1 | ms | x × 0.1 |

Every field in this frame uses one unsigned byte. Knock retard is a positive magnitude; it is not a cylinder-specific value or a knock flag.

**MS43X001 / MS43X002 NativeFlex exception:** B0 contains the native MS4X flex fuel blend percentage (`ov_ff`), not AUX2 voltage. Use x × 100 / 255 and the corresponding NativeFlex JSON. Select the AUX2 XDF instead if both analog inputs must be available as 0–5 V.

## CAN frame 0x6A2 — Fuel & VANOS

| Byte | Hryder slot | Signal | Unit | Decoding (raw = x) |
|---|---|---|---|---|
| B0 | CUSTOM 6 | Short-term fuel trim, bank 1 (STFT) | % | x × 0.390625 − 50 |
| B1 | CUSTOM 7 | Short-term fuel trim, bank 2 (STFT) | % | x × 0.390625 − 50 |
| B2 | CUSTOM 11 | Intake VANOS angle | ° | x × 0.375 + 60 |
| B3 | CUSTOM 12 | Exhaust VANOS angle | ° | x × (−0.375) − 60 |
| B4–B5 | CUSTOM 8 | Engine/fueling load (MAF TI/MES) | mg/stroke | x × K |
| B6–B7 | CUSTOM 13 | Ignition load (MAF IGA) | mg/stroke | x × K |

B0–B3 are unsigned 8-bit values; B4–B5 and B6–B7 are unsigned 16-bit little-endian values.

```text
Engine load raw   = B4 + 256 × B5
Ignition load raw = B6 + 256 × B7
```

| Firmware | Load multiplier K |
|---|---:|
| MS430069 | 0.021194781 |
| MS42 0110C6 | 0.021194781 |
| MS43X001 (both variants) | 0.04239 |
| MS43X002 (both variants) | 0.04239 |

Always use the JSON matching the installed firmware. MS43X001 and MS43X002 use a different load scale. These are ECU internal load values, not independent per-cylinder airflow measurements.

## Analog inputs and supply voltage

AUX1 and AUX2 are sent as raw 8-bit voltage data. Sensor calibration is left to the receiving display/logger, so the same patch can be used with different wideband AFR controllers, ethanol converters or other compatible 0–5 V sensors.

```text
AUX ADC raw (10 bit) = ADC & 0x03FF
CAN raw              = ADC raw >> 2
AUX voltage [V]      = CAN raw × 0.0196078431372549
VBAT [V]             = CAN raw × 0.10196078431372549
```

| Signal | Wire range | Wire resolution | Hryder Mult | Hryder Add |
|---|---|---|---:|---:|
| AUX1 / AUX2 | 0–5 V | approx. 19.6 mV | 0.0196078431372549 | 0 |
| ECU VBAT | 0–26 V | approx. 102 mV | 0.10196078431372549 | 0 |

Example: a raw AUX byte of 128 corresponds to approximately 2.51 V; a raw VBAT byte of 141 corresponds to approximately 14.38 V. The ranges above describe the CAN encoding, not permissible ECU supply/input limits.

For a linear sensor calibrated at two voltages:

```text
Physical value = Y1 + (V - V1) × (Y2 - Y1) / (V2 - V1)
```

Use the specific sensor/controller calibration. Do not apply a second raw-to-volts conversion if the display already provides volts. Verify the physical AUX1/AUX2 input assignment with known voltages and do not repurpose an input actively used by the ECU. No universal AFR or ethanol calibration is assumed by the voltage profiles.

## Downloads and installation

Choose the correct firmware directory and **one** installation XDF:

- [MS430069 — Custom CAN 1.5.3](MS43_0069/MS430069_CUSTOM_CAN_1.5.3_INSTALL.xdf) · [Hryder voltage JSON](MS43_0069/Hryder_MS43_153_Volty.json)
- [MS43X001 — AUX2 voltage variant](MS43X001/Bartzmod_MS43X001_CUSTOM_CAN_1.5.3_AUX2.xdf) · [Hryder voltage JSON](MS43X001/Hryder_MS43X001_AUX2_Volty.json)
- [MS43X001 — NativeFlex variant](MS43X001/Bartzmod_MS43X001_CUSTOM_CAN_1.5.3_NativeFlex.xdf) · [Hryder NativeFlex JSON](MS43X001/Hryder_MS43X001_NativeFlex_Volty.json)
- [MS43X002 — AUX2 voltage variant](MS43X002/Bartzmod_MS43X002_CUSTOM_CAN_1.5.3_AUX2.xdf) · [Hryder voltage JSON](MS43X002/Hryder_MS43X002_AUX2_Volty.json)
- [MS43X002 — NativeFlex variant](MS43X002/Bartzmod_MS43X002_CUSTOM_CAN_1.5.3_NativeFlex.xdf) · [Hryder NativeFlex JSON](MS43X002/Hryder_MS43X002_NativeFlex_Volty.json)
- [MS42 0110C6 — Custom CAN 1.0](MS42_0110C6/MS42_0110C6_CUSTOM_CAN_1.0_INSTALL.xdf) · [Hryder voltage JSON](MS42_0110C6/Hryder_MS42_0110C6_Custom_CAN_Volty.json)

1. Read and keep a complete 512 KiB ECU backup.
2. Open a copy of the matching full BIN and installation XDF in TunerPro.
3. Apply the Custom CAN patch once. If any expected original bytes differ, stop; do not force the patch or combine it with an older Custom CAN version.
4. Save the modified BIN and correct its checksums with a suitable tool before flashing.
5. Import the corresponding JSON in the Hryder Custom ECU configuration, or configure the same IDs and equations manually in another CAN display/logger.
6. Verify transmission rate, bus errors and normal ECU operation on a bench, then compare decoded data with diagnostic values before relying on them.

The XDF files are patch definitions, not flashers or complete firmware images. Existing calibrations are not intentionally overwritten. Compatibility with every third-party patch or vehicle is not guaranteed. Verify that CAN IDs 0x6A1/0x6A2 and the required ECU message objects are not already used by another modification.

## Test notes

- **MS430069:** vehicle operation reported by the project owner. Confirm the installed version and decoded signals in each setup.
- **MS43X001:** both variants statically applied and reverted on all five official X001 full BINs (E39 B30 EU4 and E46 B22/B25/B30 EU4, E46 B30 US). All 18 original patch ranges and relevant native logger RAM operands verified against X002. ADC/VBAT and scheduler instruction models checked; physical ECU tests pending. See [MS43X001 technical notes](MS43X001/MS43X001_CUSTOM_CAN_README.txt).
- **MS43X002:** static apply/revert verified on clean B22/B25/B30 references; changed ADC/VBAT encoding and scheduler behavior modeled. NativeFlex and AUX2 are alternative installations, never apply both.
- **MS42 0110C6:** static apply/revert verified on five clean firmware references (E46 B20/B25/B28, E39 B28, Z3 B28); Community Patchlist v1.7.1 address ranges checked with no overlaps, Extended Log patch order checked. TX instruction-slice model executed payload and status cases; this is not full CPU/CAN emulation or hardware validation. See [MS42 technical notes](MS42_0110C6/MS42_0110C6_CUSTOM_CAN_README.txt).
- None of the UNTESTED ports has a measured hardware CPU-load, bus-off recovery or long-term stability result.

## References

- [MS4X — MS42 firmware](https://github.com/ms4x-net/ms42)
- [MS4X Custom Firmware — MS43X001 / MS43X002](https://github.com/ms4x-net/MS43X-Custom-Firmware)
- [MS42 Community Patchlist references](https://github.com/sostisoft/ecu-definitions/tree/main/BMW/MS42_M52TU)
- [C166 assembler/disassembler used for MS42](https://github.com/therudywolf/MS4X)

Independent Bartzmod project; not an official BMW, Siemens, MS4X or Hryder release.
