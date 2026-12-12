# Task Logic Audit

Written before implementation, 2026-08-31, from supplied methods and original Stevenson et al. (2014) Frontiers full text, doi:10.3389/fnhum.2014.00827, Instruments / Creative ideation.

## 1. Paradigm Intent

Alternative Uses Task (AUT): generate unusual but possible uses for ordinary objects. Independent outcomes are human-validated fluency, originality, flexibility and feasibility. No sum or global creativity score. Source S2014 separates 4min tin-can/brick assessment, 20s oral AU/OC, and 2min typed training. This original Chinese behavioral adaptation uses the 2min generation duration; it is neither a normed test nor the complete training intervention.

## 2. Block/Trial Workflow

One block, three ordinary object trials: brick, tin_can, towel. Built-in balanced BlockUnit.generate_conditions with equal weights (null resolved natively), fixed seed125031 and shuffled order. All three labels passed into thin run_trial; no task factor RNG there. Three objects and Chinese labels are adaptation/inference, not claimed as original training list.

Participant sequence: global Chinese instructions until space; each trial ready screen with no upcoming object until space; generation shows object plus text editor for exactly120s; offset closes and preserves entire final buffer; neutral saved screen for1s; next ready. Goodbye until space. No early submit or correctness feedback. Entire text buffer is editable during the window, unlike source per-answer submission; this intentionally eliminates entry-loop overhead but changes revision/visibility and provides no individual-idea RT. Blank/partial buffers persist. Newline or semicolon separates candidate ideas. A final nonblank segment is a candidate even without delimiter; humans assess completeness. Escape uses framework abort.

## 3. Condition Semantics

brick: 砖头; tin_can: 空铁罐; towel: 毛巾. These names, not images, are displayed. All are alternative-use prompts, never category word retrieval. Static Chinese instructions and stimulus templates are config-defined with SimHei. No examples are shown during generation, to avoid priming. Editing buffer resets each item. QA/sim use shortened windows, clearly synthetic prefilled text, and synthetic continuation actions; they do not establish participant text-entry behavior.

## 4. Response and Scoring Rules

Text input occurs in native editable textbox during fixed-duration StimUnit.capture_response with Return registered as a nonterminating editing key and terminate_on_response=False. The final buffer is recorded as generation_response_text, including uncorrected text; no guessed semantic scoring. Segments are delimited by newline, ASCII or Chinese semicolon. submitted_segment_count is an unvalidated diagnostic only. Human metrics are null with coding_status=pending_human_review in online output, including blank trials until review.

Offline coding pack: randomized opaque item IDs; two separately shuffled rating files with no participant/session/group/time fields and no other rater scores. Private linkage remains separate, excluded from public releases. Raters independently code relevance/validity, within-object duplicate relation, semantic category, originality1–5, feasibility1–5 and notes. They see all ideas for each anonymous object item so semantic duplicates can be identified. Original codebook categories are fixed before scoring, with OTHER plus mandatory note. Duplicate links must point to an earlier candidate in that item and cannot chain to rejected/duplicate candidates. Scores are withheld if any coding is missing or structural disagreements remain; two ratings of originality/feasibility differing by more than1 also require a separate adjudicator with reason. Smaller numerical disagreements are averaged. Adjudication must name a third person. Rater identities and signed independence attestations are required but cannot be technically authenticated. Preserve all independent ratings and disagreement report; no fabricated ratings or reliability. Fluency=count valid unique feasible ideas (feasibility>=3); originality=mean originality of that same eligible set; flexibility=distinct semantic categories in that set; feasibility=mean rating across valid unique ideas and separately feasible proportion. Empty eligible set produces fluency0/flexibility0, originality null; no valid unique ideas gives feasibility null. Report per object, no composite. Existing source uses original rating/category evidence; feasibility scale/cutoff and adjudication are explicit original additions.

## 5. Stimulus Layout Plan

1280x800 white window in pixels. Global instructions height26,wrapWidth1080 centered. Generation heading object at(0,260),height42; short instruction at(0,195),height24; textbox at(0,-10),size(1050,280),letterHeight26,left alignment; delimiter/window note at(0,-220),height22. Explicit separation; no overlapping concurrent text. Neutral saved and ready screens centered,height28. Browser may scroll within long text rather than resize page; native textbox wraps. Actual rendering and Chinese input checked; no hardware calibration claim.

## 6. Trigger Plan

Native wait screens have no onset marker API and export phase timestamps only. Mock behavioral markers: experiment_start1; generation_onset20; no-Return timeout21 (conditional; next saved onset30/native close stamp bound every completed window); saved30; experiment_end99. No per-idea trigger or RT claimed. Native flip timestamps and web monotonic elapsed interval describe software timing, not hardware-calibrated onset. Do not compute subsecond RT from integer core.getAbsTime().

## 7. Architecture Decisions (Auditability)

main.py owns normal PsyFlow setup, instruction, built-in condition block and persistence. run_trial.py uses next_trial_id, set_trial_context, StimUnit phase methods and to_dict. No drawing loop/timer/controller is implemented locally. src/utils.py validates the protocol, splits final text into candidates and returns pending coding fields. Offline scripts/coding.py implements task-specific anonymization, validation, adjudication and independent metrics. No browser app shell or framework in H repo. Reuse infrastructure only, not verbal-fluency or RNG paradigm logic.

## 8. Inference Log

Chinese wording/objects, three-item session, seed, geometry, whole-window editable buffer, separators, final incomplete segment policy, readiness/break screens and 1s neutral save phase are original pragmatic adaptations. 120s is directly taken from source training duration, not source 4min assessment. Offline double-blind-to-identity two-rater pack improves procedural blinding; it is not a randomized double-blind experiment. Original category codebook and feasibility thresholds need preregistration, cultural/language piloting and real rater training. No norms, actual ratings, pilot sample, ICC or validity are invented. Semantic originality is human rating, not lexical novelty or response count.

Native framework contract note: strict simulation rejects empty valid-key lists. Return is therefore registered as an editing event but never terminates generation; hit only means a Return key was seen, not a valid use or correct/creative answer. Text, not this key, is scored offline.

Validation repair: each item rebuilds its editor via StimBank.rebuild to reset caret as well as text. Shared PsyFlow43e52fb splits multi-character input into native single-codepoint insertions,repairing confirmed caret/style corruption. No task-local input engine.


### December 2026 audit

The web task uses a multiline editor with an empty response key list during generation. The browser receives Enter for editing because the shared stage runner cancels default handling for any registered response key. The stage lasts 120 seconds and captures the complete final buffer. Return events and conditional marker 21 are native-only. Use generation onset and saved onset to compare windows. Both implementations preserve the fixed object plan and the recorded schedule seed. Research coding validates the run mode, source record and linkage before scoring.
