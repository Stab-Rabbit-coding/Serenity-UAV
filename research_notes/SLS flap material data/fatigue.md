# High-cycle fatigue (S-N) of SLS polyamides (PA12, PA11, PA12-GF, PA12-CF)

STATUS: INCOMPLETE. Most hosts are not resolvable from this session (whiterose, tainstruments, emeraldinsight, cambridge, koreascience, unipd, unitn, edp-open, ncl, utexas, nlr fail DNS; Springer/Nature redirect to login; KU Leuven/IRIS blocked by the brief). Only two pages were actually fetched and read: PMC11125166 and MDPI 2504-4494/8/2/64, plus PMC8271651. Everything attributed to search-result snippets is marked UNVERIFIED (snippet only, page not fetched). No 1e7 or 1e8 data found anywhere. Units: MPa converted to psi (1 MPa = 145.04 psi).

## Fatigue strength at 1e6 / 1e7 cycles: SLS PA12 (axial, flexural), PA11, PA12-GF, PA12-CF; R and frequency

### Takeaway
Only one source was content-checked: SLS PA12 (PA2200) axial R=-1, 5 Hz, endurance limit about 10-18 MPa (1,450-2,610 psi) amplitude at room temperature (cycle count of the "limit" not stated in text). Nothing content-checked for PA11, GF, or CF fatigue values. Snippet-only (UNVERIFIED) hints: rotating bending ~15-20 MPa (2,180-2,900 psi), GF has shorter fatigue life than unfilled.

### Cited Findings
- PA2200 (PA12), EOS Formiga P110, ISO 527-based specimens (6 mm thick/wide, 12 mm gauge), fully reversed: "a symmetric tension compression load with a sinusoidal oscillation and a load ratio of R=-1"; "an alternating load with a test frequency of f = 5 Hz was used". Tested amplitude range 5-70 MPa. [Polymers/PMC, Optimization of Mechanical Properties and Evaluation of Fatigue Behavior of SLS PA12](https://pmc.ncbi.nlm.nih.gov/articles/PMC11125166/) (full text via fetch tool summary; quotes are as returned by the tool's extraction, not independently re-read).
- Same source, endurance limit values (amplitude, R=-1): "the endurance limit was identified at about 10 MPa, not exhibiting any failure during testing" (~1,450 psi, parameter sets 4-11); "the endurance limit could be set to 18 MPa" (20 C ambient, ~2,610 psi, optimized parameters); "The endurance limit was set to 12 MPa" (40 C ambient, ~1,740 psi); "The fatigue limit was set to 26 MPa" (0 C, active cooling, ~3,770 psi). The text gives no cycle count tied to these limits; the fetch tool said values must be read off Wohler figures 6, 8, 11. Static: "a tensile strength of Rm = 56.4 MPa" (~8,180 psi) optimized.
- UNVERIFIED (search snippet only, page not fetched): Munguia & Dalgarno, Rapid Prototyping Journal 2014, rotating bending of laser-sintered PA12: "stresses below 20 MPa led to fatigue lives above 1 million cycles"; endurance limit "approximately 15 MPa" (2,180 psi) independent of build orientation; test up to 50 Hz. URL: https://www.emeraldinsight.com/insight/content/doi/10.1108/RPJ-07-2012-0064/full/html (fetch failed, DNS).
- UNVERIFIED (snippet only): TA Instruments note EF037 on laser-sintered PA11 and PA12 dog-bones, ElectroForce 3300, 25 Hz, R=0.1, max stresses 25, 30, 32.5, 35, 40 MPa (3,630-5,800 psi); no endurance value seen. https://www.tainstruments.com/pdf/literature/EF037.pdf (fetch failed, DNS).
- UNVERIFIED (snippet only): Van Hooreweder & Kruth, CIRP Annals 63(1) 241-244 (2014), SLS PA12 tension/compression at 3 Hz, "clear fatigue limit in the 10^4-10^6 range" (value not seen). Unfilled-reference SN curves; SLSz/IM within 4 MPa of SLSx at high cycle. https://lirias.kuleuven.be/bitstream/123456789/430948/2/BVH_Paper_CIRP2014_OA.pdf (blocked host; snippet only).
- UNVERIFIED (snippet only): Amel et al. (Sheffield thesis), force-controlled fully reversed tension-compression at 2 Hz on LS nylon 12. https://etheses.whiterose.ac.uk/id/eprint/11927/1/Investigating%20the%20Cyclic%20Performance%20of%20Laser%20Sintered%20Nylon%2012-Hoda%20Amel-110203386.pdf
- UNVERIFIED (snippet only): MJF PA11 ankle-foot orthosis, S-N from fully reversed flexural fatigue per ASTM D7774 (MJF, not SLS). Fitted values not seen.
- PA11 comparison: PMC8271651 (MJF PA11/TPU characterization) fetched; contains no fatigue data, only qualitative "high fatigue resistance" and cites "Monotonic loading and fatigue response of a bio-based polyamide PA11 and a petrol-based polyamide PA12 manufactured by selective laser sintering" (the paper to find) — [PMC8271651](https://pmc.ncbi.nlm.nih.gov/articles/PMC8271651).
- PA12-GF: UNVERIFIED snippet: De Coninck, Meyers, Van Puyvelde, Van Hooreweder compare LS and injection-moulded PA 3200 GF (EOS, d50 57 um, ~15.5 vol% glass beads): "increased stiffness but decreased fatigue life" vs unfilled. https://lirias.kuleuven.be/bitstream/20.500.12942/709273/2/DeConinck_Hellen_PA12GF.pdf (blocked). Partly corroborated by fetched MDPI page: "a significant adverse impact of the glass beads on the fatigue performance was observed" (author's earlier work, Introduction) — [MDPI Journal of Manufacturing and Materials Processing 8(2):64](https://www.mdpi.com/2504-4494/8/2/64). That page has no fatigue data itself.
- PA12-CF (DuraForm PA CF, ALM PA 602-CF, Windform, CarbonMide): no fatigue S-N source found. Search surfaced only tribology (PMC10421030) and PA1212-CF tensile work; not fetched.

### Inferences
- For a thin flap, a conservative preliminary allowable for unfilled SLS PA12 is on the order of 10 MPa (1,450 psi) amplitude at R=-1 for room temperature, dropping to ~12 MPa at 40 C on the better parameter set; these are test-coupon values, not design allowables (no notch, no thin-section, no knockdown).
- Glass-bead filling likely lowers fatigue life vs unfilled despite higher stiffness (qualitative only).

### Gaps
- No S-N values at defined 1e6 or 1e7 cycles for any material; only endurance-limit statements.
- No content-checked PA11, PA12-GF, or PA12-CF S-N numbers. Vendor datasheets (EOS, 3D Systems, Windform) not retrieved.

## Test frequency, self-heating

### Takeaway
Frequencies seen: 2, 3, 5, 25, up to 50 Hz (rotating bending). Self-heating is a known problem but no quantified temperature rise was verified.

### Cited Findings
- Verified: the fetched PMC11125166 paper tested at 5 Hz and found ambient temperature strongly changes the limit (12 MPa at 40 C vs 18 MPa at 20 C vs 26 MPa with 0 C cooling); it does not report specimen self-heating. [PMC11125166](https://pmc.ncbi.nlm.nih.gov/articles/PMC11125166/)
- UNVERIFIED snippet: CIRP 2014 says thermal heating occurs under constant stress amplitude and "without artificial cooling, adiabatic conditions apply and hence the generated heat is retained in the specimen"; paper also examines test frequency influence. https://lirias.kuleuven.be/bitstream/123456789/430948/2/BVH_Paper_CIRP2014_OA.pdf
- UNVERIFIED snippet: Korean paper on SLS PA2200 self-heating vs test speed, Basquin fit. https://koreascience.or.kr/article/JAKO202010060597248.pdf

### Inferences
- Because limit falls ~33% from 20 C to 40 C, any self-heating of even 20 C in a flap will matter; low frequencies (<=5 Hz) are the verified-safe regime.

### Gaps
- Frequency sensitivity and temperature rise values not obtained.

## Build orientation

### Takeaway
Only UNVERIFIED snippets: orientation had no significant effect on rotating-bending endurance (~15 MPa); CIRP 2014 SLSx vs SLSz S-N curves within 4-6 MPa.

### Cited Findings
- Fetched PMC11125166 does not state specimen orientation ("in the build direction" only). [PMC11125166](https://pmc.ncbi.nlm.nih.gov/articles/PMC11125166/)
- Other claims UNVERIFIED, see above (Emerald, lirias).

### Gaps
- No content-checked orientation comparison; GF/CF orientation effects not found.

## Notch effects and very high cycle (1e8+)

### Takeaway
Nothing verified.

### Cited Findings
- UNVERIFIED snippet: CIRP 2014 examined "the notch manufacturing method"; no values seen.

### Gaps
- No notch factors, no 1e8+ data. Suggested next: allow whiterose, emerald, tainstruments, cambridge, springer access, or fetch Sommer et al. (Polymers 16(10):1366, https://www.mdpi.com/2073-4360/16/10/1366, fetched: it is the same paper as PMC11125166's content) and Salazar et al. 2022 RPJ.
