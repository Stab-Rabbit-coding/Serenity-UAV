# Verified SLS flap data remain thin

**Almost nothing needed for sizing the flap is content-checked, and the checked part is narrow.** Of the three questions, only the PA12 fatigue endurance limit (one paper) and the glass-bead PA12 wear rate (one paper) rest on pages whose text was actually fetched. EOS PEEK HP3 has no verified datasheet value at all: every number below is UNVERIFIED because it comes from search-engine summaries, not a fetched datasheet. For PA11, glass-filled PA12 and carbon-filled PA12 there is no checked fatigue number, and no checked absolute wear number exists for neat PA12 or CF-PA12. The only content-checked anchors are an SLS PA12 (PA2200) endurance limit of about **1,450-2,610 psi (10-18 MPa) amplitude at R=-1, 5 Hz** ([PMC11125166](https://pmc.ncbi.nlm.nih.gov/articles/PMC11125166/)) and a glass-bead PA12 specific wear rate of about **1.3e-9 to 2.1e-9 in3/lbf-ft (1.54e-5 to 2.59e-5 mm3/N-m)** at roughly 580 psi (4 MPa) and 49 fpm (0.25 m/s) ([PMC10007415](https://pmc.ncbi.nlm.nih.gov/articles/PMC10007415/)). A long list of hosts was unreachable (final section), so the design should treat everything else as a lead to confirm, or obtain the vendor PDFs directly.

Conversion notes: 1 MPa = 145.04 psi, 1 m/s = 196.85 fpm, 1 g/cm3 = 0.0361 lb/in3. Conversions are mine.

## EOS PEEK HP3: every datasheet value is a lead, not an input

No datasheet page was fetched. The 3dprinting.com mirror of the EOS PDF, UL Prospector and SpecialChem were blocked, and guessed eos.info URLs returned 404. The values below are paraphrases from search summaries, so all are **UNVERIFIED**.

| Property (x,y, as built) | UNVERIFIED value | Standard |
|---|---|---|
| Part density | 0.0475 lb/in3 (1.315 +/- 0.01 g/cm3) | ISO 1183 / DIN 53466 |
| Powder bulk density | 0.43 g/cm3 | not confirmed |
| Tensile modulus | 616 +/- 22 ksi (4,250 +/- 150 MPa) | ASTM D638 |
| Tensile strength | 13.1 +/- 0.7 ksi (90 +/- 5 MPa) | ASTM D638 |
| Elongation at break | 2.8 +/- 0.2 % | not confirmed |
| Marketing maxima | up to 13.8 ksi (95 MPa) and 638 ksi (4,400 MPa) | UL Prospector listing |
| Service temperature | 240 C mechanical, 260 C electrical | UL 746B |

Source for the table: summaries citing the [EOS PEEK HP3 datasheet mirror](https://3dprinting.com/wp-content/uploads/2019/06/EOS-PEEK-HP3-Datasheet.pdf) and [UL Prospector](https://betaplastics.ulprospector.com/plastics/en/datasheet/252321/eos-peek-hp3), neither fetched. Flexural modulus and strength, HDT at 1.8 MPa, Tg and melting point were not found in any result, and the datasheet revision date ("2008") is also unconfirmed. Generic PEEK Tg and Tm figures are not sourced here and should not be cited.

For a stiffness-governed flap the modulus matters most, and the 2.8 % elongation, if confirmed, says the material is brittle: design to low strain. On orientation, a search summary quotes Ghita et al. (Exeter, EOSINT P800, HP3) as seeing "a drop of nearly 50% in the tensile strength" in Z-built specimens, with XY about 10 % below injection moulding ([Exeter repository](https://ore.exeter.ac.uk/repository/bitstream/handle/10871/124269/Manuscript%20with%20corrections.pdf?sequence=1), not fetched). A Berretta thesis summary reports about 17 % tensile loss for used-powder blends ([Exeter thesis](https://ore.exeter.ac.uk/repository/bitstream/handle/10871/19987/Manuscript-Final-Berretta%20S%202016.pdf?sequence=1), not fetched). Provisionally, load the flap in the XY plane and treat Z as roughly half of XY strength, until the PDF is obtained. No fatigue (S-N) data for SLS PEEK HP3 was found.

## Fatigue: one checked PA12 source, nothing checked for PA11, GF or CF

The single content-checked fatigue source is a study of EOS Formiga P110 PA2200 (PA12) specimens (ISO 527-based, 6 mm square section, 12 mm gauge), tested fully reversed (R=-1) at 5 Hz over a 5-70 MPa amplitude range ([PMC11125166](https://pmc.ncbi.nlm.nih.gov/articles/PMC11125166/)). It reports an endurance limit "at about 10 MPa" (1,450 psi) for the weaker parameter sets, 18 MPa (2,610 psi) for optimized parameters at 20 C ambient, 12 MPa (1,740 psi) at 40 C, and 26 MPa (3,770 psi) at 0 C with active cooling; static tensile strength was 56.4 MPa (8,180 psi). Three caveats limit its use. The text ties no cycle count to the "limit" (values must be read off figures), so no S-N value at 1e6 or 1e7 cycles exists in this dataset. Orientation is only given as "in the build direction". The tool's extraction of the quotes was not independently re-read. The temperature sensitivity is large: the limit drops about 33 % from 20 C to 40 C, so any self-heating matters, and 5 Hz or lower is the only frequency regime verified. These are coupon values with no notch, thin-section or knockdown factors, so a conservative preliminary allowable for unfilled SLS PA12 is on the order of 1,450 psi (10 MPa) amplitude at room temperature (my inference, not a source value).

Everything else is **UNVERIFIED** (search snippet only, page not fetched). Munguia and Dalgarno (Rapid Prototyping Journal, 2014; [Emerald](https://www.emeraldinsight.com/insight/content/doi/10.1108/RPJ-07-2012-0064/full/html)) reportedly found rotating-bending lives above 1 million cycles below 20 MPa (2,900 psi), with an endurance limit near 15 MPa (2,180 psi) independent of build orientation. TA Instruments note EF037 ([PDF](https://www.tainstruments.com/pdf/literature/EF037.pdf)) tested laser-sintered PA11 and PA12 at 25 Hz, R=0.1, with maximum stresses of 25-40 MPa (3,630-5,800 psi), but no endurance value was seen. Van Hooreweder and Kruth (CIRP Annals 2014; [KU Leuven](https://lirias.kuleuven.be/bitstream/123456789/430948/2/BVH_Paper_CIRP2014_OA.pdf)) reportedly saw a fatigue limit in the 1e4-1e6 range, SLSz within about 4 MPa of SLSx, and adiabatic self-heating without cooling. For PA11, the fetched [PMC8271651](https://pmc.ncbi.nlm.nih.gov/articles/PMC8271651) contains no fatigue data; it only cites a paper on monotonic and fatigue response of SLS PA11 versus PA12 that was not retrieved. For glass-filled PA12, De Coninck et al. (PA 3200 GF, about 15.5 vol% glass beads; [KU Leuven](https://lirias.kuleuven.be/bitstream/20.500.12942/709273/2/DeConinck_Hellen_PA12GF.pdf)) reportedly found "increased stiffness but decreased fatigue life" versus unfilled. The fetched [MDPI 8(2):64](https://www.mdpi.com/2504-4494/8/2/64) corroborates the direction ("a significant adverse impact of the glass beads on the fatigue performance"), but holds no numbers. For carbon-filled PA12, no fatigue source was found at all. No 1e8-cycle, notch-factor or verified orientation data exist in the notes.

## Dry wear against steel: one checked glass-bead dataset, relative-only for carbon

All pin-on-disc results below used a stainless-steel disc, dry, at about 580 psi (4 MPa) apparent pressure, 50 N (11.2 lbf) load and 49 fpm (0.25 m/s), for 45 min. That gives PV of about 1 MPa-m/s (about 28,600 psi-fpm, my calculation). The checked absolute data are for PA 3200 GF, which is glass **beads**, not fibres ([Gadelmoula and Aldahash, Polymers 2023, 15(5):1268](https://pmc.ncbi.nlm.nih.gov/articles/PMC10007415/)).

| Build orientation (GF-PA12) | COF | Specific wear rate, mm3/N-m (in3/lbf-ft, calc) |
|---|---|---|
| X | 0.3301 | 1.54e-5 (1.3e-9) |
| Y | 0.3369 | 1.73e-5 (1.4e-9) |
| Z | 0.3299 | 2.59e-5 (2.1e-9) |
| XY | 0.3435 | 1.61e-5 (1.3e-9) |
| YZ | 0.3199 | 2.22e-5 (1.8e-9) |

Layers perpendicular to the sliding plane wore least; Z wore about 68 % more than X (paper's abstract says 48 %, derivation not shown). For CF-PA12, the same group reports COF "about 25% lower than that of pure PA12" and wear resistance up "15-40% depending on the build orientation" ([Polymers 15(15):3187](https://pmc.ncbi.nlm.nih.gov/articles/PMC10421030/)); the absolute values sit in Figure 7, an image the text does not transcribe, so no absolute neat-PA12 or CF-PA12 number is available. A graphite/CF/PA12 hybrid shows a steady-state COF of about 0.26 ([PMC10575170](https://pmc.ncbi.nlm.nih.gov/articles/PMC10575170/)), a different material, so it is indicative only. Orientation trends conflict between GF (Z worst) and the hybrid (Z best), so do not generalise them.

On PV limits, **no published dry PV limit for SLS PA12, CF-PA12 or GF-PA12 was found.** Simonovic et al. ([Lubricants 14(1):31](https://www.mdpi.com/2075-4442/14/1/31)) tested PA 3200 GF journal bearings (20 mm bore) against a polished stainless sleeve at three regimes: 1 MPa at 1 m/s (PV 1), 0.75 MPa at 0.75 m/s (PV 0.5625) and 0.5 MPa at 0.5 m/s (PV 0.25). COF peaked at 0.17-0.19 and settled to 0.096-0.125, much lower than the pin-on-disc 0.33, and lubrication state was not confirmed. Wear values are in an image; only the ranking (Regime II lowest, III highest) is in text. Runs were under about 1 h and the paper has an internal time inconsistency (2 h in text versus 3,600 s in table), so these are tested regimes, not proven life limits. Solid lubricants reportedly cut PA12 COF and wear by up to 50 % and 78 % ([Wear study](https://eprints.whiterose.ac.uk/202329/7/1-s2.0-S0043164823002569-main.pdf), UNVERIFIED, not fetched). For a 0.08-0.12 in (2-3 mm) steel pin the contact is a small-area pin-in-bore, so local pressure will exceed these flat-contact figures, and no fretting or oscillating-wear data was found. For a hinge or cam pin, the practical reading is that bare SLS PA12 against steel is untested at design conditions, and a bushing or lubricated or inserted bearing surface is the safer choice.

## Blocked and unreachable sources

The following hosts could not be reached from this session. Hosts marked DNS failed to resolve; the others failed as noted.

| Host | Failure | Needed for |
|---|---|---|
| betaplastics.ulprospector.com, metals.ulprospector.com | DNS blocked | HP3 datasheet |
| specialchem.com | DNS blocked | HP3 datasheet |
| 3dprinting.com (EOS PDF mirror) | blocked, not fetched | HP3 datasheet |
| research.birmingham.ac.uk | DNS blocked | HP3 mechanicals |
| core.ac.uk | DNS blocked | HP3 papers |
| ore.exeter.ac.uk | DNS blocked | HP3 Z-direction |
| eos.info (guessed URLs) | 404, not a network block | HP3 datasheet |
| pmc.ncbi.nlm.nih.gov | reCAPTCHA wall in the HP3 search only; other PMC pages fetched | HP3 paper |
| etheses.whiterose.ac.uk, eprints.whiterose.ac.uk | DNS blocked | Amel thesis, wear study |
| tainstruments.com | DNS blocked | PA11/PA12 fatigue note |
| emeraldinsight.com | DNS blocked | Munguia and Dalgarno |
| cambridge (host not named in notes) | DNS blocked | fatigue |
| koreascience.or.kr | DNS blocked | self-heating |
| unipd, unitn, edp-open, ncl, utexas, nlr (exact hostnames not recorded) | DNS blocked | fatigue |
| Springer and Nature | redirect to login | fatigue |
| lirias.kuleuven.be, KU Leuven IRIS | blocked by the brief | CIRP 2014, PA12-GF fatigue |
| curbellplastics.com | not fetched, snippet only | nylon PV context |

Fetched successfully: PMC11125166 (also mdpi.com 2073-4360/16/10/1366, the same paper), PMC8271651, mdpi.com 2504-4494/8/2/64, PMC10007415, PMC10421030, PMC10575170 and mdpi.com 2075-4442/14/1/31.

## Conclusion

The practical shortfall is sharpest where the flap is most sensitive. Stiffness governs, yet no verified modulus exists for PEEK HP3, and no fatigue or wear data exist for the carbon-filled grade that would most plausibly be chosen. The one robust, checked trend is that PA12 fatigue limits swing by a factor of about 2.6 (10 to 26 MPa) with process parameters and ambient temperature, which suggests cooling and thermal environment near the EDF nozzle will outweigh the choice between neat and filled grades.

Closing the gaps needs only a few items: the EOS PEEK HP3 PDF and vendor PA12/PA11/CF/GF datasheets supplied locally or the hosts above allowed, the PA11 versus PA12 SLS fatigue paper, the S-N figures from PMC11125166, and digitised Figure 7 of the CF-PA12 wear paper. Until then, design to the conservative 1,450 psi (10 MPa) amplitude figure for PA12 and test pin joints physically.
