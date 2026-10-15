# Letters and statements

Drafts for the owner to read, edit, sign and send. Fill every bracket from
the owner's papers, then run `home lint <file> --sources <papers>`. Keep
each letter short, factual and polite: the numbers, the rule and the
request. Never threaten, never accuse, never promise an outcome. The owner
adds the loan or parcel number in the final copy; keep it out of the
tracker and notes.

## 1. Tolerance refund request (after closing)

Send to the lender's address for correspondence, within the 60 days after
closing if possible (the lender's own deadline to cure).

```
[Owner name]
[Mailing address]
[Date]

[Lender name]
[Lender address]

Re: Loan closed on [closing date], loan number [loan number]

Dear [Lender name],

I compared my Loan Estimate dated [Loan Estimate date] with my Closing
Disclosure dated [Closing Disclosure date]. The following charges are
higher than the good-faith limits in 12 CFR 1026.19(e)(3) allow:

- [Charge]: estimated $[amount], charged $[amount] (zero tolerance).
- Charges in the 10 percent category: estimated $[total], charged
  $[total], limit $[limit], over by $[excess].
- Lender credits: estimated $[amount], given $[amount].

Under 12 CFR 1026.19(f)(2)(v), excess charges are cured by a refund and a
corrected Closing Disclosure within 60 days after consummation. Please
refund $[amount] and send me the corrected Closing Disclosure, or explain
in writing which revised Loan Estimate and changed circumstance you relied
on for each charge.

Sincerely,
[Owner name]

Enclosures: Loan Estimate, Closing Disclosure
```

Before closing, the same points go in an email to the loan officer as
questions, with the `home le-cd` list attached.

## 2. PMI cancellation request (12 U.S.C. 4902(a))

```
[Owner name]
[Mailing address]
[Date]

[Servicer name]
[Servicer correspondence address]

Re: Request to cancel private mortgage insurance, loan number [loan number]

Dear [Servicer name],

I ask you to cancel the private mortgage insurance on my loan under the
Homeowners Protection Act, 12 U.S.C. 4902(a).

The original value of the home was $[original value], the lesser of the
sales price and the appraised value at closing. My principal balance
[is scheduled to reach / has reached] 80 percent of that value, $[80
percent figure], as of [date]. I am current on my payments and have a good
payment history. There is no subordinate lien on the home.

Please tell me promptly what evidence you require that the value has not
declined below the original value, and confirm in writing when the
insurance will be cancelled and when premiums will stop.

Sincerely,
[Owner name]
```

Track it: `home track add --kind pmi --label "PMI request sent" --due
<date plus 30 days>`. If the request was for automatic termination that
has not happened, say instead: "Under 12 U.S.C. 4902(b), the insurance
should have terminated on [date], when my balance was first scheduled to
reach 78 percent of the original value, and I was current on that date.
Please confirm the termination and return any unearned premiums, which
4902(f) requires within 45 days."

## 3. Property-tax appeal: statement of value

Use the county's own form when it has one; this text goes in its reasons
box or as an attachment.

```
Property: [address]
Tax year: [year]          Assessed value: $[assessed]
Owner's opinion of market value as of [valuation date]: $[value]

Reason: The assessed value is higher than the market value of the
property as of [valuation date]. [Number] open-market sales of similar
homes near the property, adjusted for differences in [size, age, time of
sale], indicate a value of $[low] to $[high], with a central value of
$[central]. The attached table lists each sale, its date and price, and
each adjustment.

[If any: The county's record lists [field] as [value]; the correct
[field] is [value], shown by [document].]

[If any: The property has [condition defect], shown in the attached
photos and the repair estimate of $[amount] from [contractor].]

Attachments: comparable sales table, [photos, repair estimates, appraisal]
```

Leave out the tax bill, any increase in it and personal hardship.

## 4. Questions for the lender before closing

```
Hello [loan officer],

Before closing on [date], I have these questions about the Closing
Disclosure dated [date]:

1. [Charge] rose from $[amount] to $[amount]. Which revised Loan Estimate
   and reason does this rely on?
2. Is [settlement or title provider] an affiliate of [lender]?
3. The APR moved from [x]% to [y]%. Will this need a new three-day review
   period?

Thank you,
[Owner name]
```
