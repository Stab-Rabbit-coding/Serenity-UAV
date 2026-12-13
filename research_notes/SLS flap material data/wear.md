# Dry sliding wear of SLS PA12, PA12-CF and PA12-GF against steel (for 2 mm / 3 mm SS pin in printed slot/bore)

Unit note: sources report metric only. Imperial conversions are mine (1 MPa = 145.0 psi; 1 m/s = 196.85 fpm; 1 mm3/N.m = 8.27e-5 in3/lbf.ft). Conversions are marked "(calc)".

## 1. Absolute specific wear rate and COF: neat PA12 vs CF-PA12 vs GF-PA12 vs steel

### Takeaway
Only glass-bead PA12 (PA 3200 GF) has absolute numbers in fetched text: COF 0.320-0.344 and specific wear rate 1.54e-5 to 2.59e-5 mm3/N.m (steel disc, 50 N, ~4 MPa, 0.25 m/s). The CF-PA12 paper (Polymers 15(15):3187) gives only relative results in text; Figure 7 values are an image and are NOT stated in text. No absolute neat-PA12 or CF-PA12 wear/COF numbers were found.

### Cited Findings
- GF-PA12 (PA 3200 GF, 30% glass beads), Table 3 steady-state: COF X 0.3301, Y 0.3369, Z 0.3299, XY 0.3435, YZ 0.3199; wear rate (mm3/N.m) X 1.54e-5, Y 1.73e-5, Z 2.59e-5, XY 1.61e-5, YZ 2.22e-5. Fetched extraction of Table 3 reads "COF | 0.3301 | 0.3369 | 0.3299 | 0.3435 | 0.3199" and "Wear rate (mm3/N.m) | 1.54 x 10-5 | 1.73 x 10-5 | 2.59 x 10-5 | 1.61 x 10-5 | 2.22 x 10-5". In inch units (calc) 1.54e-5 to 2.59e-5 mm3/N.m = 1.3e-9 to 2.1e-9 in3/lbf.ft. — [Gadelmoula & Aldahash, Polymers 2023, 15(5):1268, "Tribological Properties of Glass Bead-Filled Polyamide 12 Composite Manufactured by Selective Laser Sintering"](https://pmc.ncbi.nlm.nih.gov/articles/PMC10007415/). Note: this is a DIFFERENT paper from PMC10421030. COF averaged over 40 min after 5 min running-in.
- GF-PA12 test conditions, quoted: "the normal load on the pin was 50 N"; "the average contact pressure (P) was about 4 MPa" (real pressure higher); "a sliding speed of 0.25 m/s"; steel disc Ra "around 0.35 +/- 0.03 microns"; "the experiments were run for a duration of 45 min". 50 N = 11.2 lbf; 4 MPa = about 580 psi; 0.25 m/s = about 49 fpm (calc). Stainless-steel disc, dry. — same source (https://pmc.ncbi.nlm.nih.gov/articles/PMC10007415/)
- CF-PA12 vs neat PA12 (relative only): "the COF of CF-PA12 specimens is about 25% lower than that of pure PA12"; wear resistance up "15-40% depending on the build orientation" (excludes Z-oriented CF-PA12). — [Gadelmoula & Aldahash, Polymers 2023, 15(15):3187](https://pmc.ncbi.nlm.nih.gov/articles/PMC10421030/)
- CF-PA12 paper conditions: 50 N, 120 rpm, 20 mm track radius (250 mm/s), 45 min, "apparent contact pressure was about 4 MPa", stainless steel disc Ra "0.36 +/- 0.05 microns", five orientations (X, Y, Z, XY, YZ), 3 specimens each, dry, humidity below 10%. Sliding distance not stated; about 675 m derived (250 mm/s x 2700 s; calc). Specific wear rate defined Ks = dV/(FN x L). — same source (https://pmc.ncbi.nlm.nih.gov/articles/PMC10421030/)
- Figure 7 of the CF paper: fetch tool states Figure 7 "is an image. The text gives no numeric values"; data availability says "The data are contained within the article"; no supplementary dataset listed. COF Figure 3 also an image. — same source
- Graphite/CF/PA12 (a third paper): "the steady-state COF of all specimens is about 0.26"; 50 N, ~4 MPa apparent, ~250 mm/s, stainless disc Ra 0.34 +/- 0.03 um; orientations X, Y, Z, X45; "the Z-oriented specimen has the lowest specific wear rate"; numeric wear rates only in Figure 8 (image). Contains no neat PA12 or plain CF-PA12 data. — [Polymers/PMC10575170, Dry Friction and Wear Behavior of Laser-Sintered Graphite/Carbon Fiber/Polyamide 12](https://pmc.ncbi.nlm.nih.gov/articles/PMC10575170/)
- Solid lubricants (search snippet only, UNVERIFIED, not content-checked): Wear journal study says PTFE or MoS2 reduced COF and specific wear rate of laser sintered PA12 by "as much as 50% and 78%". URL listed in search: https://eprints.whiterose.ac.uk/202329/7/1-s2.0-S0043164823002569-main.pdf (fetch failed: host not resolvable from this network).

### Inferences
- Neat PA12 COF is not given; CF-PA12 COF is about 0.75x neat. If neat PA12 were similar to the GF-PA12 value (~0.33, unverified assumption), CF-PA12 would be about 0.25; the graphite/CF-PA12 value of about 0.26 is consistent with that but is a different material. Treat as indicative only.
- For a steel pin in a printed slot, order-of-magnitude design wear rate of ~1e-5 to 3e-5 mm3/N.m (GF-PA12, 4 MPa, 0.25 m/s) is the only quantified anchor found.

### Gaps
- Absolute Figure 7 numbers (neat PA12 and CF-PA12 COF/wear rate by orientation) not in text, tables or supplementary data; would need to digitise the figure image (not done).
- No absolute wear/COF for neat SLS PA12 (PA2200) found anywhere fetched. Kieran Nar thesis (etheses.whiterose.ac.uk) surfaced by search but not fetched; may contain literature tables.
- No PA12-CF absolute values; no GF (glass-fibre, as opposed to glass-bead) SLS PA12 data found. PA 3200 GF is glass beads, not fibres.

## 2. PV limits and bearing test regimes

### Takeaway
No stated PV limit for SLS PA12 was found. Simonovic et al. give three tested PV regimes (0.25, 0.5625, 1 MPa.m/s) for PA 3200 GF bearings against a steel sleeve and call 1 MPa.m/s the high-PV reference; Figure 8 wear values are not stated numerically.

### Cited Findings
- Simonovic et al., Lubricants 2026, 14(1), 31. Table 3 regimes (fetch extraction): I: 400 N radial, 1 MPa, 1 m/s, PV 1, 3600 m, 3600 s; II: 300 N, 0.75 MPa, 0.75 m/s, PV 0.5625, 2700 m; III: 200 N, 0.5 MPa, 0.5 m/s, PV 0.25, 1800 m; ambient 23-26 C, RH 30%, three tests per regime. In imperial (calc): 1 MPa = 145 psi, 1 m/s = 197 fpm, PV 1 MPa.m/s = about 28,600 psi.fpm. The PV column is computed by the fetch tool from P and v, not listed in the article; the article's high-PV reference is "1 MPa.ms-1" (as extracted). — [Lubricants 14(1):31](https://www.mdpi.com/2075-4442/14/1/31)
- Same paper, COF (Table 4): mu_max / mu_ss: I 0.1798/0.0987; II 0.1712/0.0962; III 0.1931/0.1253. (Note: much lower than 0.33 because journal-bearing geometry, steel sleeve, polished; check if lubricated before using, not confirmed from fetch.) — same source
- Same paper, wear: Figure 8 is an image; text only says Regime II had lowest specific wear rate and Regime III highest; formula Ws = dm/(rho.F.L), rho = 1.22 g/cm3; counterface "stainless-steel sleeve", mean dia 19.877 mm, length 37.25 mm, clearance 0.304 mm, polished; bearing 20 mm ID, 30 mm OD, 20 mm long. Material PA 3200 GF: PA12 with 40 wt% glass beads (differs from the 30% quoted in the other paper), tensile modulus 2500 MPa, strength 47 MPa, Shore D 80, HDT 96 C at 1.80 MPa. — same source. Inconsistency: wear time stated "after 2 hours" in text vs 3600 s in table (as extracted).
- Generic nylon context (not SLS PA12): Curbell guide says lubrication raises PV limit vs dry; igus iglidur P dry PV 0.39 MPa.m/s is a different proprietary material, benchmark only. Numbers not content-checked beyond search snippet: UNVERIFIED. https://www.curbellplastics.com/wp-content/uploads/2022/11/Guidelines-for-Bearing-Design-using-Nylon-Material.pdf

### Inferences
- Gadelmoula tests at P about 4 MPa x 0.25 m/s give PV about 1.0 MPa.m/s (calc, about 28,600 psi.fpm), the same as Simonovic's highest regime. Both ran for under 1 h; this is not a proven life limit.
- A 2-3 mm pin at low speed will have high local pressure; at 4 MPa apparent contact the data above applies, but a pin-in-bore contact geometry differs from flat pin-on-disc.

### Gaps
- No published dry PV limit specifically for SLS PA12/PA12-CF/PA12-GF. EOS datasheet values not fetched.
- Simonovic Figure 8 numbers not stated in text.

## 3. Build orientation effect; fretting/oscillating data

### Takeaway
Orientation matters for GF-PA12: layers perpendicular to sliding plane wear least (adhesive wear), parallel/inclined more (abrasive). Table 3 values: Z highest (2.59e-5), X lowest (1.54e-5). No fretting or oscillating wear data found.

### Cited Findings
- Abstract: "wear rate became 48% higher than that of specimens with perpendicular build layers" for parallel or inclined layers; from Table 3, Z vs X is about 68% higher and YZ vs XY about 38% higher (calc by the fetch tool; paper does not show derivation of 48%). — [PMC10007415](https://pmc.ncbi.nlm.nih.gov/articles/PMC10007415/)
- CF-PA12: wear improvement 15-40% depending on orientation; Z-oriented CF-PA12 excluded from that range; interface temperature spread across orientations about 4 C for CF-PA12 vs about 12 C for neat PA12 after 45 min (so CF reduces orientation sensitivity of temperature). — [PMC10421030](https://pmc.ncbi.nlm.nih.gov/articles/PMC10421030/)
- Graphite/CF-PA12: steady-state COF, contact temperature "orientation-independent" (search snippet) but Z-oriented lowest wear. — https://pmc.ncbi.nlm.nih.gov/articles/PMC10575170/
- Neat PA12 (search snippet only, UNVERIFIED): X and Z specimens had larger COF and wear than Y under dry conditions (source: https://pmc.ncbi.nlm.nih.gov/articles/PMC9573724, not fetched).

### Inferences
- Orientation conclusions conflict between GF (Z worst) and graphite/CF (Z best) so they are material-specific; do not generalise.

### Gaps
- No fretting/oscillating wear data for SLS PA12 found. Not searched deeply (limited search budget).
- Pin-in-slot specific orientation guidance (sliding direction relative to layers) not available beyond the above.
