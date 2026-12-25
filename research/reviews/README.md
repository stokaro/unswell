# Reviews on real texts

A review record runs every catalog rule on a real text. A reader then
judges a sample of the findings under each rule's own statement. The
question is one: is the construction the rule names present in prose a
reader could act on? The record names the reader, the tool commit, the
configuration, and the counts, and it says what the judgments do not
establish. It is the review item of
[ADR 0037](../../docs/adr/0037-diagnostics-not-authorship.md).

Under [ADR 0041](../../docs/adr/0041-assistant-review-acceptance.md), the
maintainer accepts assistant review for diagnostic development and rule
acceptance. The review identifies its actual author and measures behavior
against that author's judgments on the stated sample. It shows where a
diagnostic finds the intended construction and where it fires without a
useful reason. It also records missed defects when whole pages are annotated.
Independent human review is not a prerequisite for this work.

- [2026-12-25-wording-network](2026-12-25-wording-network/README.md):
  a small convolutional network over frequent words and parts of speech
  separates a model's page from a human page with the same content, AUC 0.943 on
  posts where the index had 0.774. Its first threshold failed the bar for human
  pages; a stricter one held on 1,037 new pages. It is the third reading of the
  page index.

- [2026-11-08-source-role-rescue](2026-11-08-source-role-rescue/README.md):
  four exact new source pages distinguish empty narration from real tasks,
  safety qualifications, links, and a different quality claim. The unchanged
  technical-profile CLI misses two of three narrow positives and partially
  diagnoses one; this is an exposed development baseline, not an improvement.

- [2026-11-08-operator-triage](2026-11-08-operator-triage/README.md):
  an offline, repository-held-out category/operator filter improves exposed
  whole-page usefulness from 77.4% to 84.9% but reduces FULL-event recall to
  45/57 and retains five unresolved supplied edits. The unchanged gates fail;
  no detector, label, or prospective material changes.

- [2026-11-08-rubric-transfer](2026-11-08-rubric-transfer/README.md):
  a paired 24-call Ptah screen found that examples from 11 other repositories
  improved agreement with prior assistant grades from 6/12 to 8/12 but lost
  three of six accepted diagnoses. All 16 admitted edits were separately
  assessed safe. The registered gate failed; no #349 qualification or
  product change is claimed.

- [2026-11-08-real-source-admission-transfer-v2](2026-11-08-real-source-admission-transfer-v2/README.md):
  the same source-conditioned judge failed on 24 real-text cases: 14/24
  archived-grade agreements, 11/12 accepted retained, only 3/12 uncertain
  withheld, and one unsafe plus three unresolved edits. The v1 host-permission
  stop is preserved separately. No #349 qualification or product change.

- [2026-11-08-evidence-flip-pilot](2026-11-08-evidence-flip-pilot/README.md):
  a 16-call source-conditioned pilot passed its exposed synthetic preflight
  at 15/16 decisions, four of four evidence-flip pairs, and nine safe
  edits. A contradiction-versus-absence error remains; no original
  #349 event or product qualification is credited.

- [2026-11-08-counterfactual-admission](2026-11-08-counterfactual-admission/README.md):
  16 frozen synthetic source variants test whether a diagnosis follows its
  actual contextual evidence. The unchanged CLI delivered five overlapping
  warnings but none expressed the eight positive fixed diagnoses. This is
  a baseline gap, not a new candidate or #349 qualification.

- [2026-10-07-separated-admission](2026-10-07-separated-admission/README.md):
  complete original-event recall improves from 96/123 to 104/123 after separate
  necessity and actual-advice judgments. All 36 pages are available, but the
  whole-page cohort has 77.4% useful criticisms and five unresolved suggestions.
  The candidate is rejected; the record includes losses, review load, all six
  component subsets, and public accounting checks.
- [2026-09-30-tetra-import](2026-09-30-tetra-import/README.md): Go import and
  independent replay of the pinned public editor-revision corpus preserve all
  192 source records. Eight paper groups are quarantined for source problems;
  the artifact assigns no editorial labels or product qualification.

- [2026-09-30-reviewed-claims](2026-09-30-reviewed-claims/README.md):
  the public source-role snapshot on 13 complete sources preserves 358 declared claims from
  254 migrated parents. One parent is declined and 549 stay unreviewed; the
  original pool, labels, and recall denominator remain unchanged. Its downstream
  consumer accounts for every original claim through audit, rewrite, and
  selection; pending stages cannot pass as completed review.

- [2026-09-30-claim-accounting](2026-09-30-claim-accounting/README.md):
  Go accounting keeps independent claims and support context explicit. The
  unchanged 804-record migration retains 414 and reports 390 invalid originals;
  it claims neither completed rollout nor improved semantic recall.

- [2026-09-30-editorial-references](2026-09-30-editorial-references/README.md):
  published LENS-SALSA and MiniCheck numerical references reproduce locally.
  Both fixed constructed-control screens fail; the record includes public
  predictions, pinned resources, archived runners, and offline verification.

- [2026-09-28-reader-framing](2026-09-28-reader-framing/README.md): infinitive
  document endorsements and generic demonstration invitations add two findings
  on one exposed guide. Three separately pinned pages add none; broad contextual
  recall remains unresolved.

- [2026-09-19-supervised-encoders](2026-09-19-supervised-encoders/README.md):
  Go training of the small encoder raises retrieval from 88 to 108/872 positive
  pieces, below the lexical model's 119/872. Numerical checks pass; no model
  enters the product and broad recall remains unmet.

- [2026-09-19-context-encoders](2026-09-19-context-encoders/README.md): frozen
  small BERT features retrieve 88/872 positive units, below the wider lexical
  model's 119/872. Pure-Go numerical parity passes; broad recall remains unmet.

- [2026-09-19-learned-proposals](2026-09-19-learned-proposals/README.md): four
  compact Go models on the same exposed pages. The strongest retrieves only
  74/872 positive units and does not explain their defects; good diagnostic
  recall remains unmet. No model is promoted into the product.

- [2026-09-19-representation-audit](2026-09-19-representation-audit/README.md):
  a shared-engine audit on 157 exposed complete pages. One prepared unit retains
  the target prose for 920/994 reviewed defects; 54 span protected gaps and 20
  span blocks. These are representation limits, not diagnostic recall. The
  result informs the next learned-feature experiment without changing rules.

- [2026-09-11-ptah](2026-09-11-ptah/README.md): every rule on the Ptah
  repository, one reader, ten findings per rule.
- [2026-09-11-responses](2026-09-11-responses/README.md): every rule on
  the 800 controlled responses, one reader, every finding judged.
- [2026-09-11-unswell](2026-09-11-unswell/README.md): every rule on this
  repository under its own file selection, one reader, ten findings per
  rule.

- [2026-09-13-replay](2026-09-13-replay/README.md): the same pinned inputs
  under old and repaired engines, source-based alignment, revisited samples,
  retained positive controls, and bounded follow-ups.

- [2026-09-17-full-page-recall](2026-09-17-full-page-recall/README.md): complete
  sources annotated before new detector-output review, missed-event recall,
  all-finding dispositions and historical controls. The maintainer accepted these
  single-assistant judgments as diagnostic development evidence.

- [2026-09-17-local-repetition](2026-09-17-local-repetition/README.md): short
  repeated assertions and adjacent-word fixes, with all diagnostic deltas and
  12 newly annotated complete pages. The new pages show no detection gain;
  broad recall and default qualification remain open.

- [2026-09-17-context-recall](2026-09-17-context-recall/README.md): five contextual
  wording warnings recover six more exposed defects. The eleven new pages stay
  at 1/42 detected events, with all diagnostics reviewed. The full-page objective
  remains unmet.

- [2026-09-17-instruction-recall](2026-09-17-instruction-recall/README.md):
  indirect instruction and redundant-predicate rules raise new complete-page
  detections from 4/99 to 12/99. All eight gains occur on one historical Mermaid
  page; Ptah remains at 2/35. The records retain partial matches, review burden
  and the unchanged candidate-budget abstention on a long reference page.

- [2026-09-17-construction-recall](2026-09-17-construction-recall/README.md):
  local grammatical scaffolding raises exposed instruction-page recall from
  12/99 to 27/99; six new complete pages move from 0/32 to 1/32. Existing
  review burden and embedded-program false alarms remain visible.

- [2026-09-17-purpose-recall](2026-09-17-purpose-recall/README.md): contextual
  purpose and reader-claim rules recover ten exposed defects. Six new complete
  pages remain at 1/28, with no new detection; the record retains all 27 misses
  and the distinction between useful examples and broad recall.

- [2026-09-17-verb-scaffolding](2026-09-17-verb-scaffolding/README.md): nested
  action and passive method diagnostics recover three exposed historical defects.
  Six new pages remain at 0/43. Additional post-diagnostic editing observations
  stay separate from frozen recall; Ptah has no measured gain in this iteration.

- [2026-09-17-instruction-clauses](2026-09-17-instruction-clauses/README.md):
  narrated actions and named operations gain four exposed detections but lose
  two under a stricter capability guard. Six fresh pages remain at 4/58, while
  three capability false positives disappear. The complete report retains the
  losses, partial matches and 54 missed events.
- [2026-09-17-claim-budget](2026-09-17-claim-budget/README.md):
  a combined identity/source-map pass removes the long-reference budget
  abstention. All 82 pages retain their findings and assessments; a separate
  generous-budget replay preserves every block activation and its ownership.

- [2026-09-18-clause-grammar](2026-09-18-clause-grammar/README.md): subject,
  capability and reader-attention repairs restore two lost diagnoses and add
  three exposed detections. All 18 sets are remeasured from merged main. Six
  new sources remain at 2/34 full detections; one is a CMake file selected as
  text, so ordinary historical long prose is missing from this sample.

- [2026-09-18-discourse-patterns](2026-09-18-discourse-patterns/README.md): a rejected
  runtime candidate. It adds seven detections on exposed pages but none on twelve
  new pages (2/106 overall, Ptah 0/31). The single new confirmation warning stays
  uncertain; frozen labels, candidate sources and all 19 replayed sets are retained.
