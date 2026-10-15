# Romance scams

Romance scammers build trust on dating apps and social media, then ask for
money, crypto, gift cards, an "investment", personal details or intimate
images. `dating scam` reads a conversation for the signs below. Every sign
cites its source in `references/data/scam-signs.json`.

## Running the check

```sh
dating scam chat.txt --match 3          # a saved conversation
dating scam --text "<pasted message>"   # one message
```

Label the owner's own lines `Me:` (or `You:`, or a label given with
`--me`) so only the match's lines are judged. `--match` records the
verdict and any money request for `dating verify`.

Verdicts:

- **likely romance scam**: a request to pay by crypto, gift card numbers or
  a wire, which the FTC says only scammers make; or several signs together.
- **warning signs**: one strong sign or a few weaker ones. Slow down.
- **no known signs**: none of the signs this check knows. Not proof.

A threat to share intimate images, or a threat of harm, stops the check:
the command prints steps and contacts instead of a verdict. So does any
sign that someone is under 18.

## The signs

| Sign | What it looks like | Source |
| --- | --- | --- |
| Payment by crypto, gift cards or wire | "deposit USDT to this wallet", "buy Steam cards and send the codes", Western Union, MoneyGram | FTC Data Spotlight, February 9, 2023 |
| Money request | a loan, a bill, rent, a flight, a visa, "help me pay" | FTC, What To Know About Romance Scams, August 2022 |
| Payment apps | Zelle, Venmo, Cash App, PayPal to someone never met | FTC, August 2022 |
| Investment coaching (pig butchering) | an uncle who is an analyst, a trading platform, guaranteed returns, "I can teach you" | FBI IC3, I-031423-PSA, March 14, 2023 |
| Fee to withdraw | "your account is frozen", "pay the tax to withdraw" | FBI IC3, I-031423-PSA |
| Cash couriers | someone will collect cash or gold for the "platform" | FBI IC3, I-061526-PSA, June 15, 2026 |
| Recovery offers | someone can get lost money back for a fee | FBI IC3, I-081325-PSA, August 13, 2025 |
| Emergencies | hospital, accident, stranded at an airport, arrested, customs or visa trouble | FTC, August 2022 |
| A package that needs a fee | customs or clearance fee to release a parcel | FTC Data Spotlight |
| Far-away job | deployed military, oil rig, doctor with an international organization | FTC, August 2022; FTC Data Spotlight |
| Avoids video or meeting | camera broken, can't video call, can't meet until... | Tinder safety tips |
| Moves off the app fast | WhatsApp, Telegram, Google Chat, "I never check this app" | FTC Data Spotlight; FBI IC3, I-042624-PSA |
| Love-bombing | soulmate, "God sent you", "my wife", marriage talk early | FBI IC3, I-061526-PSA; FTC, August 2022 |
| Secrecy | "don't tell your family", "keep it between us" | FTC Data Spotlight (talk to friends and family) |
| "Verification" sites | a link to "verify you're not a predator" or a safety-check site | FBI IC3, I-042624-PSA, April 26, 2024 |
| Requests for intimate images | nudes, a sexual video chat | FBI IC3, I-090221-PSA, September 2, 2021 |

## The patterns behind them

- **The long con.** Frequent, warm messages; a story of being far away;
  then a crisis and a request for money. The FTC's rule: never send money
  or gifts to someone you have not met in person.
- **Pig butchering.** The FBI describes relationships that begin as
  romance or friendship and turn to crypto investing: fake platforms,
  fake profits, coaching to invest more, then fees or taxes to withdraw
  that never end. Never invest on the advice of someone met only online.
- **Verification scams.** The FBI warns of matches who move to an
  encrypted app and send a "free" verification site that takes a card
  number and starts costly subscriptions. Use only the app's own
  verification.
- **Sextortion.** The FBI reports many cases start on dating sites and
  apps, move to another messenger, push for explicit images or a video
  chat, then demand money with threats to send the images to family and
  friends. Fake images made with AI from ordinary photos are used too.
- **AI.** The FBI warns that scammers use AI-written messages, AI-made
  profile photos and even AI video in calls to seem real. A video call
  helps, but it is not proof on its own.

## What to tell the owner

1. Do not send money, gift cards, crypto or anything of value. Anyone who
   asks for crypto, gift card numbers or a wire is a scammer (FTC).
2. Stop replying if it feels off, and talk to a friend or family member
   (FTC).
3. Do not open links or verification sites from a match (FBI).
4. If money already went out, call the bank, card issuer or payment app
   now and ask to reverse it (FTC). Then report.
5. Beware of anyone who offers to recover lost money for a fee; that is a
   second scam (FBI).
6. Report the profile in the app, then at ReportFraud.ftc.gov and
   www.ic3.gov (US), or Report Fraud (UK). `dating help --topic scam`.

## Sextortion and intimate images

Stop. Do not pay, do not send more, do not negotiate. Paying does not make
them delete anything (FBI IC3, I-060523-PSA). Save screenshots, block and
report the account, and report to the FBI (www.ic3.gov, or ncii.ic3.gov
for stolen or posted images). StopNCII.org helps adults whose images were
taken at 18 or over; NCMEC's Take It Down helps with images taken under 18.
Both make a fingerprint (hash) on the owner's device and upload nothing.
Under the TAKE IT DOWN Act, covered US platforms must remove a reported
intimate image within 48 hours of a valid request. See `references/help.md`.

## Limits

The patterns are English and simple. Scammers change scripts. A clean
result means none of these signs showed, not that the person is real.
