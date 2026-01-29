---
allowed-tools: AskUserQuestion, Read, Glob, Grep, Write, Edit
argument-hint: [output-file]
description: Interview to gather detailed requirements for a feature or project
---

# Requirement Gathering Session

Interview me thoroughly using the AskUserQuestion tool to gather comprehensive requirements. Cover all aspects:

## Areas to Explore

**Functional Requirements**

- Core features and user stories
- Input/output expectations
- Business logic and rules
- Edge cases and error handling

**Technical Requirements**

- Tech stack preferences or constraints
- Integration points (APIs, databases, services)
- Performance expectations
- Security considerations

**User Experience**

- Target users and personas
- UI/UX preferences
- Accessibility needs
- Mobile/responsive requirements

**Non-Functional Requirements**

- Scalability needs
- Maintainability concerns
- Testing requirements
- Documentation needs

**Constraints & Context**

- Timeline or deadlines
- Budget or resource limitations
- Existing codebase constraints
- Dependencies on other systems

## Instructions

1. Ask probing, non-obvious questions - dig deeper than surface level
2. Continue interviewing until all areas are thoroughly covered
3. Clarify any ambiguous answers
4. Identify potential conflicts or gaps in requirements
5. When complete, write a structured requirements document to `$ARGUMENTS`

The output document should be well-organized with clear sections, priorities, and acceptance criteria where applicable.
