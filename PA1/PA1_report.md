<!--
TitleSmall: ASTANA IT UNIVERSITY
TitleSmall: School of Software Engineering
TitleSmall: Capstone Project, 2026–2027
Spacer:
TitleSmall: Assessment PA1: Problem Definition and Related Work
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

# PA1: Problem Definition and Related Work

## 1. Project identification and charter

### Project

Table: Project identification

| Item | Value |
|---|---|
| Approved topic | Development of a System for Automated Comparison of EDI Implementation Guides in Freight Logistics |
| Project type | Team engineering diploma project, developed within the Capstone Project course |
| Team | Group SE-2405: Nurassyl Orazbek, Asylan Usen, Anuar Zhenissov |
| Supervisor | Elvira Aitmukhanbetova, senior lecturer, School of Software Engineering |
| Repository | https://github.com/nurashi/EDI-identifier |
| Task board | YouTrack project DIP, board https://edi-ide.youtrack.cloud/agiles/204-1/current |
| First scope | ANSI X12 214 Transportation Carrier Shipment Status Message, release 004010, truckload |

### Problem context

Freight companies exchange shipment data through ANSI X12 EDI. The standard defines each transaction set, for example the 214 shipment status message, as segments and elements with usage designators, code lists, repetition limits and syntax rules. Every large shipper, carrier and third-party logistics provider (3PL) then publishes its own implementation guide that narrows, extends or overrides the standard for its trading partners. EDI vendors describe the same situation: such guides "are typically captured in a static format, like PDF, CSV, or even Word document files" [1], and trading partners "often change the standard: a segment becomes mandatory, a code list gets shorter, or a loop repeats fewer times" [2]. Two messages that are both valid X12 214 can therefore be accepted by one partner and rejected by another. Health informatics calls the same effect "the standard problem": in an open system, implementations of one standard drift apart, and interoperability depends on the work of fitting local variants together [3].

When a company connects a new trading partner, or a partner publishes a new revision of its guide, an integration engineer reads the PDF and compares it by hand with the guides already supported. Layouts and wording differ between partners. The same requirement is a usage flag in one guide and a sentence in a footnote in another, and one segment can be defined several times at one position for different qualifier codes. A missed difference shows up later as a rejected message or a lost status update.

The team collected two kinds of evidence before this course (Section 2):

- **Pilot data.** Three public truckload 214/004010 guides (C.H. Robinson, KBX, Domtar; 85 pages, 118 requirements normalized by hand) differ heavily. Between C.H. Robinson and KBX, usage differs in 14 of the 34 requirement pairs that both guides state, and code lists in 8 of 10. C.H. Robinson allows all 42 standard shipment status codes in element AT701, KBX allows 16; C.H. Robinson allows the status loop once per message, KBX up to ten times.
- **Integration engineers outside the team.** Two engineers of transportation software companies (P1 in writing, P2 in a video call) onboard a new partner every one to four weeks and compare a new guide by hand in 3–5 hours (P1) and 4–8 hours (P2) per specification. Their production failures came from conditional dependencies, closed code lists, date and time formats and repeat limits, each explained in a footnote of the partner's PDF. Neither trusts a reported difference without the page it comes from. Both tried language models on guide excerpts and got invented code lists and qualifiers.

**Problem statement.** An integration engineer has no tool that takes two partners' X12 implementation guides as they are published, in PDF, and reports where their requirements differ together with the page of each guide that supports every reported difference.

### Stakeholders and intended users

Table: Stakeholders

| Stakeholder | Interest | Role in the project |
|---|---|---|
| Integration engineers and EDI analysts at shippers, carriers, 3PLs and TMS vendors | Onboard partners and guide revisions faster and without missed differences | Primary users. Two interviewed (P1, P2); three to five take part in usability sessions |
| Developers of transportation management systems | Keep partner-specific EDI mappings correct | Secondary users. Use the report and its spreadsheet export in development tasks |
| Trading partners that publish guides | Receive messages that meet their guide | Source of data. Their public PDFs form the corpus; not involved directly |
| Researchers of standards and interoperability | Evidence of how one standard is implemented differently | Users of the public corpus and the evaluation |
| Supervisor | A feasible project with a measurable result | Approves the scope and milestones, reviews deliverables |
| Capstone instructor and defence committee | Assessment against course and school criteria | Assess reports, repository, demonstrations and defences |
| Project team | A working system and a defended thesis | Design, build, test and evaluate |

### Objectives

**Aim.** Build a system that extracts the requirements of X12 implementation guides from their PDFs into one machine-readable model, aligns the requirements of different partners, and reports every divergence with the page of each source document; evaluate how accurately it does so.

Table: Objectives and their justification

| # | Objective | Justification |
|---|---|---|
| O1 | Select comparable public guides and define a requirement model in which every value is linked to its page and excerpt | Engineers do not trust a difference without its page (P1, P2); one model is needed to compare guides of different layouts |
| O2 | Extract requirements from guide PDFs of different layouts into the model and flag what cannot be extracted reliably | Guides are published as PDF [1]; the closest existing tool needs a paper guide to be typed into its editor by hand [4, p. 1] |
| O3 | Align requirements across partners by segment, position, loop, element and qualifier, and classify divergences in usage, code lists, repetition and syntax rules | These categories caused the failures reported by P1 and P2; the closest tool does not report syntax rules, dependency notes or element repeat counts [4, p. 3] |
| O4 | Provide a REST API and a web viewer that shows two guides side by side with the source page of each divergence, and export the report to a spreadsheet | Both engineers asked for a side-by-side web view and an export to attach differences to development tasks |
| O5 | Build a reference set and measure extraction and comparison accuracy on guides not used during development | Rules written against three guides say nothing about unseen guides; the thesis needs a measured result |

### Constraints

- **Data.** Only publicly available guides are used. They remain the copyright of their publishers, so the repository keeps their source URL, SHA-256 hash and short excerpts as evidence, not the PDFs. A guide must have a text layer; scanned guides would need OCR and are out of scope.
- **Trust.** Every result must be deterministic and traceable to the pages of both guides. No external service may be called during extraction or comparison, so that a company can run the system on confidential partner guides in its own deployment.
- **Time.** An intermediate version is shown at the readiness assessment (pre-defense 2) and the complete system with its evaluation at the final pre-defense, by the academic calendar.
- **Team.** Three students, all of whom work. Work is planned as small tasks with an owner, acceptance criteria and a deadline on the board.
- **Budget.** None. Open-source tools only. Commercial EDI tools are assessed from their public documentation, not by hands-on use.
- **School rules.** An engineering project, not a plain CRUD application: progressive commit history, a system that starts from the instructions, and a visible individual contribution of every member.

### Agreed MVP

The MVP covers the Must requirements of the specification that the supervisor reviewed at pre-defense 1 (`docs/report.md`, Section 6, in the repository), for X12 214/004010:

1. Import a guide PDF of a supported layout into the requirement model, with page and excerpt for every value and a review flag for text the extractor cannot classify.
2. Align two guides and classify every aligned pair in usage, code lists, repetition and syntax rules as same, different, stated by one side only, or needs review, with the pages of both guides.
3. Export the comparison report as JSON and CSV.
4. A REST API for import and comparison, and a web viewer that shows two guides side by side with filters and the source page of each finding.
5. Reference labels and an evaluation command that reports recall, precision, field accuracy and F1 against them.

Beyond the MVP, if time allows: reviewer correction of extracted values, validation of a test message against two partners' guides, comparison of two revisions of one partner's guide, and transaction sets 204 and 210.

### Scope

Table: Scope of the project

| In scope | Out of scope |
|---|---|
| X12 214 (shipment status), release 004010, truckload; 204 and 210 as extensions | EDIFACT, XML and API-based exchange |
| Public PDF guides of shippers, carriers and 3PLs with a text layer | Scanned guides that need OCR |
| Transaction-set content: segments, elements, usage, codes, repetition, syntax rules and conditions | Envelope segments (ISA, GS, GE, IEA) and transport protocols (AS2, SFTP) |
| Comparison report with page evidence, REST API, web viewer, evaluation | Translation or mapping of production messages |

### Success criteria

Table: Measurable success criteria

| ID | Criterion | Measure | Target |
|---|---|---|---|
| S1 | Extraction finds the requirements of unseen guides | Recall and precision of requirement keys against hand-normalized held-out guides | Recall at least 0.95 on supported layouts |
| S2 | Extraction reads them correctly | Accuracy per field: usage, maximum use, loop repeat, codes, syntax rules | At least 0.90 per field |
| S3 | Comparison finds the real differences | Precision, recall and F1 of "different" findings per category against labels of two independent reviewers, accepted at Cohen's kappa of at least 0.80 | F1 at least 0.85 for usage and code lists; other categories reported |
| S4 | Every finding is traceable | Share of findings with pages on both sides; share of excerpts found on their cited page | 100% |
| S5 | Engineers can use the report | Actions (a click, a filter change or a page switch) and time to find a given divergence and its source page, with 3–5 engineers | Within three actions; less time than finding a divergence of the same kind by hand in the two PDFs |
| S6 | Results are reproducible and fast | Output for the same PDF on every CI run; extraction time of a 30-page guide; comparison time of two guides | Identical output; under 10 s; under 1 s |
| S7 | The system starts from the instructions | `docker compose up` on a clean machine | All services start |

## 2. Prior work and responsibilities

### Initial project state

The diploma project started at the beginning of the academic year, before this course; the Capstone course runs alongside it to support its completion. Before the course, the topic and supervisor were approved, and the first pre-defense (approbation) materials were submitted together with the repository. Nothing was merged into the repository between the first pre-defense and the start of the course, so the prior-work snapshot for this course is the public repository at tag `pre-defense-1` (commit `d43cb61`): <https://github.com/nurashi/EDI-identifier/tree/pre-defense-1>. Everything after this tag is work of this course.

Table: Prior-work snapshot, tag pre-defense-1

| Component | State at the snapshot | Location in the repository |
|---|---|---|
| Requirement model | JSON Schema of a guide: structural key, usage, repetition, codes, conditions, page evidence | `schema/guide.schema.json`, `docs/schema.md` |
| Pilot corpus | Three public 214/004010 guides normalized by hand, 118 requirements; every excerpt verified on its page in CI | `corpus/214-004010` |
| Comparison engine | Alignment by segment, position, loop, element and qualifier; classification of usage, codes and repetition; conditions flagged for review; JSON and CSV export; command line `edi` | `backend/` |
| Extraction prototype | Rule-based parsers for two guide layouts; on the development guides 118 of 118 requirements found and every structured field equal to the reference; 75 free-text conditions flagged | `extractor/` |
| Viewer prototype | Static clickable page generated from the comparison of the three guides | `prototype/` |
| Continuous integration | Jobs `backend`, `extractor`, `schema` and `pilot` on every pull request | `.github/workflows/ci.yml` |
| Documentation | Pre-defense 1 report: problem evidence, literature review, existing systems, technology comparison, requirements, architecture diagrams, plan, two user discussions | `docs/report.md`, `docs/diagrams/` |
| Task board | 27 tasks, 17 of them done | YouTrack project DIP |

At the snapshot the project had no REST API, storage or real web viewer, compared no syntax rules, had evaluated extraction only on the guides the parsers were written for, and had no reference labels for comparison. These are the starting points of the course work. Work started during the course: a held-out corpus of three hand-normalized guides (Infor Nexus, FCA US, AAFES; pull request #36 by Asylan Usen, under review), the REST API with storage (DIP-16), comparison of syntax rules (DIP-24) and the base of the React web viewer (DIP-17).

### Repository and task board

- Repository: <https://github.com/nurashi/EDI-identifier>. `main` is protected: changes arrive only through pull requests reviewed by another team member, and CI must pass.
- Prior-work snapshot: tag `pre-defense-1`, <https://github.com/nurashi/EDI-identifier/tree/pre-defense-1>.
- CI runs: <https://github.com/nurashi/EDI-identifier/actions>.
- Task board: <https://edi-ide.youtrack.cloud/agiles/204-1/current>, project <https://edi-ide.youtrack.cloud/projects/DIP>. Each task names its owner, expected outcome, acceptance criteria, deadline and milestone. Branch names and commit titles carry the task ID, and every pull request lists its tasks and how the work was checked.

### Individual responsibilities

Table: Responsibilities of the team members

| Member | Area | Course deliverables | Prior contribution (snapshot) |
|---|---|---|---|
| Nurassyl Orazbek | Requirement model, comparison engine, backend and REST API, evaluation, integration of the system | REST API and storage (DIP-16), comparison of syntax rules (DIP-24), evaluation of comparison against the reference labels | Schema, pilot corpus, alignment and classification, extraction prototype, CI, diagrams, viewer prototype, user discussions, report |
| Asylan Usen | Guide selection, reference corpus and labelling, web viewer | Held-out corpus (DIP-19, pull request #36), viewer filters and source page panel (DIP-17), reference labels | Check of PDF identity and UTF-8 handling (pull request #26), reviews of pull request #1 and of the report |
| Anuar Zhenissov | PDF extraction and normalization | Parser for a new guide layout (DIP-18), verification of the corpus against the PDFs (DIP-13), second set of reference labels | YouTrack project setup, machine-readable evaluation of the extractor in CI (pull request #29), verification of references (pull request #32), reviews |

## 3. Related work

### Method

The comparison answers one question: which existing solutions let an engineer find the differences between two partners' X12 guides, and with what evidence? Tools were included if they model partner-specific EDI guides and document a comparison or validation function; the generic PDF comparison that an engineer can use today was added as the baseline. Five solutions were selected: Stedi Guides, GEFEG.FX, TIBCO Foresight EDISIM Comparator, EdiNation by ediFabric, and Adobe Acrobat Compare. Altova MapForce was reviewed and excluded: it maps and validates EDI but documents no comparison of guides.

The evidence is the vendors' public documentation, cited for every cell of the matrix. A feature counts as present only if the documentation states it; "not documented" means the documentation does not state it, which is weaker than proof that the feature is missing. The commercial tools were not tested hands-on because of their licence cost; this is the main limitation of the comparison.

Table: Comparison criteria

| ID | Criterion | Why it matters |
|---|---|---|
| C1 | Machine-readable model of a partner guide | Precondition of any automated comparison |
| C2 | Reads partner guides from PDF | Partners publish guides as PDF [1]; typing them in is the bottleneck |
| C3 | Compares two partners' guides | The core task when a partner is onboarded (P1, P2) |
| C4 | Reports usage and code-list differences | The most frequent differences in the pilot data |
| C5 | Reports repetition and syntax-rule differences | Causes of the production failures reported by P1 and P2 |
| C6 | Links each difference to its source page | Engineers do not trust a difference without it |
| C7 | Validates a message against a partner guide | Related task; beyond the MVP of this project |
| C8 | Free for academic use | Needed to evaluate and to build on |

### Comparison matrix

Table: Comparison of existing solutions

| Criterion | Stedi Guides | GEFEG.FX | TIBCO EDISIM Comparator | EdiNation | Acrobat Compare | EDI-identifier |
|---|---|---|---|---|---|---|
| C1 Model of a partner guide | Yes [1], [5] | Yes [9] | Yes [4] | Yes, OpenEDI [13] | No | Yes |
| C2 Reads guides from PDF | No: imported from Stedi's library or built in an editor [5], [6] | Not documented | No: paper guides are entered by hand [4, p. 1] | No: OpenEDI or SEF import [2] | Reads PDF as text [15] | Yes, two layouts so far |
| C3 Compares two partners' guides | Not documented | Yes, guide comparison [10] | Yes [4, p. 1], [11] | Not documented | Text of two PDFs [15] | Yes |
| C4 Usage and code-list differences | Not documented | Not documented | Yes [4, p. 3] | Not documented | No | Yes |
| C5 Repetition and syntax-rule differences | Not documented | Not documented | Loop and segment repeat yes; syntax rules, dependency notes and element repeat no [4, p. 3] | Not documented | No | Yes; free-text conditions flagged |
| C6 Source page of each difference | Not documented | Not documented | No: works on the modelled guide | Not documented | Yes, visually [15] | Yes |
| C7 Validates a message | Yes [1], [7] | Yes [9] | Yes, in Analyzer and Instream [11] | Yes [12] | No | Beyond the MVP |
| C8 Free for academic use | Free sign-up, usage paid [8] | No | No | Yes, free account [2], [14] | No | Yes, open source |

### Strengths and weaknesses

Table: Strengths and weaknesses of the existing solutions

| Solution | Strengths | Weaknesses for this problem |
|---|---|---|
| Stedi Guides | Guides are machine-readable and validate documents directly; pre-built guides for popular retail and logistics partners; public guide pages to share with partners [1], [7] | A guide is imported from Stedi's own library or built in its editor, not read from the partner's PDF [5], [6]; no comparison between partners is documented |
| GEFEG.FX | Mature modelling of guidelines with documentation output, validation and a guide comparison view [9], [10] | Commercial; both guides must first be modelled in the tool; no PDF import or page evidence documented |
| TIBCO Foresight EDISIM Comparator | The closest solution: compares a new partner's guideline with those of existing partners, checks requirement, maximum use, codes and lengths, and prints a difference report [4, pp. 1–3] | Paper guides must be defined by hand in Standards Editor first [4, p. 1]; does not report syntax rules, dependency notes or element repeat counts [4, p. 3]; commercial; no link to the source PDF |
| EdiNation | Free account; custom specifications in the open OpenEDI format; validation in the browser; its documentation names the same divergences between partners [2], [12], [13] | Specifications are built in its Spec Builder or imported as OpenEDI or SEF; comparison of two specifications is not documented |
| Adobe Acrobat Compare | Works on PDFs directly; shows changes side by side with their pages [15] | Compares text, not X12 structure: two partners' guides differ in layout on almost every line, so real differences are lost in noise; paid product |

### Gaps

- No reviewed solution reads a partner's PDF guide into a model. Every tool starts from a guide modelled in its own editor or imported in its own format [2], [4], [5].
- Comparison of two partners' guides is documented only for tools in which both guides were modelled first, by hand for paper guides [4], [10].
- The closest tool leaves out syntax rules, dependency notes and element repeat counts [4, p. 3], the categories behind the failures that P1 and P2 reported.
- No EDI tool documents a link from a difference to the page of the source document. The only tool that shows pages compares text without any X12 structure [15].
- In the research literature, divergence within one shared standard has been measured in health care [3], [16], but no study was found that measures it between freight X12 guides.

### Related studies

Five studies shape the method of the project. They are not alternatives to the system; each supplies one technique or one warning.

Table: Related studies

| Study | What it shows | What the project takes from it | Limitation for this problem |
|---|---|---|---|
| Kramer [16]: about 3,000 FHIR profiles from 125 implementation guides | Users of one standard profile the same resources heavily and inconsistently | Divergence within a shared standard can be measured at the level of individual requirements | Health care; machine-readable profiles; counts rather than pairwise comparison |
| Meuschke et al. [17]: benchmark of ten PDF extraction tools | Tables remain the weakest element even for the best tools | Do not rely on generic table extraction; verify every extracted value on its page | Academic papers, not specifications |
| Bogner et al. [18]: RESTRuler | Rule-based analysis of OpenAPI files finds design-rule violations with 91% precision and 68% recall | A typed model with explicit rules, evaluated by precision and recall | One specification checked against generic rules |
| Serbout and Pautasso [19]: histories of 3,075 web APIs | Changes between specification versions can be classified automatically as breaking or not | Classification of changes; basis for comparing two revisions of one guide | Versions of one API over time, already machine-readable |
| Rahm and Bernstein [20]: survey of schema matching | Element-level and structure-level, linguistic and constraint-based matchers | X12 defines segment, position, loop and element, so a constraint-based structural matcher suffices | Generic schemas; no EDI |

## 4. Baseline and technology choices

### Selected baseline

The project measures itself against three baselines, each answering a different question.

1. **Current practice: manual comparison.** An integration engineer reads both PDFs and compares them by hand: 3–5 hours (P1) and 4–8 hours (P2) per specification, with differences in footnotes found only after production failures. These hours cover a whole guide, while the usability sessions measure a single divergence, so the sessions measure the manual baseline directly: each engineer finds divergences of the same kind by hand in the two PDFs and with the system, a different divergence each time so that the second search does not profit from the first (S5).
2. **Automated baseline: line diff of the extracted text.** `diff` of the `pdftotext -layout` output of two guides is the reproducible equivalent of a generic PDF comparison such as Acrobat Compare [15]. It uses no model of the standard, so it shows what the structural model adds. On the reference labels we measure the share of reference divergences that appear in its output (recall) and the share of its reported changes that match a reference divergence (precision).
3. **Closest existing tool: TIBCO Foresight EDISIM Comparator.** It is a functional benchmark, not an experimental one, because it needs a commercial licence and hand entry of every guide [4, p. 1]. The comparison matrix states what the project adds beyond it: reading guides from PDF, syntax rules and dependency notes, and the source page of every finding.

The technical starting point is the prior-work prototype (Section 2): rule-based extraction from the PDF text layer and structural alignment by X12 key. The course extends it to a running system and evaluates it; it does not replace it.

### Technology choices

Table: Technology choices and trade-offs

| Decision | Choice | Alternatives considered | Trade-off accepted | Why it suits the problem |
|---|---|---|---|---|
| Reading PDF text | Poppler `pdftotext -layout` with a parser per layout family | pdfplumber, PyMuPDF, learned layout and table models | Every new layout family needs a parser; an unknown layout is rejected, not guessed | Guides generated by EDI authoring tools keep their columns in the text layer; output is deterministic; the same text layer verifies every excerpt. Tables remain the weakest element for generic tools [17]. pdfplumber is the fallback for layouts whose columns do not survive |
| Extraction service | Python standard library behind a small HTTP service | Same code in Go; Java | Two languages in one system | Python has the richest PDF ecosystem for fallbacks; the service boundary keeps the extractor replaceable |
| Backend | Go with Gin | Python with FastAPI; Java with Spring Boot | A second language for the team | Comparison is CPU-bound code over in-memory requirement sets; one static binary; the backend owner uses Go daily |
| Storage | PostgreSQL: guides and versions as tables, requirements as JSONB; the reference corpus as JSON files in Git | MongoDB; files only | More setup than plain files | Versions with foreign keys and queries by partner; a guide is compared as a whole, so one JSON document per version; Git gives review and diff of the reference data |
| Extractor–backend interface | HTTP with JSON, contract `guide.schema.json` | Subprocess call of a CLI; message queue | Timeouts for long PDFs | Independent deployment; a 30-page guide is extracted in about 0.1 s, so a queue is not needed |
| Comparison method | Structural alignment by X12 key, one rule per category; free text flagged for review | Text similarity; comparison by a large language model | Requirements written only as prose are not judged automatically | Deterministic and traceable to both pages; P1 and P2 saw language models invent code lists and qualifiers; X12 defines the keys, so a constraint-based structural matcher fits [20] |
| Web viewer | React with TypeScript, types generated from the OpenAPI contract | Server-rendered Go templates; Vue | A separate build toolchain | Side-by-side tables with filters and a PDF page panel; typed contract with the API; team experience |
| Delivery | Docker Compose; GitHub Actions | Manual setup; another CI service | Build time in CI | The system starts with one command; every pull request re-runs extraction, evidence check and comparison on PDFs downloaded and checked by SHA-256 |
| Task tracking | YouTrack board | GitHub Projects; Jira | The board lives outside GitHub | Tasks with owner, acceptance criteria, deadline and milestone; task IDs in branches, commits and pull requests |

### Candidate data

Table: Data for development and evaluation

| Set | Guides | Size | Use |
|---|---|---|---|
| Development | C.H. Robinson [21], KBX [22], Domtar [23] | 85 pages, 118 requirements normalized by hand | Writing and testing the parsers and comparison rules |
| Held-out | Infor Nexus [24], FCA US [25], AAFES [26] | 344 pages, 107 requirements (31, 48 and 28) normalized by hand before the extractor is run on them | Extraction evaluation (S1, S2) |
| Comparison reference | All aligned requirement pairs of the guide pairs | Labels by Asylan Usen and Anuar Zhenissov working independently by written rules; accepted at Cohen's kappa of at least 0.80 | Comparison evaluation (S3) and the text-diff baseline |
| Further candidates | Other public 214/004010 guides from carrier and shipper portals; 204 and 210 guides of the same partners | Selected by the criteria of the held-out set | Extension of the corpus |

The held-out guides were selected by four criteria: a public PDF with a text layer; transaction set X12 214, release 004010; coverage of truckload shipments; a partner other than C.H. Robinson, KBX and Domtar. Infor Nexus publishes a guide for mode TRUCK, and FCA US one guide for all modes including truck. AAFES names no transport mode; the team records its guide as truckload by a decision taken when the guide was chosen.

Every guide is fixed by the SHA-256 of its PDF and its revision. The held-out guides were normalized without running the extractor on them, so the evaluation measures how the parsers generalize rather than how well they fit the guides they were written for.

The comparison reference is labelled by Asylan Usen and Anuar Zhenissov, who do not write the comparison rules, so the labels do not follow the rules they are meant to test. The labels are accepted at a Cohen's kappa of at least 0.80, the lower bound of strong agreement [27]. Below it, the labelling rules are revised and the pairs are labelled again. Once the threshold is met, the remaining disagreements are resolved together before the evaluation.

### Evaluation metrics

- **Extraction:** recall and precision of requirement keys, and accuracy per field, against the hand-normalized held-out guides (S1, S2).
- **Comparison:** precision = correct "different" findings / all "different" findings reported; recall = correct "different" findings / all reference divergences; F1, per category (usage, code lists, repetition, syntax rules), for the system and for the text-diff baseline (S3).
- **Reference labels:** agreement of the two labellers per category as Cohen's kappa, κ = (p_o − p_e) / (1 − p_e), where p_o is the observed agreement and p_e the agreement expected by chance; the labels are used only at κ ≥ 0.80.
- **Traceability:** share of findings with pages on both sides, share of excerpts found on their page (S4).
- **Usability:** task success, actions (a click, a filter change or a page switch) and time per task, with the system and by hand in the two PDFs, in sessions with 3–5 engineers (S5).

Results are reported as measured. Layouts the parsers do not support and categories where a target is missed are reported as such; a positive result is not assumed.

## 5. Conclusion

Partners publish their X12 requirements as PDF guides that differ from each other and from the standard, and integration engineers compare these PDFs by hand, which takes hours per guide and lets differences hidden in footnotes reach production. The reviewed tools either model and validate one partner's guide (Stedi, EdiNation), compare guides only after both are modelled by hand (TIBCO EDISIM Comparator, GEFEG.FX), or compare PDFs as text without any structure (Acrobat). None reads the partner's PDF, compares syntax rules and dependency notes, and links each difference to its source page; no published study measures these differences for freight X12 guides.

The project fills this gap with a system that extracts requirements from guide PDFs into one model with page evidence, aligns them by the keys the X12 standard defines, classifies differences in usage, code lists, repetition and syntax rules, and shows them side by side with the source pages. The MVP targets X12 214/004010 and is evaluated on held-out guides against manual comparison and a text-diff baseline, with targets fixed in advance (S1–S7). The prior-work prototype already shows the approach on three guides; the course turns it into a running system and measures how well it generalizes.

## Licences and permissions

Table: Third-party software and its licences

| Component | Used for | Licence |
|---|---|---|
| Go toolchain and standard library | Backend, command line | BSD-3-Clause |
| Gin | REST API | MIT |
| pgx, go-playground/validator | Database access, request validation | MIT |
| PostgreSQL | Requirement store | PostgreSQL Licence |
| Python standard library | Extraction service | PSF-2.0 |
| Poppler `pdftotext` | Text layer of the PDFs | GPL-2.0 or GPL-3.0; run as a separate program, not linked |
| React, React Router | Web viewer | MIT |
| TypeScript | Web viewer | Apache-2.0 |
| Vite, Vitest, openapi-typescript | Build, tests and API types of the viewer | MIT |
| Overpass and Overpass Mono fonts | Viewer typography | SIL OFL 1.1 |
| check-jsonschema | Schema validation in CI | Apache-2.0 |
| Graphviz | Architecture diagrams | EPL-1.0 |
| Docker Engine and Docker Compose | Deployment | Apache-2.0 |
| GitHub Actions, YouTrack | CI, task board | Hosted services used under their free plans |

- **Implementation guides [21]–[26]** are the copyright of their publishers and are publicly available on their websites. The repository stores their source URL, SHA-256 hash, page numbers and short excerpts as evidence for research use; the PDFs themselves are not redistributed, and CI downloads the development guides from the publishers' URLs.
- **Vendor documentation [1], [2], [4]–[15]** is cited, not copied, apart from short quotations.
- **User discussions** are recorded anonymously by role and company type.
- **Credentials and confidential data:** the repository contains no credentials and no confidential partner data.
- **Licence of the project:** the repository is public but does not declare a licence yet; the team will add an open-source licence.

## AI Use Statement

This statement covers the PA1 deliverables: this report and the project charter.

- **Tool.** Claude (Anthropic), used through Claude Code, a command-line assistant with access to the team's local files.
- **Learning the topic.** Explanations of the basic concepts the work relies on: X12 implementation guides, PDF text extraction, schema matching, and evaluation measures such as F1 and Cohen's kappa.
- **Report preparation.** Mapping the assignment brief to the team's existing diploma materials; drafting and editing the text of this report and the charter from the team's diploma report, repository and decisions; formatting the references in IEEE style.
- **Sources.** Searching vendor documentation and checking that links and DOIs open and that cited pages state what the text claims.
- **Document build.** Adapting the script that converts the Markdown source to DOCX and PDF.

Not produced by AI: the problem, the user discussions, the pilot and held-out corpora, the design decisions and the success targets come from the team's own work. Every figure in the report is taken from the repository at tag `pre-defense-1` or from pull request #36.

**How the output was checked.** Figures were traced to their files in the repository and every reference was opened before submission. Each member reviewed the sections they defend; the review of Section 4, for example, corrected the size of the held-out set, the selection criteria of the guides and the agreement threshold for the reference labels.

**Prompt log.** Key prompts are kept in the Capstone repository: <https://github.com/nurashi/EDI-identifier-capstone>.

## References

[1] Stedi, "What is an EDI guide?," Stedi Docs. [Online]. Available: https://www.stedi.com/docs/edi-platform/guides/what-is-a-stedi-guide

[2] ediFabric, "Create and import EDI specs in EdiNation," ediFabric Docs. [Online]. Available: https://www.edifabric.com/docs/edination/create-and-import-edi-specs.html

[3] E. Coiera, "The standard problem," *J. Amer. Med. Inform. Assoc.*, vol. 30, no. 12, pp. 2086–2097, 2023, doi: 10.1093/jamia/ocad176.

[4] TIBCO Software Inc., *TIBCO Foresight EDISIM Comparator User's Guide*, version 6.20.0, May 2021. [Online]. Available: https://docs.tibco.com/pub/fsp_edisim/6.21.0/doc/pdf/TIB_fsp_edisim_6.21.0_fscompar.pdf

[5] Stedi, "Import Stedi guides," Stedi Docs. [Online]. Available: https://www.stedi.com/docs/edi-platform/guides/import-guides

[6] Stedi, "Advanced: Build Stedi guides," Stedi Docs. [Online]. Available: https://www.stedi.com/docs/edi-platform/guides/customize-guides

[7] Stedi, "Public guides," Stedi Docs. [Online]. Available: https://www.stedi.com/docs/edi-platform/guides/public-guides

[8] Stedi, "Pricing." [Online]. Available: https://www.stedi.com/pricing

[9] GEFEG mbH, "GEFEG.FX." [Online]. Available: https://www.gefeg.com/en/gefeg-fx/

[10] GEFEG mbH, "Now featuring JSON schema guides with GEFEG.FX – 2024-Q2," 2024. [Online]. Available: https://www.gefeg.com/en/news/2024/06/now-also-develop-json-schema-guides-with-gefeg-fx-gefeg-fx-2024-q2/

[11] TIBCO Software Inc., "Introduction to TIBCO Foresight EDISIM," TIBCO Foresight Instream 9.3.0 documentation. [Online]. Available: https://docs.tibco.com/pub/fsp-instream/9.3.0/doc/html/intro/1Introduction_to_TIBCO_Foresight_EDISIM.htm

[12] ediFabric, "Free X12 and HIPAA EDI validator in your browser | EdiNation." [Online]. Available: https://www.edifabric.com/edination.html

[13] ediFabric, "OpenEDI: An open format for EDI specifications based on OpenAPI." [Online]. Available: https://www.edifabric.com/openedi/

[14] ediFabric, "EDI toolkit pricing." [Online]. Available: https://www.edifabric.com/pricing.html

[15] Adobe, "Compare two versions of a PDF file in Adobe Acrobat," Adobe Acrobat User Guide. [Online]. Available: https://helpx.adobe.com/acrobat/using/compare-documents.html

[16] M. A. Kramer, "Reducing FHIR 'profiliferation': A data-driven approach," in *AMIA Annu. Symp. Proc.*, 2022, pp. 634–643. [Online]. Available: https://pmc.ncbi.nlm.nih.gov/articles/PMC10148270/

[17] N. Meuschke, A. Jagdale, T. Spinde, J. Mitrović, and B. Gipp, "A benchmark of PDF information extraction tools using a multi-task and multi-domain evaluation framework for academic documents," in *Information for a Better World: Normality, Virtuality, Physicality, Inclusivity* (Lecture Notes in Computer Science, vol. 13972). Cham, Switzerland: Springer, 2023, pp. 383–405, doi: 10.1007/978-3-031-28032-0_31.

[18] J. Bogner, S. Kotstein, D. Abajirov, T. Ernst, and M. Merkel, "RESTRuler: Towards automatically identifying violations of RESTful design rules in web APIs," in *Proc. IEEE 21st Int. Conf. Softw. Archit. (ICSA)*, 2024, pp. 123–134, doi: 10.1109/ICSA59870.2024.00020.

[19] S. Serbout and C. Pautasso, "How many web APIs evolve following semantic versioning?," in *Web Engineering: ICWE 2024* (Lecture Notes in Computer Science, vol. 14629). Cham, Switzerland: Springer, 2024, pp. 344–359, doi: 10.1007/978-3-031-62362-2_25.

[20] E. Rahm and P. A. Bernstein, "A survey of approaches to automatic schema matching," *VLDB J.*, vol. 10, no. 4, pp. 334–350, 2001, doi: 10.1007/s007780100057.

[21] C.H. Robinson, *Truckload TL Carrier X12-214 Implementation Guide*, version 1.7 Final, 2022. [Online]. Available: https://www.chrobinson.com/en-us/-/media/chrobinson/documents/carrier-specs-docs/carrier-specs-dec-2020/chr-truckload-tl-carrier-x12-214.pdf

[22] KBX Technology Solutions, *ASC X12 4010 214: Transportation Carrier Shipment Status Message*, 2023. [Online]. Available: https://kbx.com/wp-content/uploads/2025/09/KBXTECH214-1.pdf

[23] Domtar Industries, *Paper Transportation EDI Implementation Guidelines: ASC X12 4010 214 Transportation Carrier Shipment Status Message*, 2008. [Online]. Available: https://www.iconnect-corp.com/specifications/vendors/Domtar/214SPECS_toolkit.pdf

[24] Infor Nexus, *214 Transportation Carrier Shipment Status Message, Mode TRUCK, X12 4010*, version 18.6, 2019. [Online]. Available: https://developer.infornexus.com/axml/integration/Milestone/v310/MIG/Milestone310_In_X122144010_TRUCK_MIG.pdf

[25] FCA US, *STARS 214 Shipment Status, X12 4010*, 2023. [Online]. Available: https://ps.nafta.extra.fcagroup.com/sites/itb-ebus/Shared%20Documents/214STARSShipmentStatus.pdf

[26] Army and Air Force Exchange Service, *214 Transportation Carrier Shipment Status Message, Version 004010*, 2009. [Online]. Available: https://www.aafes.com/edi/PDF/214v41.pdf

[27] M. L. McHugh, "Interrater reliability: the kappa statistic," *Biochemia Medica*, vol. 22, no. 3, pp. 276–282, 2012, doi: 10.11613/BM.2012.031.
