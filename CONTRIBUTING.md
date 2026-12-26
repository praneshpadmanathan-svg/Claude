# Contributing

Thanks for helping make Swipe Studio better.

- **Bugs and style requests:** open an issue with the spec JSON you used and a screenshot of the result.
- **Code changes:** keep the renderer dependency-free beyond Pillow, run `python3 tests/test_render.py`, and include a contact sheet of any visual change in your pull request.
- **New styles:** add an entry to `STYLES` in `skills/swipe-studio/scripts/render.py`, make sure it passes the contrast checks, and add it to the tables in `SKILL.md` and `README.md`.
- **Fonts:** only fonts under the SIL Open Font License, with their license file.
