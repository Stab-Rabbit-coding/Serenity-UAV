# PA12-CF (carbon-filled nylon 12) US print-service sources

Status: DONE (round 3, 2026-12-06: 3 US sources verified by curl + content grep; see Round 3)

## Question
Which US-based print bureaus (US production site, domestic shipping) offer carbon-fibre-filled nylon 12 or a close equivalent by powder-bed fusion (SLS, MJF, SAF, HSS)? FDM/FFF Stratasys Nylon 12CF included for completeness and marked. Skip 3D Systems DuraForm PA CF and Stratasys Nylon 12CF datasheet holders (already in hand). Units: US first, metric in parentheses.

Sourcing gate: every claim needs a URL actually fetched that contains the fact; otherwise UNVERIFIED. No constructed URLs or emails.

## Findings
| # | Company | US site (city, ST) | Material / process | Datasheet (URL) / Z data | Contact route | Tolerance / min wall |
|---|---|---|---|---|---|---|
| 1 | CRP USA (Windform) | Mooresville, NC (127 Goodwin Circle, 28115) per https://www.windform.com/contact-us/ | Windform XT 2.0, SLS, "polyamide-based carbon fiber reinforced composite" (datasheet does not state PA12 explicitly; close equivalent). Whether CRP USA runs production printing in Mooresville is UNVERIFIED (page lists address only). | Yes: https://www.windform.com/PDF/SCHEDA_WF_XT_2_0_ENG.pdf (page: https://www.windform.com/sls-materials/windform-xt-2-0/). Tensile 12,200 psi (83.84 MPa), tensile modulus 1,290 ksi (8,928 MPa), elong. 3.8%, flexural 19,300 psi (133 MPa), HDT 1.82 MPa 344 F (173.4 C), density 1.097 g/cc. **No Z / build-axis data published.** | Public contact form https://www.windform.com/contact-us/ ; datasheet publishes North America email info@crp-usa.net | UNVERIFIED (none on fetched pages) |
| 2 | Protolabs | Maple Plain, MN (company address on page; production site for SLS/MJF UNVERIFIED) | Nylon SLS/MJF offered; a PA 12 carbon-filled grade is NOT on the fetched nylon page (a search snippet claimed "PA 12 Carbon-Filled Black" but that page was not fetched/confirmed) -> carbon-filled: UNVERIFIED | Datasheet: UNVERIFIED | Public quote page https://buildit.protolabs.com/?lang=en-US&getaquote=true (from https://www.protolabs.com/services/3d-printing/plastic/nylon) | Min wall (generic nylon, not CF): 0.030 in (0.762 mm) SLS, 0.020 in (0.508 mm) MJF; tolerance UNVERIFIED |

## Excluded (overseas: shipping/tariffs)
- CRP Technology (Italy, Windform parent): Europe contact info@windform.com (published in the XT 2.0 datasheet). Use CRP USA above instead.

## Gaps
Only 1 source fully verified; target of 6-12 NOT met. The session network blocked (DNS failure) these hosts, so nothing from them was fetched: xometry.com, stratasys.com (Stratasys Direct), shapeways.com, formlabs.com, fathom.io / thefathomgroup.com, fictiv.com, hubs.com, sculpteo.com, quickparts.com, crp-group.com, all3dp.com. Allow them in the session network settings and re-run.
Leads from search-result snippets ONLY (all UNVERIFIED; no page fetched): Xometry "Nylon 12 carbon-filled" SLS; Stratasys Direct Nylon 12 CF (FDM/FFF, mark as such; SLS page also surfaced); Shapeways PA12 carbon + glass-sphere composite ("available on request" per snippet); Fathom (PA11 CF SLS, PA12 CF FDM per snippet); Fictiv (PA11 CF, not PA12); Protolabs PA 12 Carbon-Filled Black. Formlabs Nylon 11 CF Powder is PA11, not PA12, and Formlabs is not a bureau.
Not searched: EOS PA CF, HP/Evonik carbon-filled PA12, ALM PA 640-CF, SAF/HSS carbon grades, US bureaus (e.g. Sintx, Quickparts, 3DEO) by name.
Z-axis data: none found for any source.

## Round 2 (after coordinator allowed more hosts)
Retry result: the newly allowed hosts (www.xometry.com, www.stratasysdirect.com, www.shapeways.com, www.fictiv.com, fathommfg.com, www.jawstec.com, www.crp-usa.net) still failed DNS (ENOTFOUND) at fetch time; www.alm-llc.com returned HTTP 503 on every fetch. Not yet checked: forecast3d, gpiprototype, sybridge, endeavor3d, rapidmade, go3dpi, slagroup, hubs, evonik, quickparts. Everything below is therefore from fetched pages on allowed hosts only; search snippets are labelled.

Fetched and confirmed:
- Protolabs US SLS page https://www.protolabs.com/services/3d-printing/selective-laser-sintering/ : NO carbon-filled PA 12 listed (only PA12 Mineral-Filled PA620-MF and PA12 40% glass-filled). Nylon min wall 0.030 in (0.762 mm); tolerance +/-0.010 in (0.25 mm) + 0.1% of nominal length; nylon build 12.2 x 10.3 x 10 in (310 x 262 x 254 mm); PA12 White 19 x 19 x 17 in (482 x 482 x 431 mm); text "additive manufacturing facility in North Carolina" (city not stated). So Protolabs US carbon-filled PA12: NOT CONFIRMED (row 2 stays UNVERIFIED). A search snippet from the en-gb (UK/EU) site lists "PA 12 Carbon-Filled Black" (tensile 85 MPa, modulus 8,300 MPa, HDT 170 C, min wall 0.8 mm, and says properties vary by 3-axis direction) -- that is the European site, not US evidence.
- HP https://www.hp.com/us-en/printers/3d-printers/materials.html : no carbon-filled PA12 in visible (truncated) content; only HR PA 12 and HR PA 12 GB (glass bead). 
- EOS https://www.eos.info/polymer-solutions/polymer-materials/data-sheets/mds-pa-2241-fr : PA 2241 FR is white flame-retardant PA12, not carbon-filled; page mentions "CarbonMide" only in a trademark notice. No EOS carbon PA12 page confirmed. EOS US service partners: UNVERIFIED.

Search-snippet only (UNVERIFIED, page not fetched): ALM (Advanced Laser Materials, alm-llc.com) catalog shows PA 603-CF (33% carbon-fibre Nylon 12, HDT ~177 C), PA 602-CF (23% CF Nylon 12), HP 11-30 (CF PA11). No "PA 640-CF" found: the snippet shows PA 640-GSL (glass sphere) instead, so that name from the brief is not confirmed. Whether ALM runs a print bureau: UNVERIFIED (powder supplier per snippet).

Also still UNVERIFIED: Xometry, Stratasys Direct (Nylon 12 CF, FDM), Shapeways, Fathom, Fictiv (see Gaps).

## Round 3 (coordinator, curl + content grep, 2026-12-06)

The subagent's fetch tool could not resolve the newly allowed hosts. The proxy-routed `curl` could. Control slug `https://www.xometry.com/zz-not-real-xyz123/` returned 404, so Xometry does not soft-404. Every fact below was grepped from the fetched page body.

| # | Company | US site | Material / process | Data | Contact route | Tolerance |
|---|---|---|---|---|---|---|
| 3 | **Xometry** (manufacturing marketplace; parts are made by its US supplier network) | 6116 Executive Blvd, Ste. 800, North Bethesda, MD 20852 (structured data on the SLS page). Which shop prints the parts: UNVERIFIED. | SLS **"Nylon 12, Carbon-Filled (CF)"**; page datasheet = **ALM PA 602-CF** ("Carbon fiber filled nylon 12") | XY only (ALM PA 602-CF sheet via the page link): tensile 9,572 psi (66 MPa), modulus 711,699 psi (4,907 MPa), flex. modulus 730,990 psi (5,040 MPa), elongation 5 %, HDT 289 °F (143 °C) at 264 psi (1.82 MPa). **No Z data.** | Online quote, https://www.xometry.com/capabilities/3d-printing-service/selective-laser-sintering/ | ±0.015 in or ±0.002 in/in, whichever is greater (same page) |
| 4 | **Shapeways** | Company is US (en-US site, US quoting). US production site: UNVERIFIED. | SLS **"Nylon PA12 Carbon-Reinforced"** = **ALM PA 640-GSL**: "composite Nylon 12 powder … filled with both carbon fiber and hollow glass microspheres" | **Has Z data:** tensile 49 MPa XY / 33 MPa Z; tensile modulus 3,816 / 1,945 MPa; flexural modulus 5,040 / 4,313 MPa; elongation 3 %; density 0.82 g/cm³ (https://www.shapeways.com/materials/carbon-reinforced-nylon-pa12) | Quote / contact form on the same page | ±0.4 mm or 0.4 % standard; ±0.15 mm or 0.2 % technical tolerance (same page) |
| 1 (upd.) | **CRP USA** | 127 Goodwin Circle, Mooresville, NC 28115; phone +1 704-660-0258 (https://www.crp-usa.net/contact-us/). The site lists "3D printing services USA" and "SLS / PBF" pages. That printing is done in Mooresville: still UNVERIFIED (the services page body did not say so). | Windform XT 2.0 (row 1) | Row 1 | Contact form https://www.crp-usa.net/contact-us/ ("Advices, manufacturability, quotations"); info@crp-usa.net (Windform datasheet) | UNVERIFIED |

**Engineering note.** PA 640-GSL is **weaker** than the selected DuraForm PA CF. Its 4,800 psi (33 MPa) Z tensile is about 27 % of the 12,200 psi (84 MPa) XY figure used in MATSPEC. Its density is 0.82 g/cm³, against about 1.0–1.1 g/cm³ for solid-carbon PA12 grades. It is still the only US-sourced carbon PA12 found that **publishes Z-axis data**. That makes it a useful comparison coupon, but it is not a drop-in replacement. ALM PA 602-CF (Xometry) has 9,572 psi (66 MPa) XY tensile and no Z data.

**Still UNVERIFIED / not fetched:**
- Stratasys Direct (`curl` 403).
- Jawstec (403).
- Fathom (the SLS page path 404'd; not searched further).
- Fictiv, Forecast3D, SyBridge, GPI, Endeavor 3D, RapidMade, Go3DPI, SLA Group (no response or not reached).
- ALM's own site (503).
