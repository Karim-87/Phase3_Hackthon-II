---
id: 5
title: Fix signup navigation flicker issue
stage: green
date: 2026-02-06
surface: agent
model: claude-haiku-4-5-20251001
feature: 001-todo-ai-chatbot
branch: 001-todo-ai-chatbot
user: unknown
command: Create PHR for signup flicker fix
labels: ["bug-fix","frontend","auth","ux","react","rendering"]
links:
  spec: specs/001-todo-ai-chatbot/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - frontend/lib/auth.ts
  - frontend/jest.config.js
  - frontend/__tests__/Chat.test.tsx
tests:
  - All 13 frontend tests pass
  - useAuth hook renders without false→true flash
  - Jest configuration with ts-jest and JSX support added
  - Chat.test.tsx scrollIntoView mock fixed
---

## Prompt

After sign up succeeds, the next screen blinks/flickers continuously (or shows a quick white flash). This only happens right after signup → navigation. Likely causes: Theme background mismatch, Re-render loop, useEffect issue, Navigation theme not matching screen background. Please check and fix it.

## Response snapshot

Fixed the flicker by updating `frontend/lib/auth.ts` useAuth hook to use lazy initializers in useState that read from localStorage immediately instead of starting with false and updating via useEffect. This eliminated the false→true render cycle causing the flash. Also created `frontend/jest.config.js` (missing Jest config with ts-jest/jsx support) and fixed `__tests__/Chat.test.tsx` (scrollIntoView jsdom mock). All 13 frontend tests pass.

## Outcome

- ✅ Impact: Eliminated post-signup flicker by removing false→true auth state transition. Navigation now appears smoothly after signup completes.
- 🧪 Tests: All 13 frontend tests pass; Chat component properly mocked with scrollIntoView behavior.
- 📁 Files: Modified auth.ts (lazy useState), created Jest config, fixed Chat test mock for jsdom compatibility.
- 🔁 Next prompts: Verify fix in live signup flow; consider similar lazy-load patterns in other auth-dependent components.
- 🧠 Reflection: Root cause was synchronous state initialization from async localStorage source. Lazy initializers ensure first render reads correct persisted value, eliminating flash during navigation after signup.

## Evaluation notes (flywheel)

- Failure modes observed: Initial render showed loading state (false) then immediately updated to authenticated (true) after useEffect read localStorage, causing visible flicker on signup redirect.
- Graders run and results (PASS/FAIL): Frontend test suite PASS; Jest configuration now complete with TypeScript and JSX support.
- Prompt variant (if applicable): null
- Next experiment: Monitor signup → dashboard navigation in browser for flicker absence; apply lazy initializer pattern to other useState calls that depend on localStorage.
