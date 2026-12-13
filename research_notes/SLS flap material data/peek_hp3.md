# EOS PEEK HP3 (laser-sintered PEEK) datasheet values

STATUS: NO page was successfully fetched. Fetch results: betaplastics/metals.ulprospector.com, specialchem.com, research.birmingham.ac.uk, core.ac.uk, ore.exeter.ac.uk = DNS-blocked (not in session allowlist); eos.info guessed URLs = 404; pmc.ncbi.nlm.nih.gov = reCAPTCHA wall (no content). Everything below comes ONLY from WebSearch summaries (a model-written paraphrase, not fetched page text), so per the "fetched URL + exact quote" rule every value is UNVERIFIED. Usable as leads to confirm, not as design inputs.

## Datasheet values (density, modulus, strength, elongation, flexural, HDT, Tg, Tm, standards, orientation)

### Takeaway
Search summaries consistently attribute these EOS datasheet values to PEEK HP3 (x,y direction, ASTM D638), but none were verified from a fetched page. Flexural, HDT 1.8 MPa, Tg and Tm were NOT found at all.

### Cited Findings (all UNVERIFIED - search-summary only; source listed is the page the summary cited, not fetched)
- UNVERIFIED: Part density 1.315 +/- 0.01 g/cm3 (0.0475 lb/in3), powder bulk 0.43 +/- 0.01 g/cm3, DIN EN ISO 1183 / DIN 53466 - cited from [EOS PEEK HP3 Datasheet (3dprinting.com mirror, BLOCKED/not fetched)](https://3dprinting.com/wp-content/uploads/2019/06/EOS-PEEK-HP3-Datasheet.pdf)
- UNVERIFIED: Tensile modulus 4250 +/- 150 MPa (616 +/- 22 ksi), x,y direction, ASTM D638 - same source
- UNVERIFIED: Tensile strength 90 +/- 5 MPa (13.1 +/- 0.7 ksi), ASTM D638 - same source
- UNVERIFIED: Elongation at break 2.8 +/- 0.2 % - same source
- UNVERIFIED: Marketing text "tensile strength up to 95 MPa and Young's modulus up to 4400 MPa" and that properties depend on x/y/z position and exposure parameters - [UL Prospector](https://betaplastics.ulprospector.com/plastics/en/datasheet/252321/eos-peek-hp3) (not fetched; host blocked)
- UNVERIFIED: Service temp limits 240 C mechanical w/ impact, 260 C electrical (UL 746B) - search summary of EOS datasheet
- Datasheet revision "2008": UNVERIFIED (search summary only; no date seen on a fetched page).

### Inferences
- If confirmed, as-built XY strength ~13 ksi and ~616 ksi modulus with 2.8 % elongation means brittle behaviour; design to low strain.

### Gaps
- Flexural modulus/strength, HDT @1.8 MPa, Tg, melting point: not found in any result (Tg ~143 C / Tm ~343 C are generic PEEK knowledge, not sourced here - do not cite).
- Datasheet revision/date and any newer EOS PEEK grade: not found. EOS site URLs tried returned 404.
- Need: allow 3dprinting.com, ulprospector, specialchem, core.ac.uk, ore.exeter.ac.uk, research.birmingham.ac.uk, or supply the PDF locally.

## Z-direction and fatigue data

### Takeaway
Secondhand only: Ghita et al. (Univ. Exeter, EOSINT P800, HP3) reportedly saw ~50 % tensile strength loss in Z-built specimens. No fatigue data found.

### Cited Findings (UNVERIFIED)
- UNVERIFIED: "a drop of nearly 50% in the tensile strength was found in the samples manufactured along the Z axis"; XY ~10 % below injection-moulded - quoted by search summary from Exeter manuscripts (e.g. [ore.exeter.ac.uk 124269](https://ore.exeter.ac.uk/repository/bitstream/handle/10871/124269/Manuscript%20with%20corrections.pdf?sequence=1), not fetched)
- UNVERIFIED: Used-powder blend ~17 % tensile drop vs virgin HP3; Victrex PEEK 450PF samples 25 % lower tensile than HP3 PEK - Berretta thesis ([ore.exeter.ac.uk 19987](https://ore.exeter.ac.uk/repository/bitstream/handle/10871/19987/Manuscript-Final-Berretta%20S%202016.pdf?sequence=1), not fetched)
- Birmingham paper "Mechanical performance of PEEK produced by additive manufacturing" tests HP3 (tensile, flexural, compressive, fracture); numbers not seen - [link](https://research.birmingham.ac.uk/en/publications/mechanical-performance-of-peek-produced-by-additive-manufacturing/) (not fetched)

### Inferences
- For a flap, treat Z as roughly half of XY strength (provisional) and orient load in XY.

### Gaps
- No fatigue (S-N) data for SLS PEEK HP3 found. Exact Z numbers unverified.
