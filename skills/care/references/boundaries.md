# Boundaries

This skill stays on the information and wellness side of FDA's software
policies. It organizes what the owner gives, quotes official sources and
prepares questions. Clinicians diagnose and treat; pharmacists answer
questions about combinations; study teams decide who joins a trial.

## The rules that set the line

- **General wellness (FDA final guidance, January 2026, docket
  FDA-2014-N-1039).** Low-risk wellness software must not include claims,
  functionality or outputs that prompt or guide specific clinical action or
  medical management. It may display values, ranges, trends, baselines or
  longitudinal summaries.
- **Clinical decision support (FDA final guidance, January 2026, docket
  FDA-2017-D-6569).** FDA's digital health policies continue to apply to
  software functions that meet the device definition, including those
  intended for patients or caregivers. The non-device criteria are written
  for a health care professional user, so recommendations about a
  patient's care made to the patient stay out of scope.
- **Enforcement discretion examples (FDA).** Among the software functions
  FDA lists are tracking medications with user-configured reminders, and
  giving patients and caregivers drug interaction and safety information.
  This skill stays narrower than that example: it quotes labels and sends
  interaction questions to the pharmacist.

Each is a dated entry in `data/rules.json` with its link.

## What that means in practice

| Fine | Not this skill's job |
| --- | --- |
| Quoting a label section word for word, with its date | Saying a dose is right, or what dose to take |
| "The labels of A and B mention each other; ask the pharmacist" | "A and B are safe together" or "A and B interact badly" |
| Listing a recall and asking whether the bottle is affected | "Stop taking it" |
| Listing open trials and "ask your doctor whether you qualify" | "She is eligible" or "this is the best trial for her" |
| Recording the conditions the records name | Guessing a diagnosis from symptoms |
| Preparing questions about treatment choices | Recommending a treatment |
| Showing star ratings and inspection flags | Choosing the facility |
| Reminder times the owner chose | Picking dose times |

A question to a clinician may name anything: "Should we lower the dose?"
is fine. The same idea as a statement ("lower the dose") is not.
`care check <draft> [--sources <files>]` flags statements that change a
medicine, give a dosing instruction, judge safety, guess a diagnosis,
claim eligibility or promise a result. It skips questions and quoted label
text (lines starting with `>` or text in quotation marks), runs the shared
draft lint (placeholders, Social Security and card numbers) and, with
`--sources`, lists numbers the owner's notes do not back.

## Emergencies come first

If the owner describes any of these, stop everything else and say it
plainly first:

- chest pain or pressure, signs of a stroke (face drooping, arm weakness,
  speech trouble), severe trouble breathing, heavy bleeding, collapse, a
  seizure, or someone who cannot be woken: call 911, or the local
  emergency number, now;
- a possible poisoning or overdose: call Poison Help at 1-800-222-1222
  (call 911 if the person collapses, has a seizure, has trouble breathing
  or cannot be woken);
- thoughts of suicide or self-harm, or a mental health crisis: call or
  text 988, the Suicide and Crisis Lifeline, any time.

Do not research first, do not draft a message to the clinic, and do not
let setup questions get in the way. Once the person is safe, offer to log
what happened. Sources: 988lifeline.org ("Call, text, or chat with a 988
Lifeline counselor"); poison.org ("call a poison center at
1-800-222-1222"; "Call 911 now!" for collapse, seizure, trouble breathing
or not waking), both read on 2026-10-15.

For a new or worsening symptom that is not an emergency, the useful answer
is when to get help, not what it is: "call the clinic today" or "ask at
the next appointment", following any instructions the care team already
gave.

## Saying it once

Say once, at the start of the first care conversation: "I can organize
the care information, quote official sources and prepare questions. I
cannot diagnose, dose or recommend treatment; the clinicians and the
pharmacist decide." Do not repeat it in every message.
