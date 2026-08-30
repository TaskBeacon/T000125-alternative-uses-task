# Stimulus Mapping

## Mapping Table

| Condition | Stage/Phase | Stimulus IDs | Participant-Facing Content | Source Paper ID | Evidence (quote/figure/table) | Implementation Mode | Asset References | Notes |
|---|---|---|---|---|---|---|---|---|
| `brick` | generation | object_prompt,editor,generation_hint,entry_hint | 砖头; text editor; unusual feasible uses | S2014 | Instruments: brick | psychopy_builtin | config/config.yaml | Chinese named object |
| `tin_can` | generation | object_prompt,editor,generation_hint,entry_hint | 空铁罐; text editor; unusual feasible uses | S2014 | Instruments: tin can | psychopy_builtin | config/config.yaml | Empty metal can translation |
| `towel` | generation | object_prompt,editor,generation_hint,entry_hint | 毛巾; text editor; unusual feasible uses | S2014 | Training: common objects | psychopy_builtin | config/config.yaml | Original ordinary object |
| all | instruction | instruction | Chinese task,duration and delimiter rules | S2014 | AU training instruction | psychopy_builtin | config/config.yaml | Original adaptation |
| all | ready | ready | Next object readiness,space to begin | S2014 | Computerized administration | psychopy_builtin | config/config.yaml | No object preview |
| all | saved/good_bye | saved,good_bye | Text preserved,no creativity feedback | S2014 | Timed next item | psychopy_builtin | config/config.yaml | Neutral addition |
