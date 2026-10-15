# Standard agreements and their cover pages

The skill fills Common Paper's standard agreements. Each one has two parts:

1. **Standard Terms**, the same for every deal, posted at a fixed address
   and never edited. A new version gets a new address, so a signed contract
   always points at the words both sides saw.
2. **A cover page** with the per-deal terms: the parties, dates, fees,
   caps, governing law. The cover page incorporates the Standard Terms by
   reference and wins if the two conflict. A term left off the cover page
   means "none" or "not applicable", and the clause that uses it does not
   apply.

The owner fills the cover page; nobody edits the Standard Terms. Any change
to a standard clause goes on the cover page under "Other Changes", in plain
words, so both sides can see it.

Common Paper says a committee of over 40 attorneys, from technology vendors,
procurement teams, boutique firms and large firms, wrote each agreement.
That makes them a fair starting point, not a guarantee that they suit the
owner's work or place.

## Which agreement

| Situation | Agreement |
| --- | --- |
| A first project with a client: design, writing, code, research, advice | `psa` (Key Terms plus SOW 1) |
| A later project with a client who signed the `psa` | `sow` |
| Talks before a project, sharing confidential plans both ways | `mnda` |
| You will handle personal data for an EU, EEA or UK client from outside those places | `dpa`, beside the `psa` |
| The client insists on its own paper | `contract review` instead (see `client-paper.md`) |

Not covered: employment, one-way NDAs, selling a software product or a
subscription, partnerships, and anything where the client's master
agreement already governs the work. Say so and suggest a lawyer.

## The Professional Services Agreement (`psa`)

The Key Terms are legal choices; the SOW holds the business terms. Ask the
owner each decision below in plain words, and record the answer.

**Parties.** Legal names and mailing addresses. A sole trader uses their own
name, or their business name if registered. New York and Illinois freelance
laws ask for names and addresses or contact details on the contract.

**Effective Date.** Usually the date of the last signature.

**Governing Law and Chosen Courts.** Whose law decides a dispute and where
it is heard. The owner's own state or country is usually cheapest for the
owner. Never pick a place for the owner; ask. If the client is elsewhere,
the owner decides whether to accept the client's place.

**General Cap Amount.** The most either side can owe the other for most
claims. Common Paper's options: a multiple of the fees paid or payable in
the 12 months before the claim (such as 1x), a fixed amount, or the greater
of the two. Leaving it out does not mean zero; it means no cap at all, so
the command requires an answer.

**Covered Claims.** The indemnities: who protects whom against claims by
outsiders. `standard` uses Common Paper's committee defaults: the provider
covers claims that the deliverables infringe someone's rights, that the
provider's staff are found to be the client's employees, and the provider's
gross negligence, fraud or willful misconduct; the client covers claims
from its own materials and its own gross negligence, fraud or willful
misconduct. Drop part (a) of the provider's claim when there are no
deliverables.

**Increased and Unlimited Claims.** Optional. Increased Claims sit under a
higher cap (a "supercap"); Unlimited Claims have no cap. Each is a real
risk; ask whether the owner's insurance covers it.

**Insurance Minimums, Additional Warranties, DPA, Customer Policies,
Security Policy.** Optional rows. Leave them out unless the client asks.

**Publicity.** The Standard Terms forbid announcing the deal. `public` lets
the owner name the client as a customer; `private` allows it only in
non-public settings. Many freelancers want `public` for their portfolio.

### The SOW inside the `psa`

See `sow.md` for scope, deliverables, acceptance and payment. Two choices
carry legal weight:

- **Time of Assignment.** `payment`: the client owns each deliverable once
  its fees are paid. `creation`: the client owns it as it is made, paid or
  not. Common Paper's guide calls the first provider-favorable (it keeps the
  owner's leverage when a client stops paying) and the second
  customer-favorable. Recommend asking for `payment`; the owner decides.
- **Third-Party Materials.** Fonts, stock photos, open source libraries,
  music. If the owner procures them, the owner must get every license the
  client needs (Standard Terms 2.4(b)).

What the Standard Terms already give the owner, so the owner need not ask:
the client must cooperate (1.2); scope changes need a written Change Order
(1.3); deliverables are accepted if not rejected within the Rejection
Period (1.4); fees are non-refundable except prorated prepaid fees on
certain terminations (4.1); undisputed amounts must still be paid on time
during a dispute (4.4); a final invoice for fees accrued before termination,
unless the client ended the agreement for the owner's uncured breach (5.3(d)). Note what they do not give: neither side may end an active SOW
just for convenience, so there is no kill fee clause to fill.

## The SOW alone (`sow`)

For a later project with a client who signed the `psa`. It names the Key
Terms Effective Date of that signed agreement and repeats only the
business terms.

## The Mutual NDA (`mnda`)

Fields: the purpose (how shared information may be used), the Effective
Date, the MNDA Term (years, or until ended), the Term of Confidentiality
(years from the Effective Date, with trade secrets protected for as long as
they stay trade secrets, or forever), governing law and the courts.

The Standard Terms say "the laws of the State of", so the form is written
for a US state. For another country's law, add a modification on the cover
page or use a local form; the command warns. Keep the Term of
Confidentiality at least as long as the MNDA Term, or information shared
late gets less protection.

## The Data Processing Agreement (`dpa`)

Common Paper built it for one shape: a client in the EU, EEA or UK who is a
controller or processor, the owner as processor or subprocessor, and
personal data moving to the owner outside those places. It is not meant for
processing that stays inside the EU or EEA, for controller-to-controller
work, or for privacy laws other than the GDPR. Its cover page also fills
the annexes of the EU's standard contractual clauses (parties, the data and
processing, security measures, subprocessors). The command fills the
fields, but tell the owner plainly: a privacy professional should check the
annexes, especially Annex II (security measures), before anyone signs.

## Files and formats

`contract new` writes Markdown, and a .docx too with `--docx` when
python-docx is present (otherwise Comis's documents skill converts the
Markdown). By default it attaches a copy of the Standard Terms "for
convenience only", as Common Paper's own cover pages do; `--no-terms`
leaves only the reference. Every document keeps Common Paper's license
line and link, which the license requires and Common Paper asks to keep.

The attached copy differs from the posted version in formatting only (see
`sources.md`); the words match.
