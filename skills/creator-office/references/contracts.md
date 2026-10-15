# Reading a brand contract

Contract terms are where creators lose the most money without noticing:
usage rights given away for nothing, exclusivity without a fee, 60 or 90
days to pay with no late fee, unlimited revisions, and no kill fee. This
checklist helps the owner read a contract and ask good questions. It is a
reading aid, not legal advice, and it is not a template contract. The owner
negotiates and signs; you never sign, and you never agree to terms on the
owner's behalf.

## Running the check

```text
creator contract <contract.pdf|.docx|.txt> [--deal <id>]
```

Each clause comes back `flag` (wording that should prompt a question),
`found` (present, no flag), `missing` (absent and it matters) or `absent`
(absent, often fine). `terms` lists what the command could extract: days to
pay, usage months or "perpetual", exclusivity length, revision rounds, kill
fee percent and the live period. With `--deal`, `differences` compares them
with the deal record. The scan matches wording sentence by sentence; it
cannot understand a clause. Read every flagged and missing clause in full,
and skim the rest.

## Read in this order

Money first, then rights, then risk.

1. **Payment terms.** What starts the clock (the invoice, the posting date,
   the end of the campaign), how many days, and who pays. A pay-when-paid
   clause ties the creator's payment to the brand paying the agency. Ask for
   net 30, or a deposit on signing for larger deals.
2. **Late payment and kill fee.** Without a late-payment clause the owner
   relies on the general law where they are. Without a kill fee, a cancelled
   deal can leave finished work unpaid.
3. **Usage rights.** Where the brand may use the content (its own organic
   channels, paid ads, website, email, print), for how long, and whether it
   may edit it. "Perpetual", "irrevocable", "worldwide" and "all media now
   known or hereafter devised" mean forever and everywhere. Brands treat
   paid usage of creator content as one of their most valuable rights, so
   it is priced separately, per month (`references/rates.md`).
4. **Paid amplification (whitelisting).** The brand runs the post as an ad,
   often from the creator's handle (Spark Ads, Partnership Ads, dark posts).
   It needs a time limit, a platform list and the platform's partner tools,
   never the creator's password.
5. **Exclusivity.** Name the competitors or the narrow category, the start
   and the end, and the fee.
6. **Revisions and approval.** A number of rounds, response times for both
   sides, and approval deemed given if the brand goes quiet. "Until the
   brand is satisfied" or "sole discretion" has no limit.
7. **Deliverables.** Each item with platform, length and date; how long it
   stays live. "Remain live permanently" is a forever obligation.
8. **Ownership.** "Work made for hire" or an assignment of "all right, title
   and interest" hands over the copyright. A license limited by use, media
   and time lets the creator keep it.
9. **Name, likeness, voice and AI.** Watch for AI training, synthetic
   versions or a "digital replica" of the creator; they outlast the deal.
10. **Morality clause.** Make the triggers specific and mutual, and keep pay
    for delivered work.
11. **Disclosure.** The FTC can hold both the brand and the creator liable
    for an undisclosed paid post (16 CFR 255.1). The contract should require
    a clear disclosure; a clause asking the creator to hide the relationship
    is a hard no.
12. **Claims and scripts.** Health, money and results claims need the
    brand's proof; the creator can be liable for claims beyond their own
    experience. Talking points beat a word-for-word script.
13. **Indemnity, confidentiality, renewal, disputes.** Mutual indemnity
    capped at the fee; non-disparagement that ends with the deal and never
    blocks an honest opinion; renewal only at a new agreed rate; disputes
    near home, with small claims available.

## Lines not to cross

Bring these to the owner as reasons to walk away or to get a lawyer:

- a request to hide the paid relationship or skip the platform label;
- a request for passwords or account access;
- AI training, synthetic media or a digital replica of the creator;
- perpetual, worldwide ownership of the content for a one-off fee;
- an obligation to refund fees at the brand's sole discretion.

## The reply

Draft one email with the owner's questions and proposed changes, clause by
clause, in plain words. Quote the clause, then the ask:

```text
Hi <name>,

Thanks for sending the agreement. A few changes before I sign:

1. Payment (section <n>): could we make this net 30 from my invoice?
2. Usage (section <n>): organic reposting on your channels for <months>
   months. Paid usage is <amount from the rate card> per month.
3. Revisions (section <n>): two rounds included, further rounds at <amount>.
4. Kill fee: 50% if cancelled after the brief is approved, 100% after
   delivery.
5. Disclosure: every deliverable will carry a clear "Ad" disclosure and the
   platform's paid partnership label.

Happy to talk any of these through.

<owner's sign-off>
```

Run `creator lint <draft> --kind reply --sources <contract file>` before the
owner sees it. Amounts come from the saved rate card or the owner.

## When to bring in a lawyer

Suggest an entertainment or media lawyer before the owner signs when the fee
is large for the owner, the deal runs longer than a few months, it
transfers ownership or likeness rights, it includes AI or replica rights, or
anything is unclear after the questions above. A state bar's lawyer
referral service can find one; many states also have a volunteer lawyers
for the arts group that helps creators at low cost.

## Sources

The checklist, explanations, questions and counters are written for this
skill. The point that brands treat paid usage as one of their most valuable
rights, that exclusivity costs more, and that one review round is normal
come from the brand-side `influencer-marketing` skill in marketingskills
(https://github.com/coreyhaines31/marketingskills, commit 55ff469422c3,
MIT), turned around for the creator. Endorser liability: 16 CFR 255.1(d)
to (f), https://www.ecfr.gov/current/title-16/chapter-I/subchapter-B/part-255/section-255.1.
