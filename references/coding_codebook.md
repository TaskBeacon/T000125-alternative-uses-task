# AUT coding protocol v1

This original rubric has not been normed or piloted. Two trained humans must independently code each anonymous item. Each receives only rater_A.json or rater_B.json plus this file, not the manifest, demographics, hypothesis/group labels, other ratings or adjudication. Do not put identity details into participant responses. Research coordinator retains manifest.json privately; rater_id is a study rater code. Do not publish real participant text. Repeat administrations can be recognized from content; procedural blinding is imperfect.

Before collecting data, preregister the object set, this codebook, scoring definitions and coder training; train on a separate dataset. Freeze definitions before main coding. Do not claim a measured interrater reliability until actual ratings exist. The software checks distinct entered identities and declarations; it cannot authenticate identities or prevent communication.

Set reviewed=true even for empty items. Give every candidate all fields: valid boolean (understandable actual use related to object; reject random strings, mere features, impossible/incomplete descriptions), duplicate_of integer or null, category, originality1–5, feasibility1–5, note. Duplicate is semantic redundancy within one item and must refer to an earlier valid nonduplicate response. Do not rely on exact-string deduplication. A conventional use may be valid but should receive low originality; unusualness is measured separately. Do not penalize nonstandard grammar alone.

Originality:1=ordinary/default use;2=small modification;3=uncommon but readily associated use;4=unusual functional recombination;5=exceptionally remote yet interpretable use. Judge against the stated object and cultural context; no sample-frequency inference or automatic model judgment. Feasibility:1=impossible;2=unlikely without major unstated changes;3=plausible with reasonable modifications;4=clearly workable;5=straightforward and convincing. Ambiguous ideas require explanatory notes; do not invent missing content.

Category codes (one primary purpose per candidate): support_weight=weight/support; construction=building/structure; container=holding/storage; protection=padding/safety; cleaning=cleaning/absorption; clothing=wear/accessory; play_art=game/art-making; sound_signal=sound/signaling; tool=implement/manipulation; decoration=display; gardening=plant care; other=purpose outside these definitions with mandatory detailed note. This is an original codebook, not a claimed reproduction of the source taxonomy. When purposes overlap choose the main intended function; adjudicate category disagreements. Multiple unrelated purposes in one segment should be resolved in a prespecified data-cleaning step before creating both packs; never let raters edit the source independently.

Both raters attest independence and identity blinding. Disagreement on valid, duplicate relation or category, or a difference>1 on either rating, withholds all metrics until third-person adjudication. Copy the disputed response's item_id and response_id plus every coding field and a reason to adjudication.json. The judge must use a third rater code. Smaller numerical differences are averaged. Original rating files remain unchanged.

Four metrics are separate, per object: fluency=count of valid unique ideas with mean/adjudicated feasibility>=3; originality=mean originality of those eligible ideas; flexibility=number of their categories; feasibility=mean feasibility of all valid unique ideas, also report feasible_proportion. Zero eligible ideas yields fluency0/flexibility0 and originality=null; no valid unique ideas yields feasibility=null. No sum, percentile, norm or clinical interpretation. Online fields remain null/pending even for blank buffers until this workflow runs.

### Preparing a research pack

Use reduced rows with run_mode=human, synthetic_fixture=false, a three-digit study code, trial ID, schedule seed, matching object label and requested duration of 120 seconds. Preserve the exported segment count and pending status. A valid blank is the empty string. A missing buffer fails validation. A synthetically filled or unidentified row rejects the entire import. The command supports one or more object records, including a subset for a documented analysis.

The private manifest now stores a digest of the entire source row as well as its text. The scorer verifies the linkage, source and reconstructed candidate list before processing ratings. These checks detect accidental changes and cannot authenticate the data source. Legacy packs lack the new digest. Keep their original version with their source records and original ratings for reproducibility. Use new packs only with verified current exports.

### Commands from the task root

```powershell
python scripts/coding.py pack --input outputs/human/session.csv --out coding_private/session
python scripts/coding.py score --manifest coding_private/session/manifest.json --a coding_private/session/rater_A.json --b coding_private/session/rater_B.json --adjudication coding_private/session/adjudication.json --out coding_private/session/scores.json
```

For H exports use downloaded reduced JSON/CSV with the same command. The Python scoring utility is shipped unchanged in both repositories; no browser upload or network transfer is needed. Do not run score on incomplete files expecting estimated scores: it deliberately fails or emits pending_adjudication with metrics=null.
