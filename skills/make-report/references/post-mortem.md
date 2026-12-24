# Post-mortem (RCA) structure

Open this when the report explains something that broke. Pass
`kind="post-mortem"`. This file sets the sections only. The house rules in
[the skill](../SKILL.md) (header, numbering, tables, labels, look) apply
unchanged. The order follows Atlassian's incident post-mortem template.

The title starts with "Post-mortem: " and then says what broke.

| Section, in this order | What it answers | Usual form |
| --- | --- | --- |
| 1 Incident summary | What happened, who was hit, why, is it over | Question and answer table |
| **2 What happened** |  |  |
| 2.1 Leadup | Which changes made it possible | Table: date, change, effect |
| 2.2 Fault | What broke, and under which conditions | Decision flow, screenshots |
| 2.3 Impact | How many people, crashes, hours | Table, plus a donut for a true share |
| **3 How we handled it** |  |  |
| 3.1 Detection | Who or what noticed, and how late | Table, with the gap in words |
| 3.2 Response | What was done, and how fast | Table: action, time, status |
| 3.3 Recovery | What restores service, and is it done | Table: step, status |
| 3.4 Timeline | Every key event, one time zone | Table: when, event, source |
| **4 Why it happened** |  |  |
| 4.1 Five whys | Each answer leads to the next question | Numbered table |
| 4.2 Root cause | One sentence | One sentence in `p()`, naming the faulty value or step |
| 4.3 Backlog check and recurrence | Was it known, has it happened before | Question and answer table |
| **5 What we do next** |  |  |
| 5.1 Lessons learned | Went well, went badly, got lucky | Three-column table |
| 5.2 Corrective actions | Fix, prevent, detect, limit harm | Table: action, type, owner, status |
| 6 Appendix | Test evidence, and what was not tested | Tables with screenshots |

The bold rows are group headings (`h2`); the kit writes the numbers.

## Rules

- **Blameless.** Name changes, checks and gaps, never the person who wrote the
  code. People appear only as owners of an action they already hold.
- **Status is honest.** The incident is Open until users have the fix. A merged
  or tested fix is not a recovery.
- **Times come from records**: crash tool, code host, build tool, messages.
  Never from memory. Use one time zone and name it.
- **Owners are real.** Write "To agree" for an action nobody has accepted, and
  "Proposed" as its status.
- **Unknowns stay visible.** If nobody checked whether an alert fired, say so.
- The last "why" ends at a missing check or process, not at a person or at
  "human error".
- Root cause is one sentence. If it needs two, the five whys stopped early.
- Keep every section, with these names, in this order. When one does not apply,
  give it a one-row table with `chip("Not applicable")` and the reason. The build refuses a missing or renamed section.
