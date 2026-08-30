# Parameter Mapping

## Mapping Table

| Parameter ID | Config Path | Implemented Value | Source Paper ID | Evidence (quote/figure/table) | Decision Type | Notes |
|---|---|---|---|---|---|---|
| generation | timing.generation_duration | 120s | S2014 | Instruments, AU training uses 2min items | direct | Not separate4min assessment |
| items | task.conditions | brick,tin_can,towel | S2014 | Ordinary objects in AU procedure | adapted | Brick/tin can from assessment; towel original |
| blocks | task.total_blocks/total_trials | 1/3 | S2014 | Multiple object generation | inferred | No8-session training claim |
| response | stimuli.editor | Whole editable buffer | S2014 | Typed solutions | adapted | Newline/semicolon separators; no idea RT |
| readiness | stimuli.ready | Until space | S2014 | Computerized administration | inferred | Object concealed until generation |
| saved | timing.saved_duration | 1s | S2014 | Automatic next item | inferred | Neutral acknowledgement |
| scoring | scripts/coding.py | Four independent outcomes | S2014 | Fluency,originality1–5,categories | adapted | Feasibility1–5 added; no global score |
| blinding | scripts/coding.py | Two anonymous coding files | S2014 | Independent trained raters | adapted | No actual raters/ICC claimed |
| geometry | window/stimuli | 1280x800,pix,SimHei | S2014 | Object name and text entry | inferred | Chinese adaptation |
| seed | task.overall_seed | 125031 | S2014 | Random presentation | inferred | Native balanced schedule |

Native multi-character text commits require the PsyFlow TextBox2 caret/style adapter validated in this build. OS Chinese IME remains unverified; synthetic native Unicode events are verified.
