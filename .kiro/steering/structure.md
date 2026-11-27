# Project Structure

This project is in its initial state. Below is the current layout and the intended organization.

## Current Layout

```
/
├── .kiro/
│   └── steering/       # AI steering documents (product, tech, structure)
```

## Conventions

- Keep the root directory clean; group source code into a dedicated subdirectory (e.g., `src/`)
- Place tests alongside source or in a parallel `tests/` directory
- Store configuration files (linting, formatting, CI) at the project root
- Use a `docs/` folder for documentation beyond inline comments
- Output/generated reports should go in a dedicated output directory excluded from version control

## Notes

Update this file as the project structure evolves. When new top-level directories are added, document their purpose here.
