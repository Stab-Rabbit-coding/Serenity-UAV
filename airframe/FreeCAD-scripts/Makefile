# ============================================================
# Makefile — Serenity UAV airframe build pipeline
# airframe/FreeCAD-scripts/Makefile
#
# Compiles current SCAD-sourced airframe parts, bakes nacelle-local parts into
# the aircraft frame, then runs the headless FreeCAD assembly.
#
# Usage (run from airframe/FreeCAD-scripts/):
#   make assembly    — build required SCAD STLs, then run the FreeCAD assembly
#   make stls        — compile SCAD-sourced parts and bake nacelle components
#   make all         — build those STLs, then run the assembly
#   make clean-stls  — remove the SCAD-compiled STLs (see WARNING below)
#   make help        — show this message
#
# Build scope:
#   The two merged primary fuselage shells and the baked wings are NOT
#   produced here — they come from the Blender hollowing and merge pipelines.
#   The aft hull is distributed as a gzip tarball and unpacked automatically
#   for assembly:
#     - airframe/blender-scripts/  (hollowing sources)
#     - airframe/blender-scripts/merge_cargo_interior.py   (cargo)
#     - airframe/blender-scripts/regen_rear_interior.py    (rear)
#     - airframe/blender-scripts/add_structural_features.py (head/middle)
#     - tools/bake_hull_frame.py   (bake to hull frame)
#   The `stls` target builds the 64 mm nacelle pods, mechanisms, covers, and
#   fuselage accessories. It bakes nacelle-local pod, ESC
#   cover, and servo-cover meshes into the aircraft frame before assembly.
#
# Dependencies: openscad (2021.01+), freecadcmd (FreeCAD 1.0+)
#   Run the assembly with the freecadcmd CONSOLE binary — not
#   `freecad --background --python`, whose GUI event loop may not exit
#   cleanly in a headless/CI context.  (The GUI "Execute macro" path works
#   too; freecadcmd is the scriptable equivalent.)
#
# Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
# License: CERN-OHL-W-2.0 — see LICENSES/CERN-OHL-W 2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)
# ============================================================

# ---- Tool paths -----------------------------------------------
OPENSCAD  := openscad
FREECADCMD := freecadcmd
PYTHON    := /usr/bin/python3

# ---- Directory layout (relative to this Makefile) -------------
ROOT     := $(patsubst %/,%,$(dir $(lastword $(MAKEFILE_LIST))))
AIRFRAME := $(ROOT)/..
SCAD     := $(AIRFRAME)/openscad
STLS     := $(AIRFRAME)/stls
SCRIPT   := $(ROOT)/serenity_assembly.py
OUTPUT   := $(AIRFRAME)/freecad/assembly/SerenityAssembly.FCStd
BAKE     := $(AIRFRAME)/../tools/bake_hull_frame.py
FUSELAGE := $(STLS)/fuselage
FUSELAGE_HULLS := \
    $(FUSELAGE)/head_cargo_shell24_2mm_merged_hatch.stl \
    $(FUSELAGE)/middle_rear_shell24_2mm_merged.stl
MIDDLE_REAR_HULL_TARBALL := $(FUSELAGE)/middle_rear_shell24_2mm_merged.stl.tar.gz
FWD_HATCH_HULL_TARBALL := $(FUSELAGE)/head_cargo_shell24_2mm_merged_hatch.stl.tar.gz

# ---- OpenSCAD flags -------------------------------------------
# --hardwarnings: treat parameter warnings as errors
SCAD_FLAGS := --hardwarnings

# ============================================================
# STL build targets — SCAD-sourced parts the assembly imports.
# (Primary fuselage shells and baked wings are built by the Blender
# pipeline, not here — see header.)
# ============================================================

# -- Fuselage accessories (SCAD-sourced) -----------------------
FUSELAGE_STLS := \
    $(STLS)/fuselage/battery_tray.stl \
    $(STLS)/fuselage/belly_panel.stl

ESC_COVER_STLS := $(foreach side,port stbd,$(foreach bay,a_power a_logic b_power b_logic,$(STLS)/nacelles/esc/nacelle_esc_cover_64mm_$(side)_$(bay).stl))
ESC_COVER_PRINT_STLS := $(patsubst %.stl,%_print.stl,$(ESC_COVER_STLS))

# -- Nacelle (Rev U: active F1 / G1 64 mm design; F1 default since the S5 flip, 2026-12-06) --
NACELLE_STLS := \
    $(STLS)/nacelles/nacelle_port_64mm.stl \
    $(STLS)/nacelles/nacelle_stbd_64mm.stl \
    $(STLS)/nacelles/edf_motor_mount_64mm_stage2_stbd.stl \
    $(STLS)/nacelles/edf_motor_mount_64mm_stage2_port.stl \
    $(STLS)/nacelles/edf_motor_mount_64mm_stage2_stbd_print.stl \
    $(STLS)/nacelles/edf_motor_mount_64mm_stage2_port_print.stl \
    $(STLS)/nacelles/nozzles/nacelle_nozzle_throat_64mm_stbd_print.stl \
    $(STLS)/nacelles/nozzles/nacelle_nozzle_throat_64mm_port_print.stl \
    $(STLS)/nacelles/nozzles/nacelle_nozzle_ring_64mm_stbd_print.stl \
    $(STLS)/nacelles/nozzles/nacelle_nozzle_ring_64mm_port_print.stl \
    $(STLS)/nacelles/nozzles/nacelle_nozzle_wear_plate_64mm_stbd.stl \
    $(STLS)/nacelles/nozzles/nacelle_nozzle_wear_plate_64mm_port.stl \
    $(STLS)/nacelles/nozzles/nacelle_nozzle_wear_plate_64mm_stbd.dxf \
    $(STLS)/nacelles/nozzles/nacelle_nozzle_wear_plate_64mm_port.dxf \
    $(STLS)/nacelles/nozzles/nacelle_nozzle_flap_64mm_print.stl \
    $(STLS)/nacelles/nozzles/nacelle_nozzle_flap_seal_64mm_print.stl \
    $(STLS)/nacelles/nozzles/nacelle_nozzle_assembly_64mm_stbd_preview.stl \
    $(STLS)/nacelles/nozzles/nacelle_nozzle_assembly_64mm_port_preview.stl \
    $(STLS)/nacelles/servo/nacelle_nozzle_servo_cover_64mm_stbd_print.stl \
    $(STLS)/nacelles/servo/nacelle_nozzle_servo_cover_64mm_port_print.stl \
    $(STLS)/nacelles/servo/nacelle_nozzle_servo_cover_64mm_stbd.stl \
    $(STLS)/nacelles/servo/nacelle_nozzle_servo_cover_64mm_port.stl \
    $(STLS)/nacelles/servo/nacelle_nozzle_servo_bellcrank_64mm_stbd.stl \
    $(STLS)/nacelles/servo/nacelle_nozzle_servo_bellcrank_64mm_port.stl \
    $(STLS)/nacelles/servo/nacelle_nozzle_servo_bellcrank_64mm_stbd_prototype.stl \
    $(STLS)/nacelles/servo/nacelle_nozzle_servo_bellcrank_64mm_port_prototype.stl \
    $(STLS)/nacelles/servo/nacelle_nozzle_servo_64mm_stbd_preview.stl \
    $(STLS)/nacelles/servo/nacelle_nozzle_servo_64mm_port_preview.stl \
    $(ESC_COVER_STLS) \
    $(ESC_COVER_PRINT_STLS) \
    $(STLS)/nacelles/nacelle_internals_ref_64mm_port.stl \
    $(STLS)/nacelles/nacelle_internals_ref_64mm_stbd.stl

# The standalone wing pylon is retired and integrated into the wing shells.
ALL_STLS := $(FUSELAGE_STLS) $(NACELLE_STLS)
NACELLE_BAKED_STLS := \
    $(STLS)/nacelles/nacelle_port_64mm.stl \
    $(STLS)/nacelles/nacelle_stbd_64mm.stl \
    $(STLS)/nacelles/edf_motor_mount_64mm_stage2_stbd.stl \
    $(STLS)/nacelles/edf_motor_mount_64mm_stage2_port.stl \
    $(STLS)/nacelles/nozzles/nacelle_nozzle_assembly_64mm_stbd_preview.stl \
    $(STLS)/nacelles/nozzles/nacelle_nozzle_assembly_64mm_port_preview.stl \
    $(STLS)/nacelles/servo/nacelle_nozzle_servo_64mm_stbd_preview.stl \
    $(STLS)/nacelles/servo/nacelle_nozzle_servo_64mm_port_preview.stl \
    $(STLS)/nacelles/servo/nacelle_nozzle_servo_bellcrank_64mm_stbd.stl \
    $(STLS)/nacelles/servo/nacelle_nozzle_servo_bellcrank_64mm_port.stl \
    $(foreach side,port stbd,$(foreach bay,a_power a_logic b_power b_logic,$(STLS)/nacelles/esc/nacelle_esc_cover_64mm_$(side)_$(bay).stl)) \
    $(STLS)/nacelles/servo/nacelle_nozzle_servo_cover_64mm_port.stl \
    $(STLS)/nacelles/servo/nacelle_nozzle_servo_cover_64mm_stbd.stl \
    $(STLS)/nacelles/nacelle_internals_ref_64mm_port.stl \
    $(STLS)/nacelles/nacelle_internals_ref_64mm_stbd.stl
NACELLE_BAKE_COMPONENTS := \
    Nacelle64_Port Nacelle64_Stbd \
    EDF2Cartridge64_Port EDF2Cartridge64_Stbd \
    NozzleAssembly64_Port NozzleAssembly64_Stbd \
    NozzleServoPreview64_Port NozzleServoPreview64_Stbd \
    NozzleServoBellcrank64_Port NozzleServoBellcrank64_Stbd \
    EscCover64_Port_A_Power EscCover64_Port_A_Logic \
    EscCover64_Port_B_Power EscCover64_Port_B_Logic \
    EscCover64_Stbd_A_Power EscCover64_Stbd_A_Logic \
    EscCover64_Stbd_B_Power EscCover64_Stbd_B_Logic \
    NozzleServoCover64_Port NozzleServoCover64_Stbd \
    NacelleInternals64_Port NacelleInternals64_Stbd

# ============================================================
# Phony targets
# ============================================================
.PHONY: all stls bake-nacelle-parts assembly clean-stls help

# Default: build current SCAD parts and then run the assembly.
all: assembly

# ============================================================
# STL target — compile the SCAD-sourced parts above
# ============================================================
stls: $(ALL_STLS) bake-nacelle-parts

bake-nacelle-parts: $(NACELLE_BAKED_STLS)
	$(PYTHON) $(BAKE) $(NACELLE_BAKE_COMPONENTS)

# ============================================================
# Assembly target — build the required SCAD parts, then run FreeCAD headlessly.
# The primary fuselage shells and wings still come from the Blender pipeline.
# ============================================================
assembly: stls $(FUSELAGE_HULLS)
	@echo "[assembly] Building $(OUTPUT) with freecadcmd ..."
	$(FREECADCMD) $(SCRIPT)
	@echo "[assembly] Done: $(OUTPUT)"

$(FUSELAGE)/middle_rear_shell24_2mm_merged.stl: $(MIDDLE_REAR_HULL_TARBALL)
	tar -xzf $< -C $(FUSELAGE) middle_rear_shell24_2mm_merged.stl

$(FUSELAGE)/head_cargo_shell24_2mm_merged_hatch.stl: $(FWD_HATCH_HULL_TARBALL)
	tar -xzf $< -C $(FUSELAGE) head_cargo_shell24_2mm_merged_hatch.stl

# ============================================================
# Fuselage accessory rules
# ============================================================
$(STLS)/fuselage/battery_tray.stl: \
        $(SCAD)/fuselage/battery_tray.scad
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) \
	    $(SCAD)/fuselage/battery_tray.scad \
	    -o $@
	@echo "[stl] $@"

$(STLS)/fuselage/belly_panel.stl: \
        $(SCAD)/fuselage/belly_panel.scad
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) \
	    $(SCAD)/fuselage/belly_panel.scad \
	    -o $@
	@echo "[stl] $@"

# ============================================================
# Nacelle mechanism rules (64 mm)
# ============================================================
NAC=$(SCAD)/nacelles
# Nozzle layout for every 64 mm nacelle part (S5 flip 2026-12-06: F1, hinge at the canonical petal
# root; `make NOZ_LAYOUT=F0 ...` rebuilds the pre-flip layout).
NOZ_LAYOUT ?= F1
SERVO_STL=$(STLS)/nacelles/servo
NOZZLE_STL=$(STLS)/nacelles/nozzles
ESC_STL=$(STLS)/nacelles/esc
ESC_COVER_SIDE_SIGN_port := -1
ESC_COVER_SIDE_SIGN_stbd := 1
ESC_COVER_BAY_INDEX_a_power := 0
ESC_COVER_BAY_INDEX_a_logic := 1
ESC_COVER_BAY_INDEX_b_power := 2
ESC_COVER_BAY_INDEX_b_logic := 3
POD_DEPS := $(NAC)/nacelle_pod_64mm_tandem.scad \
    $(NAC)/nacelle_64_scale.scad $(NAC)/nacelle_esc_bay.scad \
    $(NAC)/nacelle_nozzle_servo_64mm.scad \
    $(NAC)/nozzle_servo_linkage_64_params.scad \
    $(NAC)/nozzle_servo_f1b_params.scad \
    $(NAC)/nacelle_dorsal_shroud_64_gen.scad \
    $(NAC)/nacelle_cowl_fair_table.scad
SERVO_DEPS := $(NAC)/nacelle_nozzle_servo_64mm.scad \
    $(NAC)/nacelle_64_scale.scad \
    $(NAC)/nozzle_servo_linkage_64_params.scad \
    $(NAC)/nozzle_servo_f1b_params.scad \
    $(NAC)/nacelle_dorsal_shroud_64_gen.scad \
    $(NAC)/nacelle_cowl_fair_table.scad \
    $(STLS)/nacelles/eng_right_shell24_50mm_repaired.stl
NOZZLE_DEPS := $(NAC)/nacelle_nozzle_iris_64mm.scad \
    $(NAC)/nacelle_64_scale.scad \
    $(NAC)/nozzle_servo_linkage_64_params.scad
ESC_COVER_DEPS := $(NAC)/nacelle_esc_cover_64mm.scad $(POD_DEPS) \
    $(ESC_STL)/h1_esc_housing_64mm_solid.stl $(ESC_STL)/h1_esc_housing_a_64mm_solid.stl

$(STLS)/nacelles/nacelle_stbd_64mm.stl: $(POD_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) \
	    -D SWIRL_DIR=1 -D PYLON_SIDE=1 -D NACELLE_SIDE=1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_pod_64mm_tandem.scad -o $@
	@echo "[stl] $@"

# Reference envelopes (rotors, motor cans, ESC boards) for the assembly: not printed parts (S5).
$(STLS)/nacelles/nacelle_internals_ref_64mm_stbd.stl: $(NAC)/nacelle_internals_ref_64mm.scad $(POD_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) \
	    -D SWIRL_DIR=1 -D PYLON_SIDE=1 -D NACELLE_SIDE=1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_internals_ref_64mm.scad -o $@
	@echo "[stl] $@ (reference envelope; hull-frame bake follows)"

$(STLS)/nacelles/nacelle_internals_ref_64mm_port.stl: $(NAC)/nacelle_internals_ref_64mm.scad $(POD_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) \
	    -D SWIRL_DIR=-1 -D PYLON_SIDE=-1 -D NACELLE_SIDE=-1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_internals_ref_64mm.scad -o $@
	@echo "[stl] $@ (reference envelope; hull-frame bake follows)"

$(STLS)/nacelles/nacelle_port_64mm.stl: $(POD_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) \
	    -D SWIRL_DIR=-1 -D PYLON_SIDE=-1 -D NACELLE_SIDE=-1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_pod_64mm_tandem.scad -o $@
	@echo "[stl] $@"

$(STLS)/nacelles/edf_motor_mount_64mm_stage2_stbd_print.stl: $(NAC)/edf_motor_mount_64mm.scad $(NAC)/nacelle_64_scale.scad
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D STAGE=2 -D SWIRL_DIR=1 -D PYLON_SIDE=1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/edf_motor_mount_64mm.scad -o $@
	@echo "[stl] $@ (print orientation)"

$(STLS)/nacelles/edf_motor_mount_64mm_stage2_port_print.stl: $(NAC)/edf_motor_mount_64mm.scad $(NAC)/nacelle_64_scale.scad
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D STAGE=2 -D SWIRL_DIR=-1 -D PYLON_SIDE=-1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/edf_motor_mount_64mm.scad -o $@
	@echo "[stl] $@ (print orientation)"

$(STLS)/nacelles/edf_motor_mount_64mm_stage2_stbd.stl: $(STLS)/nacelles/edf_motor_mount_64mm_stage2_stbd_print.stl
	cp $< $@
	@echo "[stl] $@ (nacelle-local; hull-frame bake follows)"

$(STLS)/nacelles/edf_motor_mount_64mm_stage2_port.stl: $(STLS)/nacelles/edf_motor_mount_64mm_stage2_port_print.stl
	cp $< $@
	@echo "[stl] $@ (nacelle-local; hull-frame bake follows)"

# Throat and ring are handed (NZ_SIDE +1 starboard, -1 port: the ring lever azimuth and the
# housing stop pocket mirror).  The flaps are common to both nozzles: 4 master + 4 seal per
# nacelle, the seal lapped 0.2 mm radially outboard of the master.
$(NOZZLE_STL)/nacelle_nozzle_throat_64mm_stbd_print.stl: $(NOZZLE_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D 'NZ_PART="throat"' -D NZ_SIDE=1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_nozzle_iris_64mm.scad -o $@
	@echo "[stl] $@"

$(NOZZLE_STL)/nacelle_nozzle_throat_64mm_port_print.stl: $(NOZZLE_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D 'NZ_PART="throat"' -D NZ_SIDE=-1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_nozzle_iris_64mm.scad -o $@
	@echo "[stl] $@"

$(NOZZLE_STL)/nacelle_nozzle_ring_64mm_stbd_print.stl: $(NOZZLE_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D 'NZ_PART="ring"' -D NZ_SIDE=1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_nozzle_iris_64mm.scad -o $@
	@echo "[stl] $@"

$(NOZZLE_STL)/nacelle_nozzle_wear_plate_64mm_stbd.stl: $(NOZZLE_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D 'NZ_PART="wear_plate"' -D NZ_SIDE=1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_nozzle_iris_64mm.scad -o $@
	@echo "[stl] $@ (Brief N1 C510 bronze wear plate; cut from the DXF)"

$(NOZZLE_STL)/nacelle_nozzle_wear_plate_64mm_stbd.dxf: $(NOZZLE_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D 'NZ_PART="wear_plate_dxf"' -D NZ_SIDE=1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_nozzle_iris_64mm.scad -o $@
	@echo "[dxf] $@ (Brief N1 C510 bronze wear plate; cut from the DXF)"

$(NOZZLE_STL)/nacelle_nozzle_wear_plate_64mm_port.stl: $(NOZZLE_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D 'NZ_PART="wear_plate"' -D NZ_SIDE=-1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_nozzle_iris_64mm.scad -o $@
	@echo "[stl] $@ (Brief N1 C510 bronze wear plate; cut from the DXF)"

$(NOZZLE_STL)/nacelle_nozzle_wear_plate_64mm_port.dxf: $(NOZZLE_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D 'NZ_PART="wear_plate_dxf"' -D NZ_SIDE=-1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_nozzle_iris_64mm.scad -o $@
	@echo "[dxf] $@ (Brief N1 C510 bronze wear plate; cut from the DXF)"

$(NOZZLE_STL)/nacelle_nozzle_ring_64mm_port_print.stl: $(NOZZLE_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D 'NZ_PART="ring"' -D NZ_SIDE=-1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_nozzle_iris_64mm.scad -o $@
	@echo "[stl] $@"

$(NOZZLE_STL)/nacelle_nozzle_flap_64mm_print.stl: $(NOZZLE_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D 'NZ_PART="flap"' -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_nozzle_iris_64mm.scad -o $@
	@echo "[stl] $@"

$(NOZZLE_STL)/nacelle_nozzle_flap_seal_64mm_print.stl: $(NOZZLE_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D 'NZ_PART="flap_seal"' -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_nozzle_iris_64mm.scad -o $@
	@echo "[stl] $@"

$(NOZZLE_STL)/nacelle_nozzle_assembly_64mm_stbd_preview.stl: $(NOZZLE_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D 'NZ_PART="asm"' -D NZ_SIDE=1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_nozzle_iris_64mm.scad -o $@
	@echo "[stl] $@ (assembly preview; not for printing)"

$(NOZZLE_STL)/nacelle_nozzle_assembly_64mm_port_preview.stl: $(NOZZLE_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D 'NZ_PART="asm"' -D NZ_SIDE=-1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_nozzle_iris_64mm.scad -o $@
	@echo "[stl] $@ (assembly preview; not for printing)"

$(SERVO_STL)/nacelle_nozzle_servo_cover_64mm_stbd_print.stl: $(SERVO_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D 'NSV_PART="cover"' -D NSV_SIDE=1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_nozzle_servo_64mm.scad -o $@
	@echo "[stl] $@ (print orientation)"

$(SERVO_STL)/nacelle_nozzle_servo_cover_64mm_port_print.stl: $(SERVO_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D 'NSV_PART="cover"' -D NSV_SIDE=-1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_nozzle_servo_64mm.scad -o $@
	@echo "[stl] $@ (print orientation)"

$(SERVO_STL)/nacelle_nozzle_servo_cover_64mm_stbd.stl: $(SERVO_STL)/nacelle_nozzle_servo_cover_64mm_stbd_print.stl
	cp $< $@
	@echo "[stl] $@ (nacelle-local; hull-frame bake follows)"

$(SERVO_STL)/nacelle_nozzle_servo_cover_64mm_port.stl: $(SERVO_STL)/nacelle_nozzle_servo_cover_64mm_port_print.stl
	cp $< $@
	@echo "[stl] $@ (nacelle-local; hull-frame bake follows)"

$(SERVO_STL)/nacelle_nozzle_servo_bellcrank_64mm_stbd_prototype.stl: $(SERVO_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D 'NSV_PART="bellcrank"' -D NSV_SIDE=1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_nozzle_servo_64mm.scad -o $@
	@echo "[stl] $@ (CF-PETG prototype mesh)"

$(SERVO_STL)/nacelle_nozzle_servo_bellcrank_64mm_port_prototype.stl: $(SERVO_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D 'NSV_PART="bellcrank"' -D NSV_SIDE=-1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_nozzle_servo_64mm.scad -o $@
	@echo "[stl] $@ (CF-PETG prototype mesh)"

$(SERVO_STL)/nacelle_nozzle_servo_bellcrank_64mm_stbd.stl: $(SERVO_STL)/nacelle_nozzle_servo_bellcrank_64mm_stbd_prototype.stl
	cp $< $@
	@echo "[stl] $@ (pivot-local; hull-frame bake follows)"

$(SERVO_STL)/nacelle_nozzle_servo_bellcrank_64mm_port.stl: $(SERVO_STL)/nacelle_nozzle_servo_bellcrank_64mm_port_prototype.stl
	cp $< $@
	@echo "[stl] $@ (pivot-local; hull-frame bake follows)"

$(SERVO_STL)/nacelle_nozzle_servo_64mm_stbd_preview.stl: $(SERVO_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D 'NSV_PART="asm"' -D NSV_SIDE=1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_nozzle_servo_64mm.scad -o $@
	@echo "[stl] $@ (assembly preview; not for printing)"

$(SERVO_STL)/nacelle_nozzle_servo_64mm_port_preview.stl: $(SERVO_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) -D 'NSV_PART="asm"' -D NSV_SIDE=-1 \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' $(NAC)/nacelle_nozzle_servo_64mm.scad -o $@
	@echo "[stl] $@ (assembly preview; not for printing)"

$(ESC_STL)/nacelle_esc_cover_64mm_%_print.stl: $(ESC_COVER_DEPS)
	@mkdir -p $(dir $@)
	$(OPENSCAD) $(SCAD_FLAGS) \
	    -D RENDER_BAY=$(ESC_COVER_BAY_INDEX_$(word 2,$(subst _, ,$*))_$(word 3,$(subst _, ,$*))) \
	    -D PYLON_SIDE=$(ESC_COVER_SIDE_SIGN_$(word 1,$(subst _, ,$*))) \
	    -D NACELLE_SIDE=$(ESC_COVER_SIDE_SIGN_$(word 1,$(subst _, ,$*))) \
	    -D 'P64_NOZ_LAYOUT="$(NOZ_LAYOUT)"' \
	    $(NAC)/nacelle_esc_cover_64mm.scad -o $@
	@echo "[stl] $@ (print orientation)"

$(ESC_STL)/nacelle_esc_cover_64mm_port_%.stl: $(ESC_STL)/nacelle_esc_cover_64mm_port_%_print.stl
	cp $< $@
	@echo "[stl] $@ (nacelle-local; hull-frame bake follows)"

$(ESC_STL)/nacelle_esc_cover_64mm_stbd_%.stl: $(ESC_STL)/nacelle_esc_cover_64mm_stbd_%_print.stl
	cp $< $@
	@echo "[stl] $@ (nacelle-local; hull-frame bake follows)"

# ============================================================
# Utility targets
# ============================================================
# WARNING: clean-stls removes every generated part listed in ALL_STLS,
# including the nacelle-local components baked by this Makefile. It does
# NOT touch the primary fuselage shells or baked wings.
clean-stls:
	@echo "[clean] Removing SCAD-compiled STLs ..."
	rm -f $(ALL_STLS)
	@echo "[clean] Done."

help:
	@echo "Serenity UAV airframe build pipeline"
	@echo ""
	@echo "Targets:"
	@echo "  assembly    Build SCAD parts, then run FreeCAD headlessly"
	@echo "  stls        Compile SCAD parts and bake nacelle components"
	@echo "  all         Build those STLs, then run the assembly"
	@echo "  clean-stls  Remove the SCAD-compiled STLs (not the baked shells)"
	@echo "  help        Show this message"
	@echo ""
	@echo "Primary fuselage shells + baked wings come from the Blender pipeline."
	@echo ""
	@echo "Tools required:"
	@echo "  openscad (2021.01+)"
	@echo "  freecadcmd (FreeCAD 1.0+)"
