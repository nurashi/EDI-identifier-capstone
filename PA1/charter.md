<!--
TOC: no
TitleSmall: ASTANA IT UNIVERSITY
TitleSmall: School of Software Engineering
TitleSmall: Capstone Project, 2026–2027
Spacer:
TitleSmall: Project charter
Title: Development of a System for Automated Comparison of EDI Implementation Guides in Freight Logistics
Subtitle: Project EDI-identifier
Spacer:
TitleRight: Students of group SE-2405: Nurassyl Orazbek, Asylan Usen, Anuar Zhenissov
TitleRight: Supervisor: Elvira Aitmukhanbetova, senior lecturer
TitleRight: Repository: https://github.com/nurashi/EDI-identifier
TitleRight: Task board: https://edi-ide.youtrack.cloud/agiles/204-1/current
Spacer:
TitleSmall: Astana, 2026
-->

# Project charter

## 1. Project

Table: Project identification

| Item | Value |
|---|---|
| Approved topic | Development of a System for Automated Comparison of EDI Implementation Guides in Freight Logistics |
| Project type | Team engineering diploma project, developed within the Capstone Project course |
| Team | Group SE-2405: Nurassyl Orazbek, Asylan Usen, Anuar Zhenissov |
| Supervisor | Elvira Aitmukhanbetova, senior lecturer |
| Repository | https://github.com/nurashi/EDI-identifier; prior-work snapshot: tag `pre-defense-1` |
| Task board | https://edi-ide.youtrack.cloud/agiles/204-1/current (YouTrack project DIP) |

## 2. Problem

Freight companies exchange shipment data through ANSI X12 EDI, and every large shipper, carrier and 3PL publishes its own implementation guide, usually a PDF, that narrows or overrides the standard. When a new partner is connected or a guide is revised, an integration engineer compares the PDFs by hand: 3–8 hours per specification in the two discussions held with engineers outside the team. Differences hidden in footnotes reach production as rejected messages. Existing tools validate a message against one guide or compare guides only after both are typed into their editor; none reads the partner's PDF and links each difference to its source page.

**Aim.** Build a system that extracts the requirements of X12 implementation guides from their PDFs into one machine-readable model, aligns the requirements of different partners, and reports every divergence with the page of each source document; evaluate how accurately it does so.

## 3. Stakeholders and intended users

- **Primary users:** integration engineers and EDI analysts at shippers, carriers, 3PLs and TMS vendors who onboard trading partners.
- **Secondary users:** developers of transportation management systems who maintain partner-specific mappings; researchers of standards and interoperability.
- **Data source:** trading partners whose public guides form the corpus.
- **Supervisor:** approves scope and milestones and reviews deliverables.
- **Capstone instructor and defence committee:** assess the work.
- **Project team:** builds, tests and evaluates the system.

## 4. Objectives

1. Select comparable public guides and define a requirement model in which every value is linked to its page and excerpt.
2. Extract requirements from guide PDFs of different layouts into the model and flag what cannot be extracted reliably.
3. Align requirements across partners by segment, position, loop, element and qualifier, and classify divergences in usage, code lists, repetition and syntax rules.
4. Provide a REST API and a web viewer with two guides side by side, the source page of each divergence and a spreadsheet export.
5. Build a reference set and measure extraction and comparison accuracy on guides not used during development.

## 5. Scope and MVP

Table: Scope

| In scope | Out of scope |
|---|---|
| X12 214, release 004010, truckload; 204 and 210 as extensions | EDIFACT, XML and API-based exchange |
| Public PDF guides with a text layer | Scanned guides that need OCR |
| Segments, elements, usage, codes, repetition, syntax rules and conditions | Envelope segments and transport protocols (AS2, SFTP) |
| Comparison report with page evidence, REST API, web viewer, evaluation | Translation or mapping of production messages |

**MVP.** Import of a guide PDF of a supported layout with page evidence and review flags; alignment and classification of two guides in usage, code lists, repetition and syntax rules with the pages of both guides; JSON and CSV export; REST API and side-by-side web viewer with the source page; reference labels and an evaluation command.

**Beyond the MVP.** Reviewer correction of extracted values, validation of a test message against two partners, comparison of two revisions of one guide, transaction sets 204 and 210.

## 6. Constraints

- Only public guides are used; the repository stores their URL, SHA-256, pages and short excerpts, not the PDFs.
- Results must be deterministic and traceable to both source pages; no external service is called during extraction or comparison.
- No budget: open-source tools only; commercial EDI tools are assessed from their documentation.
- Three students who all work: small tasks with owner, acceptance criteria and deadline on the board.
- Milestones follow the academic calendar: readiness assessment (pre-defense 2) and final pre-defense.

## 7. Success criteria

Table: Success criteria

| ID | Criterion | Target |
|---|---|---|
| S1 | Recall of requirement keys on hand-normalized held-out guides | At least 0.95 on supported layouts |
| S2 | Accuracy per extracted field (usage, maximum use, loop repeat, codes, syntax rules) | At least 0.90 |
| S3 | F1 of "different" findings against labels of two independent reviewers, accepted at Cohen's kappa of at least 0.80 | At least 0.85 for usage and code lists; other categories reported |
| S4 | Findings with pages on both sides; excerpts found on their page | 100% |
| S5 | Actions (a click, a filter change or a page switch) and time for an engineer to find a given divergence and its page (3–5 engineers) | Within three actions; less time than finding a divergence of the same kind by hand |
| S6 | Same output for the same PDF; time to extract a 30-page guide; time to compare two guides | Identical; under 10 s; under 1 s |
| S7 | `docker compose up` on a clean machine | All services start |

## 8. Team and responsibilities

Table: Responsibilities

| Member | Area | Main course deliverables |
|---|---|---|
| Nurassyl Orazbek | Requirement model, comparison engine, backend and REST API, evaluation, integration | REST API and storage, comparison of syntax rules, evaluation of comparison |
| Asylan Usen | Guide selection, reference corpus and labelling, web viewer | Held-out corpus, viewer filters and source page panel, reference labels |
| Anuar Zhenissov | PDF extraction and normalization | Parser for a new guide layout, verification of the corpus against the PDFs, second set of reference labels |

## 9. Milestones

Table: Milestones

| Milestone | Content |
|---|---|
| Capstone PA1 | Problem definition, related work, baseline and technology choices (this charter and the PA1 report) |
| Pre-defense 2 (readiness assessment) | REST API with storage, web viewer with source pages, held-out corpus, first evaluation, demonstration of an intermediate version |
| Final pre-defense | Complete system, full evaluation on held-out guides, thesis |

## 10. Main risks

Table: Main risks

| Risk | Mitigation |
|---|---|
| Unseen guides use layouts the parsers do not recognise | One parser per layout family; pdfplumber fallback; unknown layouts reported, not guessed |
| Too few comparable public guides | Search carrier and shipper portals early; add 204 and 210 if 214 is too narrow |
| Reference labels are inconsistent | Written labelling rules, two independent labellers who do not write the comparison rules; below Cohen's kappa of 0.80 the rules are revised and the pairs labelled again |
| Uneven availability of team members | Tasks with owners and deadlines; weekly review of the board; work reassigned when a deadline is missed |
