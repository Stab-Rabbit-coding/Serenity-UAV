#!/usr/bin/env python3
"""Parts, nets and trial placement of WING-GW-1, the narrow nacelle angle gateway.

Shared by gen_wing_gw_sch.py (schematic) and gen_wing_gw_pcb.py (placement trial).
One channel of CAN-PERIPH-GW-1 with the 2026-12-28 CAN supply fix (GW-CAN-5V), plus
the 10 nF capacitors and ferrite beads TI recommends (isow1412.pdf section 12.1;
isow1044.pdf pin table: VISOOUT-VISOIN and GND2-GISOIN "shorted directly on PCB, or
connected through a ferrite bead", VSIN shorted directly to VISOOUT).

Placement frame: x along the span from the inboard end, y up from the lower edge, mm.
"""

R0402 = "Resistor_SMD:R_0402_1005Metric"
C0402 = "Capacitor_SMD:C_0402_1005Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
L0402 = "Inductor_SMD:L_0402_1005Metric"
RHB = "Package_DFN_QFN:Texas_RHB0032E_VQFN-32-1EP_5x5mm_P0.5mm_EP3.45x3.45mm"
UQFN = "Package_DFN_QFN:QFN-32-1EP_5x5mm_P0.5mm_EP3.6x3.6mm"
SOIC = "WING-GW:SOIC-20W_TI_DFM0020A"
BEAD = "BLM15EX331SN1"

GC, GCO, VC, VCO = "ISO_GND_CAN", "ISO_GND_CAN_OUT", "ISO_5V_CAN", "ISO_5V_CAN_OUT"
GR, GRO, VR, VRO = "ISO_GND_485", "ISO_GND_485_OUT", "ISO_3V3_485", "ISO_3V3_485_OUT"

# ref: (symbol, value, footprint, {pin: net}, (x, y, degrees, side), do-not-populate)
PARTS = {
    "U1": ("MSPM0G3518_Q1_RHB", "TI M0G3518QRHBRQ1", RHB, {
        "3": "NRST", "4": "+3V3", "5": "GND", "33": "GND", "32": "VCORE",
        "6": "TPM_CS", "7": "TPM_PIRQ", "8": "TPM_MISO", "9": "TPM_MOSI",
        "10": "TPM_SCK", "11": "TPM_RST", "12": "RS485_TX", "13": "RS485_RX",
        "16": "CANFD_TX", "17": "CANFD_RX", "18": "ENC_ERROR", "19": "ENC_CS",
        "20": "ENC_MISO", "21": "ENC_SCK", "22": "ENC_MOSI", "23": "SWDIO",
        "24": "SWCLK", "25": "RS485_DE", "26": "RS485_FLT_N", "27": "CANFD_FLT_N",
    }, (31.6, 5.7, 0, "F"), False),
    "U2": ("SLB9672_TPM", "Infineon SLB 9672AU2.0", UQFN, {
        **dict.fromkeys(("1", "8", "14", "22"), "+3V3"),
        **dict.fromkeys(("2", "9", "16", "23", "32", "33"), "GND"),
        "17": "TPM_RST", "18": "TPM_PIRQ", "19": "TPM_SCK", "20": "TPM_CS",
        "21": "TPM_MOSI", "24": "TPM_MISO",
    }, (40.7, 5.7, 0, "F"), False),
    "U3": ("Observer_ISOW1044BDFMR", "TI ISOW1044BDFMR", SOIC, {
        "1": "+3V3", "3": "CANFD_TX", "4": "GND", "5": "CANFD_RX", "6": "GND",
        "8": "CANFD_FLT_N", "9": "+5V", "10": "GND", "11": GCO, "12": VCO,
        "13": VCO, "15": GC, "16": GC, "17": GC, "18": "CANL", "19": "CANH",
        "20": VC,
    }, (6.95, 6.25, 90, "F"), False),
    "U4": ("GW_ISOW1412", "TI ISOW1412", SOIC, {
        "1": "+3V3", "2": "RS485_TX", "3": "RS485_DE", "4": "RS485_RX",
        "5": "RS485_DE", "6": "GND", "8": "RS485_FLT_N", "9": "+3V3", "10": "GND",
        "11": GRO, "12": VRO, "13": GRO, "15": GR, "16": VR, "17": "RS485_A",
        "20": "RS485_A", "18": "RS485_B", "19": "RS485_B",
    }, (20.45, 6.25, 90, "F"), False),
    # Regulator, opposite the TPM
    "U5": ("SecureControllers:TLV62569PDRL", "TLV62569PDRLR", "Package_TO_SOT_SMD:SOT-563", {
        "1": "FB", "2": "GND", "3": "+5V", "4": "SW", "5": "+5V",
    }, (32.6, 2.2, 0, "B"), False),
    "L1": ("L_Generic", "2.2uH", "Inductor_SMD:L_Taiyo-Yuden_NR-20xx",
           {"1": "SW", "2": "+3V3"}, (36.0, 2.4, 0, "B"), False),
    "C1": ("C_Generic", "10uF", C0805, {"1": "+5V", "2": "GND"}, (29.6, 2.4, 90, "B"), False),
    "C2": ("C_Generic", "22uF", C0805, {"1": "+3V3", "2": "GND"}, (39.0, 2.4, 90, "B"), False),
    "R1": ("R_Generic", "453k 1%", R0402, {"1": "+3V3", "2": "FB"}, (32.6, 4.2, 0, "B"), False),
    "R2": ("R_Generic", "100k 1%", R0402, {"1": "FB", "2": "GND"}, (32.6, 5.4, 0, "B"), False),
    # Processor and TPM support
    "R3": ("R_Generic", "10k", R0402, {"1": "+3V3", "2": "NRST"}, (28.0, 2.6, 90, "F"), False),
    "R4": ("R_Generic", "10k", R0402, {"1": "+3V3", "2": "TPM_RST"}, (36.15, 7.6, 90, "F"), False),
    "C3": ("C_Generic", "100nF", C0402, {"1": "+3V3", "2": "GND"}, (28.0, 4.6, 90, "F"), False),
    "C4": ("C_Generic", "10uF", C0805, {"1": "+3V3", "2": "GND"}, (31.6, 8.7, 0, "B"), False),
    "C5": ("C_Generic", "1uF", C0402, {"1": "VCORE", "2": "GND"}, (31.6, 9.7, 0, "F"), False),
    "C6": ("C_Generic", "100nF", C0402, {"1": "+3V3", "2": "GND"}, (36.15, 4.6, 90, "F"), False),
    "C7": ("C_Generic", "1uF", C0402, {"1": "+3V3", "2": "GND"}, (45.2, 5.7, 90, "F"), False),
    # CAN-FD transceiver: logic side along the lower edge, bus side along the upper
    "C8": ("C_Generic", "100nF", C0402, {"1": "+3V3", "2": "GND"}, (4.8, 1.6, 90, "B"), False),
    "C9": ("C_Generic", "10nF", C0402, {"1": "+5V", "2": "GND"}, (12.0, 1.6, 0, "B"), False),
    "C10": ("C_Generic", "10uF", C0805, {"1": "+5V", "2": "GND"}, (9.6, 2.2, 90, "B"), False),
    "C11": ("C_Generic", "10nF", C0402, {"1": VCO, "2": GCO}, (12.0, 11.4, 0, "B"), False),
    "C12": ("C_Generic", "10uF", C0805, {"1": VCO, "2": GCO}, (9.6, 10.2, 90, "B"), False),
    "C13": ("C_Generic", "100nF", C0402, {"1": VC, "2": GC}, (7.0, 11.0, 90, "B"), False),
    "FB1": ("L_Generic", BEAD, L0402, {"1": VCO, "2": VC}, (12.0, 10.2, 0, "B"), False),
    "FB2": ("L_Generic", BEAD, L0402, {"1": GCO, "2": GC}, (12.0, 9.0, 0, "B"), False),
    "R5": ("R_Generic", "120R (end of bus only)", R0402, {"1": "CANH", "2": "CANL"},
           (5.8, 11.0, 90, "B"), True),
    # RS-485 transceiver
    "C14": ("C_Generic", "100nF", C0402, {"1": "+3V3", "2": "GND"}, (15.0, 1.6, 90, "B"), False),
    "C15": ("C_Generic", "10nF", C0402, {"1": "+3V3", "2": "GND"}, (25.5, 1.6, 0, "B"), False),
    "C16": ("C_Generic", "10uF", C0805, {"1": "+3V3", "2": "GND"}, (23.1, 2.2, 90, "B"), False),
    "C17": ("C_Generic", "10nF", C0402, {"1": VRO, "2": GRO}, (25.5, 11.4, 0, "B"), False),
    "C18": ("C_Generic", "10uF", C0805, {"1": VRO, "2": GRO}, (23.1, 10.2, 90, "B"), False),
    "C19": ("C_Generic", "100nF", C0402, {"1": VR, "2": GR}, (20.5, 11.0, 90, "B"), False),
    "FB3": ("L_Generic", BEAD, L0402, {"1": VRO, "2": VR}, (25.5, 10.2, 0, "B"), False),
    "FB4": ("L_Generic", BEAD, L0402, {"1": GRO, "2": GR}, (25.5, 9.0, 0, "B"), False),
    "R6": ("R_Generic", "120R (end of bus only)", R0402, {"1": "RS485_A", "2": "RS485_B"},
           (19.3, 11.0, 90, "B"), True),
    # Soldered wires.  One three-wire drop per bus; the trunk stays at the root disconnect.
    "J1": ("Conn_JST_GH_02P", "Power: +5V/GND", "WING-GW:WirePads_1x02_P1.5mm",
           {"1": "+5V", "2": "GND"}, (2.0, 1.7, 0, "B"), False),
    "J2": ("Conn_JST_GH_03P", "CAN-FD: H/L/iso GND", "WING-GW:WirePads_1x03_P1.5mm",
           {"1": "CANH", "2": "CANL", "3": GC}, (2.6, 10.6, 0, "B"), False),
    "J3": ("Conn_JST_GH_03P", "RS-485: A/B/iso GND", "WING-GW:WirePads_1x03_P1.5mm",
           {"1": "RS485_A", "2": "RS485_B", "3": GR}, (16.1, 10.6, 0, "B"), False),
    "J4": ("Pigtail_7W_DirectSolder", "Encoder, wire for wire to ENC-NACELLE-1 P1",
           "WING-GW:WirePads_1x07_P1.5mm",
           {"1": "GND", "2": "ENC_CS", "3": "ENC_SCK", "4": "ENC_MOSI", "5": "ENC_MISO",
            "6": "+3V3", "7": "ENC_ERROR"}, (53.4, 5.7, 90, "B"), False),
    "J5": ("Conn_JST_GH_04P", "SWD: DIO/CLK/NRST/GND", "WING-GW:WirePads_1x04_P1.5mm",
           {"1": "SWDIO", "2": "SWCLK", "3": "NRST", "4": "GND"}, (44.0, 9.0, 0, "B"), False),
}

FLAGS = ("+5V", "GND", "+3V3", VC, GC, GCO, VR, GR, GRO)

# Outline: full height at the bus chips, lower outboard where the wing thins.
BOARD_L, BOARD_H, BOARD_H_TIP, STEP_X, BOARD_T = 55.0, 12.5, 11.4, 28.0, 0.8
OUTLINE = [(0, 0), (BOARD_L, 0), (BOARD_L, BOARD_H_TIP), (STEP_X, BOARD_H_TIP),
           (STEP_X, BOARD_H), (0, BOARD_H)]
ISO_NETS = {GC, GCO, VC, VCO, GR, GRO, VR, VRO, "CANH", "CANL", "RS485_A", "RS485_B"}
