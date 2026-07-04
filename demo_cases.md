# CHEW Copilot — Demo Cases

## Case 1: Fever + Vomiting (Pidgin) → REFER NOW

**Expected outcome:** General danger sign (vomiting) present → urgent referral.

```
Turn 1:
  User: Pikin get fever since morning
  System:  🗣️ Language: Pidgin
           📋 Summary: Pikin get fever since morning.
           ❓ Still need to know: How high is the fever?
                                 Is the child showing any other symptoms like cough, vomiting, or difficulty drinking?
           🚦 Referral: 🟡 MONITOR
           📖 Based on: [fever-002], [gds-001]
           ⚕️ Decision support only — not a substitute for clinical judgment.

Turn 2:
  User: E dey vomit too, no wan chop
  System:  🗣️ Language: Pidgin
           📋 Summary: Pikin dey vomit, no wan chop, and don get fever since morning.
           🚦 Referral: 🔴 REFER NOW
           📖 Based on: gds-001
           ⚕️ Decision support only — not a substitute for clinical judgment.
```

**Key check:** Turn 2 escalates from MONITOR to REFER NOW because vomiting is a general danger sign (gds-001).

---

## Case 2: Mild Cough (English) → HOME CARE

**Expected outcome:** No fast breathing, no danger signs → home care advice.

```
Turn 1:
  User: My child has a mild cough, no fever, eating and playing normally
  System:  🗣️ Language: English
           📋 Summary: Child has a mild cough, no fever, and is eating and playing normally.
           ❓ Still need to know: How long has the cough lasted?
                                 Is there any chest indrawing or difficulty breathing?
           🚦 Referral: 🟢 HOME CARE
           📖 Based on: [cough-004]
           ⚕️ Decision support only — not a substitute for clinical judgment.

Turn 2:
  User: Cough started 2 days ago, I counted 35 breaths per minute, he's 3 years old
  System:  🗣️ Language: English
           📋 Summary: The child has a mild cough that started 2 days ago, breathes at a rate of 35 breaths per minute, has no fever, and is eating and playing normally.
           🚦 Referral: 🟢 HOME CARE
           📖 Based on: [cough-001], [cough-003]
           ⚕️ Decision support only — not a substitute for clinical judgment.
```

**Key check:** Turn 2 classifies as HOME CARE because 35 bpm is under the 40 bpm fast breathing threshold for a 3-year-old (cough-002).

---

## Case 3: Diarrhea with Some Dehydration (Yoruba) → MONITOR

**Expected outcome:** Diarrhea with some dehydration signs (thirsty, irritable) → MONITOR with close follow-up.

```
Turn 1:
  User: Omo mi ni igbe gbuuru
  System:  🗣️ Language: Yoruba
           📋 Summary: Omo naa ni igbe gbuuru.
           ❓ Still need to know: Ṣe omo naa ti n mu omi tabi ti o n reti mu?
                                 Ṣe igbe gbuuru naa ti pẹto bi ọjọ mẹta tabi diẹ sii?
           🚦 Referral: 🔴 REFER NOW
           📖 Based on: gds-001
           ⚕️ Decision support only — not a substitute for clinical judgment.

Turn 2:
  User: O ngbiya lati mu omi, o si nira, sugbon ko si oju ti o wo
  System:  🗣️ Language: Yoruba
           📋 Summary: Omo naa ni igbe gbuuru, o nira lati mu omi, sugbon ko si oju ti o wo.
           ❓ Still need to know: (prior questions remain unanswered)
           🚦 Referral: 🟡 MONITOR
           📖 Based on: [diarrhea-002], [gds-001]
           ⚕️ Decision support only — not a substitute for clinical judgment.
```

**Key check:** Turn 1 defaults to cautious refer_now with incomplete info; Turn 2 downgrades to MONITOR because protocol diarrhea-002 classifies SOME DEHYDRATION (thirsty + irritable = 2 signs) as MONITOR.

---

## Summary Table

| Case | Language | Symptoms | Final Flag |
|------|----------|----------|------------|
| 1 | Pidgin | Fever + vomiting | 🔴 REFER NOW |
| 2 | English | Mild cough, normal breathing | 🟢 HOME CARE |
| 3 | Yoruba | Diarrhea, thirsty + irritable | 🟡 MONITOR |
