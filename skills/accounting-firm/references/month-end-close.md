# Month-end close for bookkeeping clients

Adapted from the close-management and reconciliation skills (finance
plugin) and the month-end-prep skill (small-business plugin) of Anthropic's
knowledge-work-plugins, Apache License 2.0; shortened for a small client,
connectors replaced by CSV exports, and changed as listed in NOTICE.

The firm reads the client's books through exports the owner or client
provides (QuickBooks, Xero or another ledger, and bank statements). The
command never writes to a ledger. Every adjusting entry, reclassification
and message to the client is the preparer's decision.

## The checklist

`firm close start <client> --month 2026-09` creates the tasks with due
dates counted in business days after month end (T+1 to T+5, skipping
federal holidays): statements, cash, uncategorized items, bank
reconciliation, processor payouts, duplicates, receipts, payroll,
receivables and payables, recurring entries, the remaining balance sheet,
the profit and loss review, sign-off and the packet. `firm close list`
shows status; `firm close done <client> --month <m> <task> [...]` marks
tasks. Open tasks appear in `firm due`.

## Reconciliation

```
firm close rec --bank bank.csv --ledger ledger.csv --month 2026-09 --bank-balance 5000 --ledger-balance 5000
```

**CSV shape.** A header row with a date column and either an amount column
or debit and credit (or withdrawal and deposit) columns. Money in is
positive, money out negative. Optional: payee or description, a transaction
id, and an attachment column in the ledger export. Dates may be 2026-09-30
or 09/30/2026.

**Rules** (from `data/close.json`):

- A bank line matches a ledger line with the same sign, within 2 days and
  under 0.50; a difference of a cent or more is listed as a near match.
- Bank-only lines are labeled as a bank charge or interest to record when
  the description says so, otherwise "missing in the ledger".
- Ledger-only lines are deposits in transit or outstanding payments, aged
  0-30, 31-60, 61-90 and over 90 days.
- Possible duplicates: same payee, amount within 0.01, at most 5 days
  apart. Rows sharing a transaction id are one split transaction, never a
  duplicate. The window is a filter, not a guarantee; widen the look for a
  vendor the client is unsure about.
- Missing receipts: payments over 25 with no attachment, when the export
  has an attachment column; otherwise ask the client.
- With both balances, a bank reconciliation: bank balance plus deposits in
  transit plus outstanding payments, against the ledger balance plus the
  bank-only items, and the difference.

## Gotchas

- **Gross against net.** A processor's report shows the gross sale; the
  bank and ledger show the net payout after fees. Compare net to net, or
  every line looks wrong by the fee.
- **Refunds** are negative processor lines; match them to credit memos,
  not deposits.
- **Splits.** One purchase split across categories appears as several
  ledger rows with the same id.
- **Bills keyed twice** in a ledger that holds bills as documents (Xero)
  sit unpaid with no bank line; scan bills, not only bank lines.
- **Open flags.** Do not send the packet with open items. Each flag is
  resolved or deferred by the client or owner in writing, and deferred items
  go on the packet's action list.

## The packet

After sign-off: the profit and loss and balance sheet, the reconciliation
summary, open items with their ages, the questions for the client and a
short plain-English note on the month. The owner sends it.
