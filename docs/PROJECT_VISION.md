# Project vision

**Owner:** Klara. **Platform:** personal Windows desktop/laptop. **Current checkpoint:** V0.6.5 (12 December 2026). [Current features](../README.md) · **Long-term direction:** a personal productivity command centre, developer centre and Windows control centre, accessible as an application launcher. This is a local-first Python desktop app, not an employer product or a generic AI chatbot.

## Why it exists

Inspired by the Digital Assistant used at work for quick actions such as out-of-office tasks, but intended for the owner's own laptop. The work laptop is not accessible from the personal one and is explicitly outside scope. Initial pain points were university/apprenticeship admin (OneAdvanced OTJ logging and a technical activity spreadsheet), launching groups of resources and everyday repetitive actions. The project should be useful to the owner several times daily, shareable with friends/family eventually, and a meaningful portfolio and learning project rather than a collection of unrelated novelty features.

The initial discovery questionnaire (10 December) established: automate admin and everyday actions, have a fun ongoing project, develop software engineering skills, create a portfolio piece, and make something shareable. Start small with a usable first version within one evening, then gradually become ambitious. Development time varies. The owner expected AI to write approximately 90% of the code while remaining able to understand it. Main interests: Windows automation, APIs, OOP, architecture. Initial priorities: launcher plus useful tools, technical activity logger, OTJ autofill, eventually bulk OTJ. Bulk logging was subsequently deferred after the difficult integration work.

## Success criteria

- Actually opened and used regularly; fewer clicks and less repetitive admin than browser/Windows alternatives.
- Quick actions stay quick: one small popup where possible, sensible presets, no unnecessary confirmation checkbox or giant multipurpose forms. Complex or sensitive actions have review steps.
- Visually pleasant, colourful, recognisable, with a curated homepage; no flood of identical buttons. Useful on the owner's small laptop screen without excessive battery usage.
- Reliability: preserve settings, show meaningful failures, handle partial launches, prevent duplicate external writes and never silently submit OTJ.
- Extensible modules with testable logic and explicit boundaries. Support future APIs, notifications, workflows and distribution without rebuilding the app each release.
- Owner learns how things work. AI can implement most code, but source and commands should be understandable. Explain data flow, constraints, test rationale and API acquisition. The owner wants to learn APIs and backend/software engineering more than frontend styling. They prefer practical step-by-step instructions in VS Code/PowerShell and dislike no-code tools. Use concrete examples and explain mechanisms at a suitable level; this is not a request to eliminate intellectual challenge.
- V1.0 = stable, useful, configurable without editing source, installable by nontechnical friends/family. Not every ambitious idea needs to be implemented before release.

## Product pillars

| Pillar | Examples |
|---|---|
| Personal productivity | Notes, calendar, leave/birthday presets, workspace launch, Google Workspace, PDF tools, clipboard, travel |
| Development | Project creator, Git dashboard, technical activity log, apprenticeship tools |
| System | PC performance, network diagnostics, tray/hotkeys, approved workflows |

## Explicit priorities and non-goals

The owner particularly liked Git dashboard, project creator, PC dashboard and network diagnostics; PDF tools are highly useful and clipboard handy. Dedicated quick search, text formatter, unit converter and screenshot utility were judged uninteresting or unnecessary. File organiser is optional, not approved for a milestone. Custom API dashboard, AI assistant and cross-device sync are interesting but difficult; defer beyond V1.0, as with mobile companion/plugin ecosystem/community templates (proposals only). No feature bloat. Calendar should complement Google Calendar, not replicate an elaborate full weekly editor. No multi-account support requested. No live automated OTJ submissions, work-laptop integration, or uncontrolled background tasks.

## Owner's collaboration preferences

- Practical, logical, realistic answers and uncertainty stated rather than invented. Ask for clarification if truly necessary. Provide manageable next steps and exact commands when setup is needed.
- Use Windows/PowerShell and VS Code, existing virtual environment, Git checkpoints. Previous ChatGPT workflow was incremental ZIPs; Codex should edit the existing repository directly when authorised, preserving working history.
- Make good use of tests but distinguish visual/live verification. Owner is willing to test and debug large updates, and will give screenshots and feedback. User confirmed V0.5 all 88 tests passing; V0.6.1 accepted visually except Manage-mode layout (see Known Issues).
- Preference for small independent checkpoints around complicated integrations. During chat development, higher reasoning effort was used for architectural changes, API integration and multi-file builds; lighter effort for small UI tweaks and commands. This is a working preference, not a Codex setting requirement.

See [requirements](REQUIREMENTS.md), [design guidelines](DESIGN_GUIDELINES.md) and [roadmap](ROADMAP.md) for detailed scope. Keep personal data out of versioned docs except the project-specific constraints needed to develop it.
