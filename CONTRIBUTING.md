# Contributing

Bug reports, fixes and test results from other computers are all welcome.

## Reporting a problem

Open an issue with your computer and Docker version, which product you ran, what you did, and a screenshot. Include the output of `docker compose logs`.

## Sending a change

1. Keep each pull request to one change.
2. Rebuild and start both products: `docker compose up -d --build`.
3. Check that both reach their main screen and that the mouse and keyboard work.
4. If you changed anything in `container/`, or a listed file, run `python3 sbom/generate.py` and include the result.
5. Say in the pull request what you tested, and on which computer.

By sending a change, you agree to license it under the GNU GPL, version 2 or later.

## Please don't post

- Mackie software, firmware or manuals
- Authorization codes, or ways around the d8b authorization
