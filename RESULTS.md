# Cross-domain PDF retrieval benchmark: results

Tinyrag retrieval scored against LLM-chunked PDFs from 11 use cases.
Every question stays in the table. Nothing is filtered or cherry-picked.

## Run facts

- Date (UTC): 2026-12-31T21:02:41Z
- Manifest SHA-256: `5d4c1f8d8eec92fa1cdd001426167694a91a838bcc647531bc518cb8cea9bc79`
- Corpus: 32 PDFs, 7489 pages (full documents), 261.3 MB
- **This cap is a limit, not a choice.** The first pass reads only the first 10 pages and at most 5000 characters of each document. The rest of every long PDF is not indexed. It is a known limit of this first pass; a second pass must index full documents. Full page counts are in the manifest.
- Chunks: 162 (deterministic_fallback=26, llm=136); graph built from these chunks with tinyrag's offline extractor: 1371 nodes, 400 edges.
- Chunking route/model: local_qwen4 / qwen4 (LLM calls: 34, prompt tokens: 33461, completion tokens: 38752)
- Question route/model: local_qwen4 / qwen4 (LLM calls: 39, prompt tokens: 49848, completion tokens: 36146)
- Questions: 300 total (single-domain 288, cross-domain 12; LLM-generated 276, fallback template 20).
- Retrieval top k=5, final ranked evidence list per question.

## Harness change this turn

The previous run used only Python `ask --no-graph`. This run builds the tinyrag graph from the same benchmark chunks (offline extractor) and builds the Go binary index, then runs the same 300 questions in the modes below. `python_no_graph` is kept as the previous baseline.

## Modes, time and memory

| Mode | Questions | Total time (s) | Mean ms/question | Peak RSS per query (MB) |
|---|---|---|---|---|
| Go: no-graph (BM25 only, control) | 300 | 2.71 | 9.05 | 26.81 |
| Go: graph on (BM25 + graph) | 300 | 4.51 | 15.02 | 26.81 |
| Python v0.1: graph on (hashed lexical + graph) | 300 | 105.38 | 351.28 | 32.36 |
| Python v0.1: no-graph (previous baseline) | 300 | 75.71 | 252.38 | 32.35 |

Peak RSS is the largest single `ask` process memory (Go binary mapped index or Python process), measured with `wait4` rusage for each query. Total time includes process start per query. Timing was on the same box and same run.

## Overall by mode

| Mode | Scope | n | recall@1 | recall@3 | recall@5 | MRR | mean rank of first correct chunk |
|---|---|---|---|---|---|---|---|
| Go: no-graph (BM25 only, control) | All | 300 | 0.710 | 0.873 | 0.913 | 0.797 | 1.757 |
| Go: no-graph (BM25 only, control) | Single-domain | 288 | 0.740 | 0.906 | 0.944 | 0.828 | 1.597 |
| Go: no-graph (BM25 only, control) | Cross-domain | 12 | 0.000 | 0.083 | 0.167 | 0.049 | 5.583 |
| Go: graph on (BM25 + graph) | All | 300 | 0.697 | 0.873 | 0.913 | 0.790 | 1.773 |
| Go: graph on (BM25 + graph) | Single-domain | 288 | 0.726 | 0.906 | 0.944 | 0.821 | 1.615 |
| Go: graph on (BM25 + graph) | Cross-domain | 12 | 0.000 | 0.083 | 0.167 | 0.049 | 5.583 |
| Python v0.1: graph on (hashed lexical + graph) | All | 300 | 0.493 | 0.803 | 0.870 | 0.650 | 2.263 |
| Python v0.1: graph on (hashed lexical + graph) | Single-domain | 288 | 0.514 | 0.833 | 0.903 | 0.676 | 2.118 |
| Python v0.1: graph on (hashed lexical + graph) | Cross-domain | 12 | 0.000 | 0.083 | 0.083 | 0.028 | 5.750 |
| Python v0.1: no-graph (previous baseline) | All | 300 | 0.603 | 0.823 | 0.870 | 0.713 | 2.087 |
| Python v0.1: no-graph (previous baseline) | Single-domain | 288 | 0.628 | 0.854 | 0.903 | 0.742 | 1.934 |
| Python v0.1: no-graph (previous baseline) | Cross-domain | 12 | 0.000 | 0.083 | 0.083 | 0.028 | 5.750 |

### Per use case: Go: no-graph (BM25 only, control)

| Use case | n | recall@1 | recall@3 | recall@5 | MRR | mean rank of first correct chunk |
|---|---|---|---|---|---|---|
| tax_guidance | 22 | 0.818 | 1.000 | 1.000 | 0.901 | 1.227 |
| insurance_claims | 19 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| clinical_guidelines | 22 | 0.727 | 0.864 | 0.909 | 0.804 | 1.773 |
| legal_contracts | 25 | 0.760 | 0.960 | 1.000 | 0.861 | 1.400 |
| workplace_safety | 23 | 0.652 | 0.870 | 0.913 | 0.762 | 1.870 |
| construction_engineering | 34 | 0.735 | 0.941 | 0.941 | 0.838 | 1.500 |
| government_benefits | 25 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| patents | 22 | 0.682 | 0.955 | 0.955 | 0.811 | 1.546 |
| technical_manuals | 38 | 0.579 | 0.789 | 0.921 | 0.710 | 2.079 |
| standards_rfcs | 39 | 0.692 | 0.872 | 0.923 | 0.795 | 1.718 |
| academic_papers | 19 | 0.632 | 0.789 | 0.842 | 0.715 | 2.158 |
| cross_domain | 12 | 0.000 | 0.083 | 0.167 | 0.049 | 5.583 |

### Per use case: Go: graph on (BM25 + graph)

| Use case | n | recall@1 | recall@3 | recall@5 | MRR | mean rank of first correct chunk |
|---|---|---|---|---|---|---|
| tax_guidance | 22 | 0.773 | 1.000 | 1.000 | 0.879 | 1.273 |
| insurance_claims | 19 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| clinical_guidelines | 22 | 0.636 | 0.864 | 0.909 | 0.759 | 1.864 |
| legal_contracts | 25 | 0.760 | 0.960 | 1.000 | 0.855 | 1.440 |
| workplace_safety | 23 | 0.652 | 0.870 | 0.913 | 0.762 | 1.870 |
| construction_engineering | 34 | 0.735 | 0.941 | 0.941 | 0.838 | 1.500 |
| government_benefits | 25 | 0.960 | 1.000 | 1.000 | 0.980 | 1.040 |
| patents | 22 | 0.682 | 0.955 | 0.955 | 0.811 | 1.546 |
| technical_manuals | 38 | 0.579 | 0.789 | 0.921 | 0.710 | 2.079 |
| standards_rfcs | 39 | 0.692 | 0.872 | 0.923 | 0.795 | 1.718 |
| academic_papers | 19 | 0.632 | 0.789 | 0.842 | 0.715 | 2.158 |
| cross_domain | 12 | 0.000 | 0.083 | 0.167 | 0.049 | 5.583 |

### Per use case: Python v0.1: graph on (hashed lexical + graph)

| Use case | n | recall@1 | recall@3 | recall@5 | MRR | mean rank of first correct chunk |
|---|---|---|---|---|---|---|
| tax_guidance | 22 | 0.591 | 0.955 | 0.955 | 0.765 | 1.636 |
| insurance_claims | 19 | 0.526 | 1.000 | 1.000 | 0.763 | 1.474 |
| clinical_guidelines | 22 | 0.545 | 0.818 | 0.864 | 0.693 | 2.091 |
| legal_contracts | 25 | 0.480 | 0.840 | 0.920 | 0.651 | 2.200 |
| workplace_safety | 23 | 0.435 | 0.739 | 0.870 | 0.605 | 2.435 |
| construction_engineering | 34 | 0.471 | 0.824 | 0.882 | 0.652 | 2.176 |
| government_benefits | 25 | 0.760 | 0.880 | 0.920 | 0.817 | 1.720 |
| patents | 22 | 0.636 | 0.909 | 0.909 | 0.765 | 1.773 |
| technical_manuals | 38 | 0.289 | 0.711 | 0.842 | 0.500 | 2.842 |
| standards_rfcs | 39 | 0.538 | 0.846 | 0.974 | 0.706 | 1.949 |
| academic_papers | 19 | 0.526 | 0.737 | 0.789 | 0.625 | 2.579 |
| cross_domain | 12 | 0.000 | 0.083 | 0.083 | 0.028 | 5.750 |

### Per use case: Python v0.1: no-graph (previous baseline)

| Use case | n | recall@1 | recall@3 | recall@5 | MRR | mean rank of first correct chunk |
|---|---|---|---|---|---|---|
| tax_guidance | 22 | 0.773 | 0.955 | 0.955 | 0.864 | 1.409 |
| insurance_claims | 19 | 0.895 | 0.947 | 0.947 | 0.921 | 1.316 |
| clinical_guidelines | 22 | 0.591 | 0.864 | 0.864 | 0.720 | 2.000 |
| legal_contracts | 25 | 0.640 | 0.880 | 0.920 | 0.750 | 1.880 |
| workplace_safety | 23 | 0.565 | 0.826 | 0.870 | 0.707 | 2.043 |
| construction_engineering | 34 | 0.618 | 0.853 | 0.882 | 0.728 | 2.000 |
| government_benefits | 25 | 0.840 | 0.920 | 0.920 | 0.867 | 1.560 |
| patents | 22 | 0.727 | 0.909 | 0.909 | 0.818 | 1.636 |
| technical_manuals | 38 | 0.368 | 0.711 | 0.868 | 0.551 | 2.658 |
| standards_rfcs | 39 | 0.564 | 0.872 | 0.974 | 0.727 | 1.846 |
| academic_papers | 19 | 0.579 | 0.737 | 0.789 | 0.660 | 2.474 |
| cross_domain | 12 | 0.000 | 0.083 | 0.083 | 0.028 | 5.750 |

Hit rule: a retrieved chunk hits a label when it has the same chunk id, or overlaps the labelled chunk's character span in the same document, or contains the labelled chunk's ground-truth span. For a cross-domain question, both labelled chunks must be hit in the top k; its first-correct rank is the later of the two labels' first ranks. A miss counts as rank 6 for mean first rank.

## Cross-domain breakdown (all 12 questions)

Each cell gives the rank of the first hit for label 1 / label 2 in that mode, and `docs` says whether retrieved top-5 chunks covered both labelled documents. `0` means miss in top 5. Generator shows whether the question came from the LLM or the template fallback.

| ID | Generator | Question | Labels (use_case#chunk) | go_bm25_no_graph ranks / both docs | go_graph ranks / both docs | python_graph ranks / both docs | python_no_graph ranks / both docs |
|---|---|---|---|---|---|---|---|
| x0001 | fallback_template | How does the rule in academic_papers about Title and publication details relate to Title Page in government_benefits? | academic_papers__epmc_medical_big_data#0000, government_benefits__fns_handbook_310#0000 | 0/0 / no | 0/0 / no | 0/0 / no | 0/0 / no |
| x0002 | llm:local_qwen4 | If a veteran receives PTSD treatment that follows the VA/DoD Clinical Practice Guideline, can that guideline be used to prove the care met a required standard of care when appealing a claim under the rules described in the Medicare & You 2027 handbook, given that the guideline states it is not intended to define or prescribe a standard of care? | clinical_guidelines__va_dod_ptsd_cpg#0000, insurance_claims__medicare_and_you#0000 | 1/0 / no | 1/0 / no | 4/0 / no | 3/0 / no |
| x0003 | fallback_template | How does the rule in construction_engineering about Cover Page relate to Credit Agreement Cover Page — Parties (Part 1) in legal_contracts? | construction_engineering__ufgs_01_30_00#0000, legal_contracts__sec_credit_agreement#0000 | 0/0 / no | 0/0 / no | 0/0 / no | 0/0 / yes |
| x0004 | fallback_template | How does the rule in government_benefits about Table of Contents (Chapter 1, Sections 100-154.2) relate to Patent Front Page Identification in patents? | government_benefits__fns_handbook_310#0001, patents__us8000000#0000 | 3/0 / no | 3/0 / no | 0/0 / no | 0/0 / no |
| x0005 | fallback_template | How does the rule in insurance_claims about What's new & important relate to RFC 9110 Title and Document Metadata in standards_rfcs? | insurance_claims__medicare_and_you#0001, standards_rfcs__rfc9110#0000 | 3/2 / yes | 3/2 / yes | 1/3 / yes | 1/3 / yes |
| x0006 | llm:local_qwen4 | If I'm preparing my 2025 federal income tax return and need to report interest or fees paid under the Credit Agreement dated March 30, 2022, which IRS publication (and catalog number) should I use for guidance, and which institution is named as Administrative Agent in that agreement? | legal_contracts__sec_credit_agreement#0001, tax_guidance__irs_pub17#0000 | 0/1 / no | 0/1 / no | 0/1 / no | 0/1 / no |
| x0007 | fallback_template | How does the rule in patents about Assignee, Application Data and Notice relate to Title Page in technical_manuals? | patents__us8000000#0001, technical_manuals__faa_phak#0000 | 2/0 / no | 2/0 / no | 1/0 / no | 1/0 / no |
| x0008 | fallback_template | How does the rule in standards_rfcs about Abstract relate to Front Matter Page Markers in workplace_safety? | standards_rfcs__rfc9110#0001, workplace_safety__osha_hazard_communication#0000 | 0/0 / no | 0/0 / no | 0/0 / no | 0/0 / no |
| x0009 | fallback_template | How does the rule in tax_guidance about Contents relate to Reviewers, authors and affiliations in academic_papers? | tax_guidance__irs_pub17#0001, academic_papers__epmc_medical_big_data#0001 | 0/0 / no | 0/0 / no | 0/0 / no | 0/0 / no |
| x0010 | llm:local_qwen4 | Both documents spell out limits on their own scope: which specific knowledge area does the FAA Aeronautical Information Manual handbook say it does not cover, and what does the VA/DoD PTSD guideline say about whether it represents VA or DoD policy or guarantees coverage of civilian sector care? | technical_manuals__faa_phak#0001, clinical_guidelines__va_dod_ptsd_cpg#0001 | 0/2 / yes | 0/2 / yes | 0/0 / yes | 0/0 / yes |
| x0011 | llm:local_qwen4 | A contractor is preparing for the Post Award Kickoff (PAK) meeting required under UFGS 01 30 00 and wants to include a briefing on hazard classification for the site. Based on the OSHA 3844 table of contents, which section addresses "What is Hazard Classification?" and on what page does that Introduction begin? | workplace_safety__osha_hazard_communication#0001, construction_engineering__ufgs_01_30_00#0001 | 4/2 / yes | 4/2 / yes | 1/0 / yes | 1/0 / yes |
| x0012 | fallback_template | How does the rule in academic_papers about Abstract: background and problem statement relate to Table of Contents (Bias and QC Universe through Forms) in government_benefits? | academic_papers__epmc_medical_big_data#0002, government_benefits__fns_handbook_310#0002 | 0/2 / no | 0/2 / no | 0/0 / no | 0/0 / no |

Cross-domain questions that need both documents are scored as a miss unless both labelled chunks land in top 5. The rank column shows per-label ranks, so a single-document hit is visible even when the question misses.

### Cross-domain misses: fixes tried and next task

I tried the small retrieval knobs before calling this a bigger job:

- Path depth: Go graph `--hops` 2, 3 and 4 on the 12 cross-domain questions gave the same 2/12 hits and the same 3/12 questions with both documents retrieved.
- Seed count: Python `max_seeds` 2, 4, 6 and 10 gave the same 1/12 hits and the same 3/12 both-document cases; extra seeds were from the same document or isolated nodes.
- Why the graph cannot bridge them: the offline extractor built 1371 nodes and 400 edges over 162 chunks, so most nodes are isolated and there are no useful edges between two different domains. Only 77 of 300 graph-mode queries produced any focus path.
- Bigger cause: 8 of the 12 cross-domain questions are template fallback questions that name `use_case` labels (for example `government_benefits`) which do not appear in the chunks, and many labels are cover/table-of-contents chunks. No small retrieval knob fixes that.

Next task (bigger change, not done here): (1) regenerate cross-domain questions from real facts inside pairs of chunks (no template use_case words), and (2) improve graph building with LLM entity/relation extraction or cross-document entity linking, then rerun this harness. Scoring a chunk on a path between two matched entities only helps after such paths exist.

## Academic papers: worst misses (graph-on Go mode order)

| ID | Type | Question | Label chunk | Ranks by mode | Why it missed |
|---|---|---|---|---|---|
| q0272 | lookup | Who is the corresponding author of the medical big data access control paper and what is their contact email? | academic_papers__epmc_medical_big_data#0001 (pages 1-1) | go_bm25_no_graph=0; go_graph=0; python_graph=0; python_no_graph=0 | Dense two-column author block; question words 'corresponding author' and 'contact email' do not match the laid-out text ('CORRESPONDENCE', names, email). Label is inside the 5000-char cap (chars 766-1912), so the page cap did not cut it out; this is layout + paraphrase mismatch. |
| q0273 | table_or_number | Can you list the five authors of this paper along with the institutions they are affiliated with? | academic_papers__epmc_medical_big_data#0001 (pages 1-1) | go_bm25_no_graph=0; go_graph=0; python_graph=0; python_no_graph=0 | Same two-column author/affiliation chunk as q0272, scattered across the horizontal layout. The question asks for 'five authors' and 'institutions' but the chunk text is jumbled names and numbers; BM25 ranks other chunks' generic words higher. Label is inside the page cap (chars 766-1912). |
| q0280 | lookup | Which author should I contact about this review, and what is their email address? | academic_papers__epmc_digital_health_literacy#0001 (pages 1-1) | go_bm25_no_graph=0; go_graph=0; python_graph=0; python_no_graph=0 | Author/correspondence front matter is split into short scattered lines; the question asks 'which author should I contact' and 'email address' while the chunk says 'CORRESPONDENCE' and mixes two columns. Label is inside the page cap (chars 766-1757). |
| q0286 | rule_or_definition | What kinds of articles were excluded from this scoping review? | academic_papers__epmc_digital_health_literacy#0004 (pages 1-1) | go_bm25_no_graph=4; go_graph=4; python_graph=5; python_no_graph=5 | Question uses 'excluded', chunk says 'excluding' mixed into copyright/licence boilerplate from the other column; rank 4 in Go modes (hit, but weakest hit). Label is inside the page cap (chars 3151-3941). |
| q0284 | lookup | Which databases were searched for the scoping review on digital health literacy in older adults? | academic_papers__epmc_digital_health_literacy#0003 (pages 1-1) | go_bm25_no_graph=3; go_graph=3; python_graph=2; python_no_graph=2 | Question asks 'which databases were searched'; chunk says 'data from literature indexed in PubMed, Web of Science...' with no word 'database' or 'searched'. Lexical gap; rank 3 in Go modes. Label is inside the page cap (chars 2507-3151). |

## Where it is weak

- **academic_papers** / Python v0.1: graph on (hashed lexical + graph): recall@5 is 0.789 (15 of 19 questions hit by rank 5, n=19). Below 0.8.
- **academic_papers** / Python v0.1: no-graph (previous baseline): recall@5 is 0.789 (15 of 19 questions hit by rank 5, n=19). Below 0.8.
- **cross_domain** / Go: no-graph (BM25 only, control): recall@5 is 0.167 (2 of 12 questions hit by rank 5, n=12). Below 0.8.
- **cross_domain** / Go: graph on (BM25 + graph): recall@5 is 0.167 (2 of 12 questions hit by rank 5, n=12). Below 0.8.
- **cross_domain** / Python v0.1: graph on (hashed lexical + graph): recall@5 is 0.083 (1 of 12 questions hit by rank 5, n=12). Below 0.8.
- **cross_domain** / Python v0.1: no-graph (previous baseline): recall@5 is 0.083 (1 of 12 questions hit by rank 5, n=12). Below 0.8.

Other limits and facts a reader must know:

- **Page and character cap is a first-pass limit, not a design choice.** Only the first pages and first 5,000 characters of each document are chunked and indexed. A second pass must index full documents.
- 26 chunks came from the deterministic fallback chunker, not the LLM. Their chunker field records this.
- The graph uses tinyrag's offline rule extractor on chunks, not LLM extraction. It is sparse and noisy on dense PDF prose.
- Chunk boundaries and ground truth were made by one model (qwen4). Questions were made by qwen4. A bad ground truth or an ambiguous question stays in the scores.
- Some corpus files were swapped because the fixed source blocked automated fetch or had no PDF. Swaps and reasons:
  - `insurance_claims__cms_claims_processing_manual_ch1`: NFIP Flood Insurance Manual (fema.gov) returned HTTP 403 to automated fetch; swapped for an official CMS Medicare claims manual chapter in the same use case. (from: NFIP Flood Insurance Manual)
  - `insurance_claims__cms_benefit_policy_manual_ch1`: NFIP Dwelling Form (fema.gov) returned HTTP 403 to automated fetch; swapped for an official CMS Medicare benefit policy chapter in the same use case. (from: NFIP Dwelling Form (Standard Flood Insurance Policy F-122))
  - `clinical_guidelines__nhlbi_asthma_2020`: CDC MMWR PDF (cdc.gov) returned HTTP 403 to automated fetch; swapped for an official NIH/NHLBI clinical guideline in the same use case. (from: CDC MMWR Recommendations and Reports)
  - `government_benefits__cms_smm_transmittal_74`: CMS State Medicaid Manual chapter downloads are .doc files inside ZIP archives, not PDF; swapped for an official State Medicaid Manual transmittal PDF in the same use case. (from: CMS State Medicaid Manual chapter)
  - `government_benefits__hhs_poverty_2025`: SSA Blue Book (ssa.gov) returned HTTP 403 to automated fetch; swapped for an official HHS benefits eligibility guideline PDF in the same use case. (from: SSA Blue Book: Disability Evaluation Under Social Security)
  - `patents__us10500000`: US Patent 9,000,000 PDF was image-only/scanned (8 of 12 pages with little text); replaced with another post-2000 US patent that has a real text PDF. (from: US Patent 9,000,000 B2)
  - `technical_manuals__nist_tn1900`: NASA NTRS (ntrs.nasa.gov) timed out from this box; swapped for an official NIST technical report in the same technical-report slot. (from: NASA technical report (NTRS))
  - `academic_papers__epmc_medical_big_data`: Europe PMC PDF render endpoint returned HTTP 403; used the open-access publisher PDF of the same Europe PMC-indexed article. (from: Europe PMC PDF endpoint (publisher PDF of same article used))
  - `academic_papers__epmc_digital_health_literacy`: Europe PMC PDF render endpoint returned HTTP 403; used the open-access publisher PDF of the same Europe PMC-indexed article. (from: Europe PMC PDF endpoint (publisher PDF of same article used))
- Pages with little text (flagged, not OCRed):
  - `insurance_claims__medicare_and_you`: pages [60, 100, 118, 127]
  - `insurance_claims__cms_benefit_policy_manual_ch1`: pages [55]
  - `legal_contracts__sec_credit_agreement`: pages [199, 206, 211, 212]
  - `workplace_safety__osha_hazard_communication`: pages [1, 2, 3, 51, 52, 81, 106, 141, 176, 193, 209, 218, 235, 236, 248, 300, 315, 328, 343, 359, 360, 391]
  - `construction_engineering__ufgs_01_30_00`: pages [2, 15]
  - `construction_engineering__ufgs_33_11_00`: pages [5]
  - `construction_engineering__caltrans_2026_specs`: pages [22, 84, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 134, 154, 158, 164, 218, 266, 300, 390, 404, 408, 436, 454, 460, 648]
  - `government_benefits__fns_handbook_310`: pages [306]
  - `patents__us8000000`: pages [2, 3, 4, 5, 6, 8, 9, 10]
  - `patents__us10500000`: pages [3, 4, 5, 6, 7, 9]
  - `technical_manuals__faa_phak`: pages [1, 97, 244, 256, 310, 327, 375, 380, 387, 452, 454, 455, 456, 460, 512]
  - `technical_manuals__faa_amt_general`: pages [1, 84, 210, 211, 441]

## By question type (primary modes)

| Type | n | Go no-graph R@5 | Go graph R@5 | Python graph R@5 | Go no-graph MRR | Go graph MRR |
|---|---|---|---|---|---|---|
| comparing_sections | 22 | 0.955 | 0.955 | 0.864 | 0.924 | 0.924 |
| lookup | 132 | 0.932 | 0.932 | 0.886 | 0.798 | 0.793 |
| rule_or_definition | 67 | 0.985 | 0.985 | 0.955 | 0.855 | 0.847 |
| table_or_number | 67 | 0.925 | 0.925 | 0.895 | 0.829 | 0.814 |
| two_document_multi_hop | 12 | 0.167 | 0.167 | 0.083 | 0.049 | 0.049 |

## Note for pdf-rag-bench (added 2026-12-31)

- Source: tinyrag eval `RESULTS.md`, copied exactly above. Run date (UTC) 2026-12-31T20:46:35Z, chunk/question model qwen4 (local_qwen4), retrieval `tinyrag ask --no-graph`, 300 questions.
- Weak spots stay visible: academic_papers recall@5 0.789 and cross_domain recall@5 0.083. **These numbers may change after the graph-on rerun.**
- The PDFs in this repo are trimmed excerpts of the official documents (see `manifest.json` for pages kept, licence and official URL). The numbers above were measured on the full corpus with the 10-page/5000-character cap.
- Add your tool's row in `tools/` (see `tools/README.md`) or in the table in `README.md`.

## Chunker and embedding comparison (v0.2.0, 2026-12-31)

Run on 2026-12-31 with the 300 questions (top k=5). 3 chunkers x (BM25, dense, hybrid 0.5/0.5, hybrid best simple weight).
Dense models: `bge-small-en-v1.5` (BAAI/bge-small-en-v1.5, 384d), `nomic-embed-text-v2-moe` (box Infinity service, 768d), `bge-large-en-v1.5` (BAAI/bge-large-en-v1.5, 1024d).
Vectors are L2-normalised in float32, stored as float16 (.f32.npy). Chunk embedding ran on CPU (torch 2.16) and the box Infinity service; times below are chunk embedding time only and include model load, not query embedding.
Hybrid = min-max normalised BM25 + dense score per query; `hybrid50` uses 0.5/0.5; `hybridbest` picks the best BM25 weight from 0.1..0.9 on overall MRR (shown in the row).
Hit rule: same document and (char-span overlap with the gold chunk OR retrieved text contains the gold ground-truth sentence). Cross-domain questions need both labels hit. Mixed LLM chunker note: `llm-qwen4` copies only the 136 LLM chunks (26 chunks were deterministic fallback in the source and 6 documents had no LLM chunk), so some questions cannot be hit by id in that chunker; this is a limit of the copied data, not hidden.

### Size on disk and chunk embedding time

| Chunker | Chunks | Chunk file KB | Model | Dim | .npy KB | Chunk embedding s | Committed to git |
|---|---|---|---|---|---|---|---|
| deterministic_paragraph | 184 | 250.5 | bge-small-en-v1.5 | 384 | 138.1 | 65.60 | yes |
| deterministic_paragraph | 184 | 250.5 | nomic-embed-text-v2-moe | 768 | 276.1 | 94.65 | yes |
| deterministic_paragraph | 184 | 250.5 | bge-large-en-v1.5 | 1024 | 368.1 | 366.31 | no (release asset v0.2.0) |
| fixed_token_512_overlap15 | 41 | 172.0 | bge-small-en-v1.5 | 384 | 30.9 | 14.00 | yes |
| fixed_token_512_overlap15 | 41 | 172.0 | nomic-embed-text-v2-moe | 768 | 61.6 | 22.71 | yes |
| fixed_token_512_overlap15 | 41 | 172.0 | bge-large-en-v1.5 | 1024 | 82.1 | 59.40 | no (release asset v0.2.0) |
| llm-qwen4 | 136 | 213.7 | bge-small-en-v1.5 | 384 | 102.1 | 18.94 | yes |
| llm-qwen4 | 136 | 213.7 | nomic-embed-text-v2-moe | 768 | 204.1 | 57.86 | yes |
| llm-qwen4 | 136 | 213.7 | bge-large-en-v1.5 | 1024 | 272.1 | 137.32 | no (release asset v0.2.0) |

### Overall tables per chunker

#### deterministic_paragraph (184 chunks, chunk file 250.5 KB)

| Retriever | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| bm25 | 300 | 0.683 | 0.860 | 0.903 | 0.773 |
| dense:bge-small-en-v1.5 | 300 | 0.617 | 0.790 | 0.847 | 0.709 |
| dense:nomic-embed-text-v2-moe | 300 | 0.653 | 0.817 | 0.867 | 0.736 |
| dense:bge-large-en-v1.5 | 300 | 0.663 | 0.843 | 0.907 | 0.761 |
| hybrid50:bge-small-en-v1.5 | 300 | 0.703 | 0.877 | 0.913 | 0.791 |
| hybrid50:nomic-embed-text-v2-moe | 300 | 0.720 | 0.870 | 0.920 | 0.799 |
| hybrid50:bge-large-en-v1.5 | 300 | 0.733 | 0.880 | 0.930 | 0.813 |
| hybridbest:bge-small-en-v1.5 | 300 | 0.707 | 0.867 | 0.910 | 0.792 | (BM25 weight 0.4)
| hybridbest:nomic-embed-text-v2-moe | 300 | 0.727 | 0.867 | 0.920 | 0.800 | (BM25 weight 0.6)
| hybridbest:bge-large-en-v1.5 | 300 | 0.740 | 0.897 | 0.933 | 0.819 | (BM25 weight 0.4)

#### fixed_token_512_overlap15 (41 chunks, chunk file 172.0 KB)

| Retriever | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| bm25 | 300 | 0.447 | 0.563 | 0.647 | 0.516 |
| dense:bge-small-en-v1.5 | 300 | 0.700 | 0.870 | 0.890 | 0.784 |
| dense:nomic-embed-text-v2-moe | 300 | 0.753 | 0.873 | 0.917 | 0.819 |
| dense:bge-large-en-v1.5 | 300 | 0.717 | 0.897 | 0.927 | 0.810 |
| hybrid50:bge-small-en-v1.5 | 300 | 0.763 | 0.887 | 0.917 | 0.824 |
| hybrid50:nomic-embed-text-v2-moe | 300 | 0.767 | 0.867 | 0.903 | 0.820 |
| hybrid50:bge-large-en-v1.5 | 300 | 0.777 | 0.883 | 0.920 | 0.833 |
| hybridbest:bge-small-en-v1.5 | 300 | 0.800 | 0.917 | 0.940 | 0.860 | (BM25 weight 0.3)
| hybridbest:nomic-embed-text-v2-moe | 300 | 0.793 | 0.897 | 0.927 | 0.849 | (BM25 weight 0.3)
| hybridbest:bge-large-en-v1.5 | 300 | 0.787 | 0.913 | 0.940 | 0.851 | (BM25 weight 0.3)

#### llm-qwen4 (136 chunks, chunk file 213.7 KB)

| Retriever | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| bm25 | 300 | 0.550 | 0.677 | 0.713 | 0.617 |
| dense:bge-small-en-v1.5 | 300 | 0.463 | 0.627 | 0.660 | 0.545 |
| dense:nomic-embed-text-v2-moe | 300 | 0.477 | 0.647 | 0.697 | 0.565 |
| dense:bge-large-en-v1.5 | 300 | 0.497 | 0.677 | 0.730 | 0.588 |
| hybrid50:bge-small-en-v1.5 | 300 | 0.567 | 0.703 | 0.730 | 0.637 |
| hybrid50:nomic-embed-text-v2-moe | 300 | 0.550 | 0.703 | 0.733 | 0.629 |
| hybrid50:bge-large-en-v1.5 | 300 | 0.567 | 0.700 | 0.743 | 0.639 |
| hybridbest:bge-small-en-v1.5 | 300 | 0.577 | 0.707 | 0.733 | 0.642 | (BM25 weight 0.6)
| hybridbest:nomic-embed-text-v2-moe | 300 | 0.553 | 0.703 | 0.733 | 0.630 | (BM25 weight 0.6)
| hybridbest:bge-large-en-v1.5 | 300 | 0.567 | 0.703 | 0.750 | 0.641 | (BM25 weight 0.3)

### Per-use-case tables

#### deterministic_paragraph

**deterministic_paragraph / bm25**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.909 | 1.000 | 1.000 | 0.955 |
| insurance_claims | 19 | 0.842 | 0.947 | 0.947 | 0.886 |
| clinical_guidelines | 22 | 0.591 | 0.909 | 0.955 | 0.746 |
| legal_contracts | 25 | 0.760 | 0.920 | 0.960 | 0.843 |
| workplace_safety | 23 | 0.696 | 0.913 | 0.913 | 0.804 |
| construction_engineering | 34 | 0.824 | 0.882 | 0.912 | 0.851 |
| government_benefits | 25 | 0.840 | 0.960 | 1.000 | 0.903 |
| patents | 22 | 0.591 | 0.864 | 0.909 | 0.739 |
| technical_manuals | 38 | 0.579 | 0.895 | 0.974 | 0.728 |
| standards_rfcs | 39 | 0.641 | 0.795 | 0.897 | 0.734 |
| academic_papers | 19 | 0.632 | 0.842 | 0.842 | 0.719 |
| cross_domain | 12 | 0.000 | 0.000 | 0.083 | 0.021 |
| **OVERALL** | 300 | **0.683** | **0.860** | **0.903** | **0.773** |

**deterministic_paragraph / dense:bge-small-en-v1.5**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.727 | 0.864 | 0.955 | 0.808 |
| insurance_claims | 19 | 0.895 | 0.895 | 0.895 | 0.895 |
| clinical_guidelines | 22 | 0.682 | 0.909 | 1.000 | 0.818 |
| legal_contracts | 25 | 0.640 | 0.720 | 0.760 | 0.683 |
| workplace_safety | 23 | 0.478 | 0.696 | 0.783 | 0.599 |
| construction_engineering | 34 | 0.618 | 0.824 | 0.853 | 0.718 |
| government_benefits | 25 | 0.680 | 0.880 | 0.880 | 0.780 |
| patents | 22 | 0.636 | 0.727 | 0.773 | 0.686 |
| technical_manuals | 38 | 0.658 | 0.974 | 0.974 | 0.803 |
| standards_rfcs | 39 | 0.615 | 0.769 | 0.923 | 0.707 |
| academic_papers | 19 | 0.474 | 0.684 | 0.737 | 0.590 |
| cross_domain | 12 | 0.000 | 0.083 | 0.167 | 0.058 |
| **OVERALL** | 300 | **0.617** | **0.790** | **0.847** | **0.709** |

**deterministic_paragraph / dense:nomic-embed-text-v2-moe**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.909 | 1.000 | 1.000 | 0.955 |
| insurance_claims | 19 | 0.947 | 0.947 | 0.947 | 0.947 |
| clinical_guidelines | 22 | 0.682 | 0.864 | 0.909 | 0.767 |
| legal_contracts | 25 | 0.720 | 0.800 | 0.880 | 0.776 |
| workplace_safety | 23 | 0.652 | 0.957 | 0.957 | 0.804 |
| construction_engineering | 34 | 0.765 | 0.882 | 0.912 | 0.820 |
| government_benefits | 25 | 0.800 | 0.840 | 0.920 | 0.840 |
| patents | 22 | 0.591 | 0.773 | 0.773 | 0.674 |
| technical_manuals | 38 | 0.684 | 0.921 | 1.000 | 0.800 |
| standards_rfcs | 39 | 0.487 | 0.667 | 0.795 | 0.591 |
| academic_papers | 19 | 0.316 | 0.789 | 0.789 | 0.509 |
| cross_domain | 12 | 0.000 | 0.000 | 0.083 | 0.017 |
| **OVERALL** | 300 | **0.653** | **0.817** | **0.867** | **0.736** |

**deterministic_paragraph / dense:bge-large-en-v1.5**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.864 | 0.909 | 0.955 | 0.888 |
| insurance_claims | 19 | 0.895 | 0.895 | 1.000 | 0.916 |
| clinical_guidelines | 22 | 0.545 | 0.909 | 1.000 | 0.742 |
| legal_contracts | 25 | 0.920 | 1.000 | 1.000 | 0.960 |
| workplace_safety | 23 | 0.609 | 0.957 | 1.000 | 0.793 |
| construction_engineering | 34 | 0.647 | 0.824 | 0.853 | 0.727 |
| government_benefits | 25 | 0.800 | 0.960 | 0.960 | 0.880 |
| patents | 22 | 0.500 | 0.727 | 0.909 | 0.647 |
| technical_manuals | 38 | 0.711 | 0.947 | 0.974 | 0.817 |
| standards_rfcs | 39 | 0.590 | 0.795 | 0.872 | 0.706 |
| academic_papers | 19 | 0.579 | 0.684 | 0.842 | 0.657 |
| cross_domain | 12 | 0.000 | 0.083 | 0.167 | 0.062 |
| **OVERALL** | 300 | **0.663** | **0.843** | **0.907** | **0.761** |

**deterministic_paragraph / hybrid50:bge-small-en-v1.5**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.909 | 1.000 | 1.000 | 0.955 |
| insurance_claims | 19 | 0.842 | 0.947 | 0.947 | 0.886 |
| clinical_guidelines | 22 | 0.545 | 0.955 | 1.000 | 0.731 |
| legal_contracts | 25 | 0.800 | 0.920 | 0.960 | 0.868 |
| workplace_safety | 23 | 0.652 | 0.913 | 0.913 | 0.783 |
| construction_engineering | 34 | 0.794 | 0.882 | 0.882 | 0.828 |
| government_benefits | 25 | 0.840 | 0.960 | 1.000 | 0.910 |
| patents | 22 | 0.727 | 0.909 | 0.955 | 0.814 |
| technical_manuals | 38 | 0.658 | 0.921 | 1.000 | 0.799 |
| standards_rfcs | 39 | 0.667 | 0.821 | 0.923 | 0.764 |
| academic_papers | 19 | 0.684 | 0.842 | 0.842 | 0.746 |
| cross_domain | 12 | 0.000 | 0.083 | 0.083 | 0.042 |
| **OVERALL** | 300 | **0.703** | **0.877** | **0.913** | **0.791** |

**deterministic_paragraph / hybrid50:nomic-embed-text-v2-moe**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.909 | 1.000 | 1.000 | 0.955 |
| insurance_claims | 19 | 0.842 | 0.947 | 0.947 | 0.895 |
| clinical_guidelines | 22 | 0.591 | 0.909 | 0.955 | 0.729 |
| legal_contracts | 25 | 0.840 | 0.920 | 0.960 | 0.890 |
| workplace_safety | 23 | 0.652 | 0.913 | 0.913 | 0.783 |
| construction_engineering | 34 | 0.794 | 0.912 | 0.912 | 0.838 |
| government_benefits | 25 | 0.840 | 0.960 | 1.000 | 0.901 |
| patents | 22 | 0.818 | 0.955 | 1.000 | 0.888 |
| technical_manuals | 38 | 0.763 | 0.947 | 1.000 | 0.864 |
| standards_rfcs | 39 | 0.590 | 0.744 | 0.923 | 0.695 |
| academic_papers | 19 | 0.684 | 0.842 | 0.842 | 0.754 |
| cross_domain | 12 | 0.000 | 0.000 | 0.167 | 0.037 |
| **OVERALL** | 300 | **0.720** | **0.870** | **0.920** | **0.799** |

**deterministic_paragraph / hybrid50:bge-large-en-v1.5**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.909 | 1.000 | 1.000 | 0.955 |
| insurance_claims | 19 | 0.895 | 0.947 | 0.947 | 0.912 |
| clinical_guidelines | 22 | 0.500 | 0.909 | 1.000 | 0.712 |
| legal_contracts | 25 | 0.960 | 1.000 | 1.000 | 0.973 |
| workplace_safety | 23 | 0.652 | 0.913 | 0.957 | 0.793 |
| construction_engineering | 34 | 0.794 | 0.882 | 0.882 | 0.828 |
| government_benefits | 25 | 0.840 | 1.000 | 1.000 | 0.920 |
| patents | 22 | 0.818 | 0.955 | 1.000 | 0.888 |
| technical_manuals | 38 | 0.737 | 0.947 | 1.000 | 0.851 |
| standards_rfcs | 39 | 0.692 | 0.795 | 0.949 | 0.778 |
| academic_papers | 19 | 0.632 | 0.789 | 0.842 | 0.715 |
| cross_domain | 12 | 0.000 | 0.000 | 0.167 | 0.037 |
| **OVERALL** | 300 | **0.733** | **0.880** | **0.930** | **0.813** |

**deterministic_paragraph / hybridbest:bge-small-en-v1.5** — BM25 weight 0.4

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.909 | 1.000 | 1.000 | 0.955 |
| insurance_claims | 19 | 0.842 | 0.895 | 0.947 | 0.882 |
| clinical_guidelines | 22 | 0.591 | 0.909 | 1.000 | 0.773 |
| legal_contracts | 25 | 0.760 | 0.920 | 0.920 | 0.840 |
| workplace_safety | 23 | 0.652 | 0.913 | 0.913 | 0.783 |
| construction_engineering | 34 | 0.765 | 0.882 | 0.912 | 0.815 |
| government_benefits | 25 | 0.800 | 0.960 | 1.000 | 0.883 |
| patents | 22 | 0.727 | 0.909 | 0.955 | 0.814 |
| technical_manuals | 38 | 0.711 | 0.921 | 0.974 | 0.820 |
| standards_rfcs | 39 | 0.692 | 0.795 | 0.923 | 0.770 |
| academic_papers | 19 | 0.684 | 0.842 | 0.842 | 0.754 |
| cross_domain | 12 | 0.000 | 0.083 | 0.083 | 0.042 |
| **OVERALL** | 300 | **0.707** | **0.867** | **0.910** | **0.792** |

**deterministic_paragraph / hybridbest:nomic-embed-text-v2-moe** — BM25 weight 0.6

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.909 | 1.000 | 1.000 | 0.955 |
| insurance_claims | 19 | 0.842 | 0.947 | 0.947 | 0.895 |
| clinical_guidelines | 22 | 0.591 | 0.909 | 0.955 | 0.739 |
| legal_contracts | 25 | 0.920 | 0.920 | 0.960 | 0.930 |
| workplace_safety | 23 | 0.696 | 0.913 | 0.913 | 0.804 |
| construction_engineering | 34 | 0.824 | 0.912 | 0.912 | 0.853 |
| government_benefits | 25 | 0.840 | 0.960 | 1.000 | 0.901 |
| patents | 22 | 0.818 | 0.955 | 1.000 | 0.888 |
| technical_manuals | 38 | 0.711 | 0.947 | 1.000 | 0.820 |
| standards_rfcs | 39 | 0.590 | 0.718 | 0.949 | 0.702 |
| academic_papers | 19 | 0.684 | 0.842 | 0.842 | 0.754 |
| cross_domain | 12 | 0.000 | 0.000 | 0.083 | 0.017 |
| **OVERALL** | 300 | **0.727** | **0.867** | **0.920** | **0.800** |

**deterministic_paragraph / hybridbest:bge-large-en-v1.5** — BM25 weight 0.4

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.909 | 1.000 | 1.000 | 0.955 |
| insurance_claims | 19 | 0.895 | 0.947 | 0.947 | 0.912 |
| clinical_guidelines | 22 | 0.500 | 0.909 | 1.000 | 0.712 |
| legal_contracts | 25 | 0.960 | 1.000 | 1.000 | 0.980 |
| workplace_safety | 23 | 0.652 | 0.957 | 0.957 | 0.797 |
| construction_engineering | 34 | 0.794 | 0.882 | 0.882 | 0.828 |
| government_benefits | 25 | 0.880 | 1.000 | 1.000 | 0.940 |
| patents | 22 | 0.773 | 0.955 | 1.000 | 0.865 |
| technical_manuals | 38 | 0.737 | 0.921 | 1.000 | 0.849 |
| standards_rfcs | 39 | 0.718 | 0.872 | 0.949 | 0.797 |
| academic_papers | 19 | 0.684 | 0.842 | 0.842 | 0.746 |
| cross_domain | 12 | 0.000 | 0.083 | 0.250 | 0.061 |
| **OVERALL** | 300 | **0.740** | **0.897** | **0.933** | **0.819** |

#### fixed_token_512_overlap15

**fixed_token_512_overlap15 / bm25**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.773 | 0.909 | 0.909 | 0.841 |
| insurance_claims | 19 | 0.632 | 0.632 | 0.684 | 0.642 |
| clinical_guidelines | 22 | 0.591 | 0.636 | 0.818 | 0.654 |
| legal_contracts | 25 | 0.120 | 0.240 | 0.280 | 0.181 |
| workplace_safety | 23 | 0.261 | 0.435 | 0.652 | 0.393 |
| construction_engineering | 34 | 0.647 | 0.735 | 0.824 | 0.708 |
| government_benefits | 25 | 0.560 | 0.720 | 0.800 | 0.631 |
| patents | 22 | 0.409 | 0.591 | 0.591 | 0.492 |
| technical_manuals | 38 | 0.237 | 0.289 | 0.395 | 0.278 |
| standards_rfcs | 39 | 0.487 | 0.692 | 0.744 | 0.592 |
| academic_papers | 19 | 0.526 | 0.632 | 0.789 | 0.602 |
| cross_domain | 12 | 0.000 | 0.083 | 0.083 | 0.028 |
| **OVERALL** | 300 | **0.447** | **0.563** | **0.647** | **0.516** |

**fixed_token_512_overlap15 / dense:bge-small-en-v1.5**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.818 | 1.000 | 1.000 | 0.901 |
| insurance_claims | 19 | 0.895 | 1.000 | 1.000 | 0.939 |
| clinical_guidelines | 22 | 0.864 | 1.000 | 1.000 | 0.932 |
| legal_contracts | 25 | 0.880 | 0.960 | 1.000 | 0.930 |
| workplace_safety | 23 | 0.609 | 0.783 | 0.870 | 0.715 |
| construction_engineering | 34 | 0.559 | 0.794 | 0.824 | 0.677 |
| government_benefits | 25 | 0.640 | 0.840 | 0.920 | 0.756 |
| patents | 22 | 0.500 | 0.591 | 0.591 | 0.545 |
| technical_manuals | 38 | 0.868 | 0.974 | 0.974 | 0.917 |
| standards_rfcs | 39 | 0.692 | 0.949 | 0.949 | 0.812 |
| academic_papers | 19 | 0.737 | 0.895 | 0.895 | 0.798 |
| cross_domain | 12 | 0.000 | 0.333 | 0.333 | 0.139 |
| **OVERALL** | 300 | **0.700** | **0.870** | **0.890** | **0.784** |

**fixed_token_512_overlap15 / dense:nomic-embed-text-v2-moe**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.955 | 1.000 | 1.000 | 0.970 |
| insurance_claims | 19 | 0.947 | 1.000 | 1.000 | 0.974 |
| clinical_guidelines | 22 | 0.864 | 0.955 | 1.000 | 0.920 |
| legal_contracts | 25 | 0.840 | 0.960 | 1.000 | 0.908 |
| workplace_safety | 23 | 0.739 | 0.957 | 1.000 | 0.859 |
| construction_engineering | 34 | 0.676 | 0.735 | 0.824 | 0.727 |
| government_benefits | 25 | 0.880 | 1.000 | 1.000 | 0.927 |
| patents | 22 | 0.500 | 0.636 | 0.682 | 0.572 |
| technical_manuals | 38 | 0.763 | 0.947 | 1.000 | 0.864 |
| standards_rfcs | 39 | 0.846 | 0.974 | 0.974 | 0.897 |
| academic_papers | 19 | 0.632 | 0.737 | 0.842 | 0.711 |
| cross_domain | 12 | 0.000 | 0.167 | 0.333 | 0.117 |
| **OVERALL** | 300 | **0.753** | **0.873** | **0.917** | **0.819** |

**fixed_token_512_overlap15 / dense:bge-large-en-v1.5**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.955 | 0.955 | 1.000 | 0.966 |
| insurance_claims | 19 | 0.947 | 1.000 | 1.000 | 0.974 |
| clinical_guidelines | 22 | 0.864 | 1.000 | 1.000 | 0.932 |
| legal_contracts | 25 | 0.680 | 0.880 | 0.960 | 0.798 |
| workplace_safety | 23 | 0.739 | 0.957 | 0.957 | 0.841 |
| construction_engineering | 34 | 0.529 | 0.824 | 0.912 | 0.692 |
| government_benefits | 25 | 0.760 | 0.960 | 1.000 | 0.850 |
| patents | 22 | 0.545 | 0.727 | 0.773 | 0.638 |
| technical_manuals | 38 | 0.868 | 0.921 | 0.947 | 0.901 |
| standards_rfcs | 39 | 0.641 | 0.949 | 0.949 | 0.795 |
| academic_papers | 19 | 0.842 | 1.000 | 1.000 | 0.921 |
| cross_domain | 12 | 0.000 | 0.333 | 0.333 | 0.153 |
| **OVERALL** | 300 | **0.717** | **0.897** | **0.927** | **0.810** |

**fixed_token_512_overlap15 / hybrid50:bge-small-en-v1.5**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.955 | 1.000 | 1.000 | 0.977 |
| insurance_claims | 19 | 0.895 | 0.947 | 0.947 | 0.912 |
| clinical_guidelines | 22 | 0.864 | 1.000 | 1.000 | 0.924 |
| legal_contracts | 25 | 0.840 | 0.920 | 1.000 | 0.889 |
| workplace_safety | 23 | 0.739 | 0.870 | 0.913 | 0.801 |
| construction_engineering | 34 | 0.853 | 0.912 | 0.912 | 0.873 |
| government_benefits | 25 | 0.800 | 0.960 | 1.000 | 0.888 |
| patents | 22 | 0.591 | 0.682 | 0.773 | 0.651 |
| technical_manuals | 38 | 0.763 | 0.947 | 0.974 | 0.858 |
| standards_rfcs | 39 | 0.718 | 0.949 | 0.949 | 0.812 |
| academic_papers | 19 | 0.789 | 0.895 | 0.895 | 0.842 |
| cross_domain | 12 | 0.000 | 0.083 | 0.250 | 0.079 |
| **OVERALL** | 300 | **0.763** | **0.887** | **0.917** | **0.824** |

**fixed_token_512_overlap15 / hybrid50:nomic-embed-text-v2-moe**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.955 | 1.000 | 1.000 | 0.970 |
| insurance_claims | 19 | 0.947 | 1.000 | 1.000 | 0.965 |
| clinical_guidelines | 22 | 0.909 | 0.955 | 0.955 | 0.932 |
| legal_contracts | 25 | 0.800 | 0.880 | 1.000 | 0.863 |
| workplace_safety | 23 | 0.652 | 0.870 | 0.870 | 0.754 |
| construction_engineering | 34 | 0.735 | 0.882 | 0.912 | 0.805 |
| government_benefits | 25 | 0.880 | 0.960 | 1.000 | 0.928 |
| patents | 22 | 0.636 | 0.636 | 0.727 | 0.659 |
| technical_manuals | 38 | 0.816 | 0.895 | 0.947 | 0.867 |
| standards_rfcs | 39 | 0.744 | 0.923 | 0.949 | 0.827 |
| academic_papers | 19 | 0.789 | 0.842 | 0.842 | 0.816 |
| cross_domain | 12 | 0.000 | 0.167 | 0.250 | 0.104 |
| **OVERALL** | 300 | **0.767** | **0.867** | **0.903** | **0.820** |

**fixed_token_512_overlap15 / hybrid50:bge-large-en-v1.5**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.955 | 1.000 | 1.000 | 0.970 |
| insurance_claims | 19 | 0.947 | 0.947 | 0.947 | 0.947 |
| clinical_guidelines | 22 | 0.818 | 0.955 | 1.000 | 0.898 |
| legal_contracts | 25 | 0.800 | 0.840 | 0.920 | 0.840 |
| workplace_safety | 23 | 0.696 | 0.913 | 0.957 | 0.806 |
| construction_engineering | 34 | 0.824 | 0.853 | 0.912 | 0.850 |
| government_benefits | 25 | 0.840 | 0.960 | 1.000 | 0.910 |
| patents | 22 | 0.682 | 0.818 | 0.818 | 0.742 |
| technical_manuals | 38 | 0.816 | 0.895 | 0.947 | 0.866 |
| standards_rfcs | 39 | 0.744 | 0.949 | 0.974 | 0.831 |
| academic_papers | 19 | 0.842 | 0.895 | 0.947 | 0.879 |
| cross_domain | 12 | 0.000 | 0.250 | 0.250 | 0.097 |
| **OVERALL** | 300 | **0.777** | **0.883** | **0.920** | **0.833** |

**fixed_token_512_overlap15 / hybridbest:bge-small-en-v1.5** — BM25 weight 0.3

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.955 | 1.000 | 1.000 | 0.977 |
| insurance_claims | 19 | 0.947 | 1.000 | 1.000 | 0.965 |
| clinical_guidelines | 22 | 0.864 | 1.000 | 1.000 | 0.932 |
| legal_contracts | 25 | 0.920 | 1.000 | 1.000 | 0.953 |
| workplace_safety | 23 | 0.696 | 0.870 | 0.957 | 0.802 |
| construction_engineering | 34 | 0.824 | 0.912 | 0.941 | 0.865 |
| government_benefits | 25 | 0.880 | 1.000 | 1.000 | 0.933 |
| patents | 22 | 0.591 | 0.773 | 0.773 | 0.682 |
| technical_manuals | 38 | 0.921 | 0.974 | 0.974 | 0.947 |
| standards_rfcs | 39 | 0.769 | 0.974 | 0.974 | 0.872 |
| academic_papers | 19 | 0.789 | 0.842 | 0.947 | 0.840 |
| cross_domain | 12 | 0.000 | 0.250 | 0.417 | 0.131 |
| **OVERALL** | 300 | **0.800** | **0.917** | **0.940** | **0.860** |

**fixed_token_512_overlap15 / hybridbest:nomic-embed-text-v2-moe** — BM25 weight 0.3

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.955 | 1.000 | 1.000 | 0.970 |
| insurance_claims | 19 | 1.000 | 1.000 | 1.000 | 1.000 |
| clinical_guidelines | 22 | 0.864 | 1.000 | 1.000 | 0.932 |
| legal_contracts | 25 | 0.840 | 1.000 | 1.000 | 0.900 |
| workplace_safety | 23 | 0.696 | 0.913 | 1.000 | 0.826 |
| construction_engineering | 34 | 0.647 | 0.882 | 0.941 | 0.772 |
| government_benefits | 25 | 1.000 | 1.000 | 1.000 | 1.000 |
| patents | 22 | 0.636 | 0.636 | 0.682 | 0.648 |
| technical_manuals | 38 | 0.895 | 0.947 | 1.000 | 0.932 |
| standards_rfcs | 39 | 0.846 | 0.949 | 0.974 | 0.904 |
| academic_papers | 19 | 0.737 | 0.789 | 0.842 | 0.776 |
| cross_domain | 12 | 0.000 | 0.250 | 0.250 | 0.111 |
| **OVERALL** | 300 | **0.793** | **0.897** | **0.927** | **0.849** |

**fixed_token_512_overlap15 / hybridbest:bge-large-en-v1.5** — BM25 weight 0.3

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.955 | 1.000 | 1.000 | 0.977 |
| insurance_claims | 19 | 0.947 | 0.947 | 1.000 | 0.961 |
| clinical_guidelines | 22 | 0.864 | 1.000 | 1.000 | 0.932 |
| legal_contracts | 25 | 0.760 | 0.880 | 0.960 | 0.838 |
| workplace_safety | 23 | 0.696 | 0.957 | 0.957 | 0.819 |
| construction_engineering | 34 | 0.735 | 0.912 | 0.912 | 0.809 |
| government_benefits | 25 | 0.920 | 1.000 | 1.000 | 0.960 |
| patents | 22 | 0.591 | 0.818 | 0.864 | 0.708 |
| technical_manuals | 38 | 0.868 | 0.921 | 0.974 | 0.901 |
| standards_rfcs | 39 | 0.821 | 0.949 | 0.974 | 0.887 |
| academic_papers | 19 | 0.895 | 1.000 | 1.000 | 0.939 |
| cross_domain | 12 | 0.000 | 0.250 | 0.333 | 0.118 |
| **OVERALL** | 300 | **0.787** | **0.913** | **0.940** | **0.851** |

#### llm-qwen4

**llm-qwen4 / bm25**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.818 | 0.955 | 1.000 | 0.890 |
| insurance_claims | 19 | 0.474 | 0.474 | 0.474 | 0.474 |
| clinical_guidelines | 22 | 0.636 | 0.818 | 0.864 | 0.721 |
| legal_contracts | 25 | 0.760 | 0.800 | 0.840 | 0.783 |
| workplace_safety | 23 | 0.652 | 0.870 | 0.870 | 0.761 |
| construction_engineering | 34 | 0.529 | 0.618 | 0.618 | 0.574 |
| government_benefits | 25 | 0.280 | 0.280 | 0.320 | 0.290 |
| patents | 22 | 0.682 | 0.864 | 0.864 | 0.758 |
| technical_manuals | 38 | 0.553 | 0.763 | 0.895 | 0.685 |
| standards_rfcs | 39 | 0.410 | 0.590 | 0.615 | 0.498 |
| academic_papers | 19 | 0.684 | 0.789 | 0.842 | 0.741 |
| cross_domain | 12 | 0.000 | 0.083 | 0.083 | 0.042 |
| **OVERALL** | 300 | **0.550** | **0.677** | **0.713** | **0.617** |

**llm-qwen4 / dense:bge-small-en-v1.5**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.591 | 0.909 | 0.955 | 0.736 |
| insurance_claims | 19 | 0.474 | 0.474 | 0.474 | 0.474 |
| clinical_guidelines | 22 | 0.727 | 0.864 | 0.864 | 0.788 |
| legal_contracts | 25 | 0.600 | 0.760 | 0.800 | 0.683 |
| workplace_safety | 23 | 0.522 | 0.783 | 0.783 | 0.645 |
| construction_engineering | 34 | 0.441 | 0.529 | 0.529 | 0.480 |
| government_benefits | 25 | 0.080 | 0.160 | 0.160 | 0.113 |
| patents | 22 | 0.545 | 0.636 | 0.727 | 0.606 |
| technical_manuals | 38 | 0.526 | 0.868 | 0.895 | 0.686 |
| standards_rfcs | 39 | 0.410 | 0.538 | 0.615 | 0.488 |
| academic_papers | 19 | 0.474 | 0.684 | 0.737 | 0.592 |
| cross_domain | 12 | 0.000 | 0.000 | 0.083 | 0.017 |
| **OVERALL** | 300 | **0.463** | **0.627** | **0.660** | **0.545** |

**llm-qwen4 / dense:nomic-embed-text-v2-moe**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.818 | 0.955 | 1.000 | 0.895 |
| insurance_claims | 19 | 0.474 | 0.474 | 0.474 | 0.474 |
| clinical_guidelines | 22 | 0.682 | 0.818 | 0.818 | 0.742 |
| legal_contracts | 25 | 0.640 | 0.880 | 0.920 | 0.761 |
| workplace_safety | 23 | 0.522 | 0.913 | 0.913 | 0.710 |
| construction_engineering | 34 | 0.529 | 0.559 | 0.618 | 0.557 |
| government_benefits | 25 | 0.240 | 0.320 | 0.320 | 0.267 |
| patents | 22 | 0.409 | 0.682 | 0.727 | 0.549 |
| technical_manuals | 38 | 0.500 | 0.737 | 0.868 | 0.639 |
| standards_rfcs | 39 | 0.385 | 0.462 | 0.564 | 0.432 |
| academic_papers | 19 | 0.316 | 0.789 | 0.789 | 0.526 |
| cross_domain | 12 | 0.000 | 0.000 | 0.083 | 0.021 |
| **OVERALL** | 300 | **0.477** | **0.647** | **0.697** | **0.565** |

**llm-qwen4 / dense:bge-large-en-v1.5**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.682 | 0.909 | 1.000 | 0.801 |
| insurance_claims | 19 | 0.421 | 0.474 | 0.474 | 0.447 |
| clinical_guidelines | 22 | 0.636 | 0.773 | 0.864 | 0.717 |
| legal_contracts | 25 | 0.720 | 0.920 | 1.000 | 0.833 |
| workplace_safety | 23 | 0.652 | 0.870 | 0.870 | 0.761 |
| construction_engineering | 34 | 0.353 | 0.529 | 0.559 | 0.442 |
| government_benefits | 25 | 0.200 | 0.200 | 0.280 | 0.218 |
| patents | 22 | 0.545 | 0.773 | 0.909 | 0.683 |
| technical_manuals | 38 | 0.632 | 0.868 | 0.921 | 0.749 |
| standards_rfcs | 39 | 0.385 | 0.667 | 0.667 | 0.496 |
| academic_papers | 19 | 0.579 | 0.737 | 0.842 | 0.661 |
| cross_domain | 12 | 0.000 | 0.083 | 0.083 | 0.028 |
| **OVERALL** | 300 | **0.497** | **0.677** | **0.730** | **0.588** |

**llm-qwen4 / hybrid50:bge-small-en-v1.5**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.818 | 1.000 | 1.000 | 0.901 |
| insurance_claims | 19 | 0.474 | 0.474 | 0.474 | 0.474 |
| clinical_guidelines | 22 | 0.682 | 0.864 | 0.909 | 0.776 |
| legal_contracts | 25 | 0.760 | 0.920 | 0.920 | 0.840 |
| workplace_safety | 23 | 0.696 | 0.870 | 0.870 | 0.783 |
| construction_engineering | 34 | 0.529 | 0.618 | 0.618 | 0.569 |
| government_benefits | 25 | 0.240 | 0.280 | 0.280 | 0.253 |
| patents | 22 | 0.636 | 0.864 | 0.955 | 0.763 |
| technical_manuals | 38 | 0.658 | 0.842 | 0.921 | 0.761 |
| standards_rfcs | 39 | 0.462 | 0.590 | 0.615 | 0.532 |
| academic_papers | 19 | 0.632 | 0.789 | 0.842 | 0.715 |
| cross_domain | 12 | 0.000 | 0.083 | 0.083 | 0.042 |
| **OVERALL** | 300 | **0.567** | **0.703** | **0.730** | **0.637** |

**llm-qwen4 / hybrid50:nomic-embed-text-v2-moe**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.864 | 1.000 | 1.000 | 0.924 |
| insurance_claims | 19 | 0.474 | 0.474 | 0.474 | 0.474 |
| clinical_guidelines | 22 | 0.682 | 0.818 | 0.864 | 0.751 |
| legal_contracts | 25 | 0.760 | 0.880 | 0.960 | 0.840 |
| workplace_safety | 23 | 0.565 | 0.870 | 0.870 | 0.717 |
| construction_engineering | 34 | 0.500 | 0.618 | 0.618 | 0.554 |
| government_benefits | 25 | 0.280 | 0.320 | 0.320 | 0.300 |
| patents | 22 | 0.682 | 0.818 | 0.955 | 0.782 |
| technical_manuals | 38 | 0.605 | 0.842 | 0.921 | 0.739 |
| standards_rfcs | 39 | 0.410 | 0.615 | 0.615 | 0.504 |
| academic_papers | 19 | 0.632 | 0.842 | 0.842 | 0.728 |
| cross_domain | 12 | 0.000 | 0.083 | 0.083 | 0.028 |
| **OVERALL** | 300 | **0.550** | **0.703** | **0.733** | **0.629** |

**llm-qwen4 / hybrid50:bge-large-en-v1.5**

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.818 | 1.000 | 1.000 | 0.901 |
| insurance_claims | 19 | 0.474 | 0.474 | 0.474 | 0.474 |
| clinical_guidelines | 22 | 0.636 | 0.864 | 0.909 | 0.744 |
| legal_contracts | 25 | 0.800 | 0.920 | 1.000 | 0.878 |
| workplace_safety | 23 | 0.652 | 0.870 | 0.913 | 0.772 |
| construction_engineering | 34 | 0.529 | 0.588 | 0.618 | 0.561 |
| government_benefits | 25 | 0.240 | 0.240 | 0.280 | 0.250 |
| patents | 22 | 0.636 | 0.864 | 0.909 | 0.751 |
| technical_manuals | 38 | 0.632 | 0.868 | 0.921 | 0.763 |
| standards_rfcs | 39 | 0.487 | 0.590 | 0.667 | 0.555 |
| academic_papers | 19 | 0.684 | 0.789 | 0.842 | 0.741 |
| cross_domain | 12 | 0.000 | 0.083 | 0.083 | 0.028 |
| **OVERALL** | 300 | **0.567** | **0.700** | **0.743** | **0.639** |

**llm-qwen4 / hybridbest:bge-small-en-v1.5** — BM25 weight 0.6

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.818 | 0.955 | 1.000 | 0.898 |
| insurance_claims | 19 | 0.474 | 0.474 | 0.474 | 0.474 |
| clinical_guidelines | 22 | 0.682 | 0.864 | 0.909 | 0.767 |
| legal_contracts | 25 | 0.800 | 0.920 | 0.920 | 0.847 |
| workplace_safety | 23 | 0.652 | 0.870 | 0.870 | 0.761 |
| construction_engineering | 34 | 0.529 | 0.618 | 0.618 | 0.574 |
| government_benefits | 25 | 0.240 | 0.280 | 0.320 | 0.263 |
| patents | 22 | 0.636 | 0.909 | 0.955 | 0.769 |
| technical_manuals | 38 | 0.684 | 0.868 | 0.921 | 0.776 |
| standards_rfcs | 39 | 0.487 | 0.590 | 0.615 | 0.545 |
| academic_papers | 19 | 0.684 | 0.789 | 0.842 | 0.741 |
| cross_domain | 12 | 0.000 | 0.083 | 0.083 | 0.042 |
| **OVERALL** | 300 | **0.577** | **0.707** | **0.733** | **0.642** |

**llm-qwen4 / hybridbest:nomic-embed-text-v2-moe** — BM25 weight 0.6

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.818 | 1.000 | 1.000 | 0.901 |
| insurance_claims | 19 | 0.474 | 0.474 | 0.474 | 0.474 |
| clinical_guidelines | 22 | 0.682 | 0.818 | 0.818 | 0.742 |
| legal_contracts | 25 | 0.800 | 0.880 | 1.000 | 0.866 |
| workplace_safety | 23 | 0.565 | 0.870 | 0.870 | 0.717 |
| construction_engineering | 34 | 0.529 | 0.618 | 0.618 | 0.569 |
| government_benefits | 25 | 0.280 | 0.320 | 0.320 | 0.300 |
| patents | 22 | 0.682 | 0.818 | 0.955 | 0.779 |
| technical_manuals | 38 | 0.605 | 0.868 | 0.921 | 0.737 |
| standards_rfcs | 39 | 0.410 | 0.615 | 0.615 | 0.500 |
| academic_papers | 19 | 0.632 | 0.842 | 0.842 | 0.728 |
| cross_domain | 12 | 0.000 | 0.000 | 0.083 | 0.021 |
| **OVERALL** | 300 | **0.553** | **0.703** | **0.733** | **0.630** |

**llm-qwen4 / hybridbest:bge-large-en-v1.5** — BM25 weight 0.3

| Use case | n | recall@1 | recall@3 | recall@5 | MRR |
|---|---|---|---|---|---|
| tax_guidance | 22 | 0.818 | 1.000 | 1.000 | 0.901 |
| insurance_claims | 19 | 0.474 | 0.474 | 0.474 | 0.474 |
| clinical_guidelines | 22 | 0.636 | 0.818 | 0.864 | 0.731 |
| legal_contracts | 25 | 0.840 | 0.920 | 1.000 | 0.900 |
| workplace_safety | 23 | 0.652 | 0.913 | 0.957 | 0.793 |
| construction_engineering | 34 | 0.500 | 0.559 | 0.588 | 0.532 |
| government_benefits | 25 | 0.240 | 0.240 | 0.280 | 0.250 |
| patents | 22 | 0.682 | 0.818 | 0.909 | 0.773 |
| technical_manuals | 38 | 0.658 | 0.895 | 0.947 | 0.779 |
| standards_rfcs | 39 | 0.462 | 0.615 | 0.692 | 0.552 |
| academic_papers | 19 | 0.632 | 0.842 | 0.895 | 0.733 |
| cross_domain | 12 | 0.000 | 0.083 | 0.083 | 0.028 |
| **OVERALL** | 300 | **0.567** | **0.703** | **0.750** | **0.641** |

