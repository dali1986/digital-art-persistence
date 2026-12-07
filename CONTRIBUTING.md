# Contributing

This is a draft, published so that other people can correct it and build on it. Changes of every size are welcome.

## Kinds of change

| Kind | Examples | How |
| --- | --- | --- |
| Fix | A typo, a broken link, a wrong fact, a bug in the tool | Open a pull request |
| Clarification | A rule that can be read two ways | Open an issue, or a pull request with the clearer wording |
| Rule change | A different period, a new entry type, a change to who may sign what, a new grade requirement | Open an issue first. Say what is wrong today, what you propose, and what it breaks |
| Profile | Guidance for one class of work, one chain or one country's law | Add a new file under `spec/profiles/`. A profile may add requirements and may not relax the core rules |
| Implementation | A second verifier, a binding for another chain, an anchoring step | Tell us in an issue and link your repository. It does not need to live here |

## What counts as a rule

Most of the specification is explanation. The parts an implementation must follow are:

- **The record**, in Part 4: the file format, how an entry is hashed and signed, who may sign which entry, the rejection rule, and how a reader works out what is in force.
- **The token**, in Part 5: its fields and its sixteen rules.
- **The periods and grades**: 180, 366 and 1,095 days, and what each grade requires.

A change to any of these is a rule change. It needs an issue, and it needs the test vectors updated in the same pull request.

## Test vectors

`test-vectors/` holds records with the result a verifier must give for each. They are how a second implementation proves it agrees with the first.

- A rule change adds or changes at least one vector.
- A new verifier should pass `test-vectors/check.sh`, or its equivalent, before it is listed.
- Never commit a private key, even a test one.

## Sources

The specification separates what was checked from what was not, and contributions should keep that up.

- Link the page you actually opened, beside the claim.
- Say so when a fact comes from general knowledge or a search listing.
- Mark your own proposals as proposals.
- Do not present an estimate as a measurement.

## Legal sections

The sections on rights, licences and salvage are not legal advice, and corrections from lawyers are especially welcome. Say which jurisdiction you are writing about.

## Versions

The specification, the record format and the tool carry their own version numbers. A change that makes an existing valid record invalid, or the reverse, raises the record format's version.

## Style

Plain words, short sentences, and the point first. A reader who knows nothing about blockchains should be able to follow Parts 1 to 3, and a reader who knows nothing about conservation should be able to follow Parts 4 and 5.

## Decisions

Ralgo is the editor for now and decides what is merged. The aim is a small group of editors from different backgrounds (an artist, a conservator, a platform, a developer) once there are people to form one.

## Licence of contributions

By contributing you agree that your text is licensed under CC BY 4.0 and your code under MIT, as the rest of the repository is.
