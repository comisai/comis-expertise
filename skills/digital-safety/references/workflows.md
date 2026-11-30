# Workflows

The step-by-step workflows of the digital-safety skill. `SKILL.md` keeps the rules
and a one-line summary of each.

## Workflow: a suspicious message or link

1. Save the message (the .eml if possible, so headers come too) and run
   `safety scam <file>`, or `safety scam --text "<pasted text>" --channel
   text`. For a bare link, `safety link <url>`.
2. Tell the owner the verdict, the signs in plain words and the `do` list.
   See `references/scams.md` for how to read headers, look-alike domains
   and the common scripts (tolls, tasks, gift cards, tech support).
3. If money or information already went out, go to the breach workflow.
4. Offer to draft the reports listed (ReportFraud.ftc.gov, the phishing
   forwarding addresses, IC3); the owner files them.

## Workflow: security checkup

1. Ask what the owner uses: phones and computers, social media, smart-home
   devices, how many people share work accounts. Run `safety checkup
   --devices <list> --uses <list> --team <n>`. Start at `--level essential`.
2. Work through `next` a few items at a time. Explain each with `safety
   item <id>`; record progress with `safety mark <id> done|skipped`.
3. For each important account (email, bank, password manager, phone
   carrier, work tools), run `safety 2fa <service>` and `safety track
   <name> --twofa on|off`. `safety accounts --todo` is the to-do list.
4. Passwords follow NIST SP 800-63B-4: at least 15 characters when used
   alone, unique, in a password manager. See `references/checkup.md`.
5. Offer a monthly schedule that runs `safety checkup` and `safety
   accounts --todo` and reports what is left.

## Workflow: breach, takeover or loss

1. Name the kind: `breach` (a service was breached), `takeover` (someone
   is in an account), `email` (the email account), `identity`, `card`
   (charges the owner did not make), `device` (remote access) or `paid`
   (the owner paid a scammer, with `--paid-by`).
2. Run `safety breach <kind> [--paid-by M] [--learned D] [--statement D]
   --save`. Give the owner the steps in order and the dates in `clocks`.
3. Mark steps as the owner reports them: `safety step <incident>
   <step-id>`. `safety incidents` shows what is left.
4. To check whether a password is in breach data, prefer the password
   manager's own breach report. `safety pwned` is the alternative; see
   `references/breach.md` for how the owner gets a hash without sharing
   the password.

## Workflow: accounts and subscriptions

1. Ask for a year or more of card or bank statements as CSV, or a list of
   email senders. `safety subs <statement.csv>` finds repeating charges;
   `safety find <file>` matches lines or senders to known services.
2. Ask the owner which to keep, cancel or delete, and record it:
   `safety track <name> --action cancel|delete`.
3. `safety cancel <service> [--kind delete] --name "<name>" --account
   <email>` gives the deletion link, difficulty, steps and a draft email.
   The owner fills any brackets, sends it or follows the link, then
   `safety track <name> --status requested`.
4. If charges continue after cancelling, use the card dispute steps in
   `safety breach card`. See `references/accounts.md`.
