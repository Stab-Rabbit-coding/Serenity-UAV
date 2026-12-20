"""Add bring-up test points to an Observer TRIAL board (never Observer.kicad_pcb).

    kicad-python3 add_testpoints.py IN.kicad_pcb OUT.kicad_pcb

Each test point is a 0.039 in (1.0 mm) round SMD pad (KiCad TestPoint_Pad_D1.0mm, sized for
a pogo pin) on the back face, so one bed-of-nails fixture reaches all of them. Positions are
set afterwards by placement_by_function.py, which puts each one near a pad of its net.
"""
import sys

import pcbnew  # type: ignore[import-not-found]

LIB = "/usr/share/kicad/footprints/TestPoint.pretty"
FP = "TestPoint_Pad_D1.0mm"

# ref -> net. Every rail, every reset/power-good, the debug UART to the ToF sensor, and the
# field buses at the board (SWD already has its own connector J_SWD).
TESTPOINTS = {
    "TP_GND1": "GND", "TP_GND2": "GND", "TP_PGND": "PGND",
    "TP_5V": "+5V", "TP_3V3": "+3V3", "TP_1V2": "+1V2", "TP_2V5": "+2V5",
    "TP_VISO": "CANFD_VISO", "TP_ISOGND": "CANFD_ISOGND",
    "TP_ISO3V3": "ISO_3V3_485", "TP_ISOGND485": "ISO_GND_485",
    "TP_PG3": "+3V3_PG", "TP_PG1": "+1V2_PG", "TP_PORZ": "SOC_PORZ", "TP_NRST": "MCU_NRST",
    "TP_CANH": "CANFD_H", "TP_CANL": "CANFD_L", "TP_485A": "RS485_A", "TP_485B": "RS485_B",
    "TP_TOFTX": "UART_TOF_TX", "TP_TOFRX": "UART_TOF_RX", "TP_FLT": "RS485_FLT_N",
}


def main() -> None:
    src, dst = sys.argv[1], sys.argv[2]
    board = pcbnew.LoadBoard(src)
    bb = board.GetBoardEdgesBoundingBox()
    centre = bb.GetCenter()
    for ref, net in TESTPOINTS.items():
        n = board.FindNet(net)
        if n is None:
            print("no net", net)
            continue
        fp = pcbnew.FootprintLoad(LIB, FP)
        fp.SetReference(ref)
        fp.SetValue(net)
        fp.SetPosition(centre)
        board.Add(fp)
        fp.Flip(centre, pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        for p in fp.Pads():
            p.SetNet(n)
    pcbnew.SaveBoard(dst, board)
    print("added", len(TESTPOINTS))


if __name__ == "__main__":
    main()
