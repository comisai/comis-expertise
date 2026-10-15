# Planning the owner's own digital estate

Adapted from the Digital Estate Inventory skill by Dean H. Saxe and
contributors (https://github.com/digital-estate-inventory/digital-estate-inventory,
commit c554c92, content licensed under CC BY 4.0,
https://creativecommons.org/licenses/by/4.0/). Changes: the twelve sessions
are condensed into the inventory categories the `estate` command keeps;
the wording is new; credentials are never recorded, only where they are
kept; jurisdiction research and plugins are left out. The "accounts without
passwords" table and the wishes list follow Ralph Hightower's end-of-life
plan (https://github.com/RalphHightower/EOL-RalphHightower, CC0 1.0).

This is an inventory and orientation, not a legal estate plan. A will,
powers of attorney, a healthcare directive and any trust are made with a
lawyer; this sits beside them.

## The one rule

The plan records **where** each credential is kept, never the credential.
"1Password, Family vault, entry 'Chase'" or "notebook in the home safe" is
right. A password, PIN, recovery phrase, backup code, Apple access key or
full account number is refused by the command. If the owner types one,
do not repeat it, do not save it, and suggest they change it if it was
shared anywhere unsafe.

## Start small

Offer two paths:

1. **The keys first (about an hour).** The password manager and where its
   emergency kit is, the primary email, the phone number and carrier, the
   main devices, and the one person who would act. This prevents most of
   the damage.
2. **The full inventory**, in several sittings, by category.

A partial plan with gaps flagged is better than none. Never block on a
missing detail: record what is known and move on; `estate plan gaps` lists
the rest.

## Categories (`--category`)

- **keys**: password manager (and its emergency access feature, if it has
  one), primary email, phone number and carrier, phone and computer
  unlock, hardware security keys and which accounts they protect. If the
  phone plan lapses the number can be reassigned and text-message codes
  stop. Note any account that uses only a passkey or only a hardware key.
- **money**: banks, cards, investments, retirement accounts, payment apps,
  loans, crypto. For crypto, record where the recovery phrase or hardware
  wallet is kept; without it the funds are lost. Note which card pays which
  bill, and how often (insurance is often yearly).
- **insurance**: life, health, disability, long-term care, home, car;
  pensions and benefits.
- **property**: home, vehicles, safe deposit box (record the bank and
  branch, and where the key is kept).
- **digital-property**: domains, websites, code, business and client
  accounts. Note renewal dates; a lapsed domain can be lost.
- **media**: photos, videos, documents, backups. Say which matter most.
- **devices**: computers, phones, smart home, home network.
- **social**: social media and messaging. Record the wish: memorialize,
  close, keep or download then close.
- **subscriptions**: streaming, software, memberships. Mark family plans
  the household relies on, and anything that must keep being paid
  (`--essential`).

For each account: `--credentials-at`, `--second-factor` (how the second
step works, for example "authenticator app on my phone"), `--legacy`
(set, not-set, not-offered, unknown) and `--wish`.

## People (`estate plan person`)

Executor, backup executor, legacy contacts, a technical helper, the lawyer,
accountant and insurance agent. After each name ask: "Does this person know
they have this role?" If not, it is a gap. A plan nobody knows about does
not work. If two people both have roles, they should have each other's
contact details.

## Documents (`estate plan doc`)

Record where each original is: will, trust, powers of attorney, healthcare
directive, insurance policies, deeds and titles, beneficiary forms, tax
records, certificates, the password manager's emergency kit, any legacy
access key. The map records locations, not contents. Originals stay where
they are; scanned copies in the password manager help the executor find
them quickly. Beneficiary designations can override a will; suggest the
owner check them with their lawyer.

## Wishes (`estate plan wish`)

Funeral or memorial, obituary, music for the service, pets and who cares
for them, what to do with equipment and collections, photos to keep or
share, accounts to delete, and whether family may use AI tools to recreate
the owner's voice or likeness. A wish guides the family; a will binds. Wishes
that matter belong in documents the lawyer prepares too. Instructions may
use "must" for what has to happen and "may" for what is allowed, as Ralph
Hightower's plan does.

## Death and incapacity

Ask both: "What happens if you die?" and "What happens if you cannot act
for six months?" Legacy contacts do not work for a living person; a power
of attorney does, and bills must keep being paid.

## Keeping it current

Review once a year and after a marriage, divorce, birth, move, new job or
new device (`estate plan reviewed`). Once a year the executor should try to
open the password manager from the emergency kit alone, without the owner's
help; the test that matters is whether they can do it. Check that legacy
settings are still on.

## The executor brief

`estate plan brief --out <file.md>` writes it; see
`references/executor-brief.md` for what makes it usable.
