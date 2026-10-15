# The owner's profile

A good profile is honest, specific and safe. It shows who the owner is and
gives a stranger something easy to answer, without giving away where they
live, work or spend their days.

## Honesty first

- Real age, recent photos, real intentions. Tinder's terms (effective
  March 5, 2026) forbid misrepresenting identity, age or employment, and
  using another person's image without consent. A match finds out anyway.
- Never write a profile for someone else to run, a fake profile, or a
  profile that hides who the owner is. Refuse in one sentence.
- `dating profile check --age <n>` flags an age in the text that differs
  from the owner's real age.

## Length

Apps set their own limits and change them without notice. This skill
ships no app limits. Ask the owner to read the limit on the app's own edit
screen (the counter under the field), then save it:

```sh
dating profile limits --app <app> --bio <n> --prompt <n> --prompts <n> --note "edit screen, <date>"
```

`profile check --app <app>` then measures each section against it. Text
before the first `#` heading is the bio; each `#` heading starts a prompt.

## What the check looks for

| Kind | Examples | What to do instead |
| --- | --- | --- |
| tone | "no drama", "swipe left if", "don't message me if", "no time wasters", "I hate" | Say what you want, not what you don't. Warmth reads better than rules. |
| style | "work hard play hard", "partner in crime", "love to travel", "fluent in sarcasm" | One concrete detail: the trail, the dish, the book. |
| effort | "just ask", "idk", a bio under eight words | A small story, an opinion, or a question someone can answer. |
| privacy (fix) | phone, email, social handles, full name, street or apartment, postcode, children's names | Leave it out. Share contact details later, in the chat, when the owner chooses. |
| privacy (consider) | employer, "I live across from...", "every Sunday at <place>" | Name the field ("nurse", "account manager at a tech company"), the area, the habit without the place. |
| honesty | an age that is not the owner's | Use the real age. |

Bumble's safety page suggests listing an occupation generally and leaving
out photos taken at places you go often. Tinder's safety tips warn against
sharing a daily routine (for example a gym on a set day) and, for parents,
children's names, schools, ages and photos.

## Writing it

Work from what the owner tells you. Ask for three or four true specifics
(a recent weekend, a strong opinion, something they are learning, what a
good first date looks like to them) and build from those. Prompts work
best with a concrete answer and a hook:

- Weak: "I love to travel." Better: "Last trip: three days in Porto eating
  every custard tart I could find. Ask me for the ranking."
- Weak: "Looking for my partner in crime." Better: "Looking for someone who
  will try the weird thing on the menu with me."

Keep the owner's voice. Never invent achievements, hobbies or looks.

## Photos

The owner chooses and uploads photos. Advice to give:

- Recent (within about a year), and looking like the owner does now.
- Varied: a clear face photo first, then full length, then doing
  something they enjoy. Face visible in most; not all group shots, and the
  owner easy to pick out in any group shot.
- Nothing that shows the owner's home address, house number, street sign,
  building entrance, car plate, work badge, or the inside of their home
  in a way that identifies it.
- No children's faces. Children cannot agree to being on a dating
  profile; if the owner wants to say they are a parent, words are enough.
- Other adults in photos only with their agreement; crop or blur others.
- No photos at places the owner goes often (their gym, their local bar)
  if they would rather not be found there.
- Check the photo's location data is not shared; most apps strip it, but a
  photo sent later in a messenger may keep it.
- Many apps offer their own photo verification (Bumble lists Photo
  Verification). It helps matches trust the owner and costs nothing.

## After

Run `dating profile check` again on the final text. The owner pastes it
into the app and posts it.
