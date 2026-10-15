# Transactions and rules

## Getting the data

The command reads a file each time and keeps no copy of the transactions.

| Source | How the worker gets it | What the command reads |
| --- | --- | --- |
| YNAB | Comis's `ynab` skill, transactions since a date, saved as JSON | `date`, `payee_name`, `category_name`, `amount` (thousandths of a dollar), `memo`, `account_name`, split lines, transfers |
| SimpleFIN Bridge | Comis's `simplefin` skill, accounts with transactions, saved as JSON | each account's `name` and its transactions' `posted` (or `at`, `transacted_at`), `amount`, `description`, `payee`, `memo` |
| Firefly III | Comis's `firefly` skill, transactions saved as JSON with `type`, `source_name`, `destination_name`, `category_name` | the sign comes from `type`: withdrawal is money out, deposit money in, transfer is left out of spending |
| A bank or app CSV | the owner's export | a date column and either an amount or debit and credit columns; payee or description, category, memo, account and type when present |

Notes on files:

- A JSON file may be one document or a stream of objects, as `jq` prints.
- Dates like `03/04/2026` are read month first. Add `--date-format dmy`
  for day first. ISO dates and Unix timestamps are always understood.
- Amounts may carry `$`, commas, parentheses, a trailing minus or `DR`/`CR`.
- A YNAB category of `Uncategorized` and a Firefly `(no category)` count as
  no category. YNAB's `Ready to Assign` counts as income.
- SimpleFIN keeps at most 90 days per request and expects few requests a
  day, so save the answer and reuse it.
- Firefly saved without `type` has no sign; the command warns.

## Rules

A rule has conditions and actions. When the conditions hold, the actions
change the transaction. This follows Actual Budget's rules design,
reimplemented here.

```
money rule add --if 'imported_payee contains amzn' --set payee=Amazon --stage pre
money rule add --if 'payee is Amazon' --if 'outflow gt 50' --set category=Household
money rule add --if 'payee one-of Shell | Chevron | Exxon' --set category=Gas
money rule add --if 'notes matches ^ref [0-9]+' --append 'notes= (checked)' --stage post
```

Fields:

| Field | Holds |
| --- | --- |
| `imported_payee` | the original payee or description from the bank, never changed by rules |
| `payee` | the payee after rename rules; starts as the imported payee (YNAB's cleaned payee name when present) |
| `category`, `account`, `notes` | text from the file or set by earlier rules |
| `amount` | signed: money out is negative |
| `outflow`, `inflow` | the amount as a positive number, only for money out or only for money in |
| `date` | the transaction date |

Operators:

| On text | On amounts and dates |
| --- | --- |
| `is`, `is-not`, `contains`, `not-contains`, `matches` (regular expression), `one-of`, `not-one-of` (values split by `\|`) | `is`, `approx`, `between` (two values), `gt`, `gte`, `lt`, `lte` |

Text comparisons ignore case. `approx` on an amount allows 7.5 percent
either way; on a date, two days either way. `date is 2026-09` matches a
month and `date is 2026` a year.

Actions: `--set category=`, `--set payee=`, `--set notes=`, `--set
account=`, and `--prepend notes=` or `--append notes=`. `--any` makes a
rule match when any condition holds instead of all.

### Order

1. Stages run in order: `pre`, then `default`, then `post`. Put payee
   renames in `pre` so category rules see the clean payee. Put a rule that
   must override everything in `post`.
2. Within a stage, rules run from least to most specific, so the more
   specific rule runs later and wins. Each condition scores by operator:
   `is` and `is-not` 10, `one-of` and `not-one-of` 9, `approx` and
   `between` 5, `gt`, `gte`, `lt`, `lte` 1, `contains`, `not-contains`
   and `matches` 0. A rule whose conditions are all exact (`is`, `is-not`,
   `approx`, `one-of`, `not-one-of`) scores double. Ties run in the order
   the rules were added.
3. Each rule runs once, on the transaction as earlier rules left it.

`money rule list` shows the running order and each score. `money rule test
--payee '<text>' --amount <n>` shows which rules match a made-up
transaction and the result.

### Categories already in the file

A category in the file is the owner's own choice (in YNAB, Firefly or the
bank's export). `money categorize` keeps it and lists any rule that
disagrees under `conflicts`. Show conflicts to the owner: either the rule
is too broad or the old category was a slip. `--overwrite` lets rules win.
`--out <file>` writes every transaction with its category, where the
category came from and which rules ran.

## Learning rules

`money learn <file>` looks at each payee's latest five transactions. When
the owner chose the same category for at least three of them, and no rule
already gives that category, it suggests a `default`-stage rule. When the
payee's text varies (store numbers, reference codes), the suggestion uses
`payee contains` with the common start of the names; check it is not too
broad. When an existing `payee is` rule sets a different category, the
suggestion replaces it. This follows Actual Budget's automatic category
rules, which also need three of the latest five.

Never add a suggested rule without the owner's yes. Read the suggestions
out as plain sentences: "Kroger: Groceries, chosen 4 of the last 4 times."

## Kinds and budgets

Each category has a kind, which decides how reports count it:

| Kind | Counts as |
| --- | --- |
| `essential` | spending the owner must keep paying (rent, groceries, insurance, minimum payments) |
| `flexible` | other spending; the default for a category with no kind |
| `income` | money in |
| `saving` | money moved to savings or investments, not spending |
| `transfer` | moves between the owner's own accounts, left out |

Transfers that the source marks as transfers (YNAB transfer payees,
Firefly transfers) are always left out. The owner decides which categories
are essential; ask rather than guess.

## Writing back

The command never changes YNAB, SimpleFIN or Firefly III. To recategorize
there, prepare the list (`--out`), show it to the owner and, if they want,
propose each change through the connected skill; the Gate asks the owner
before any write.
