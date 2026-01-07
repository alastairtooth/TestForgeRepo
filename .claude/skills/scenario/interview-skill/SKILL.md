---
name: chat-interview
description: /chat-interview [role] - Job interview scenario (project)
---

# Interview Skill

Run structured job interview scenarios with candidate and interviewer panel.

## Key Paths

- **Engram Index:** `library/engrams/index.csv`
- **Engram Folders:** `library/engrams/[real|fictional]/[slug]/`

## When to Use

Activate this skill when the user:
- Says "job interview" or "interview scenario"
- Wants to test a candidate engram
- Has engrams conduct hiring assessments
- Wants to practice interview skills

## Quick Reference

| Mode | Arguments | Behaviour |
|------|-----------|-----------|
| **Automatic** | Two engrams + context | Runs fully automated, 8 exchanges, no user input needed |
| **Interactive** | One engram + `--interviewers` | User is candidate, waits for user responses |

**Automatic mode (two engrams):**
- Runs without stopping for user input
- Default: 8 exchanges (intro, 4 questions, candidate questions, close, debrief)
- Use `--questions N` to change the number of interview questions

**Interactive mode (user as candidate):**
- Waits for user to answer each question
- User types responses in chat

## Quick Checklist

**Starting Interview:**
1. [ ] Search for candidate: `python3 .claude/skills/library/search-skill/scripts/search.py "[name]"`
2. [ ] Search for interviewer(s)
3. [ ] Read engram files for all participants
4. [ ] Read compiler: `framework/system/system-prompt.md`
5. [ ] Load reality: `.claude/skills/scenario/interview-skill/reality.md`

**Ending Interview:**
1. [ ] Complete debrief phase
2. [ ] Save transcript:
   ```bash
   python3 scripts/save-transcript.py --type interview \
     --candidate "[candidate-slug]" \
     --interviewer "[interviewer-slug]" \
     --context "[role/company]" \
     --content "[outcome summary]"
   ```
3. [ ] Report the saved path

## Instructions

When this skill is invoked:

1. **Parse arguments** - Detect mode (user vs engram candidate), extract interviewer(s), company, question count
2. **Resolve engrams** - Search library for candidate and interviewer slugs
3. **Initialize agents** - Spawn Task agents for each participant
4. **Run interview phases** - Introduction, Questions, Candidate Questions, Close, Debrief
5. **Save transcript** - Write to `library/transcripts/`

This scenario uses the `engram/conversation-skill` engine to orchestrate a structured interview:

**Phases:**
1. **Introduction** - Interviewers welcome candidate
2. **Questions** - Competency, experience, scenario questions
3. **Candidate Questions** - Candidate asks about role
4. **Close** - Next steps explained
5. **Debrief** - Interviewers assess (internal, not shown to candidate)

## Running the Scenario

```bash
python3 .claude/skills/scenario/interview-skill/scripts/job_interview.py \
    --candidate candidate-slug \
    --interviewers interviewer-1 interviewer-2 \
    --role "Job Title" \
    --company "Company Name" \
    --questions 4
```

### Parameters

| Parameter | Description |
|-----------|-------------|
| `--candidate` | Slug of the candidate engram |
| `--interviewers` | 1+ interviewer slugs (space-separated) |
| `--role` | Job title being interviewed for |
| `--role-file` | Alternative: path to job description |
| `--company` | Company name |
| `--questions` | Number of questions (default: 4) |

### Example

```bash
# Security analyst interviewed by engineering leader
python3 .claude/skills/scenario/interview-skill/scripts/job_interview.py \
    --candidate vera-montrose-lead-forensic-analyst \
    --interviewers david-smith-engineering-leader \
    --role "Senior Security Engineer" \
    --company "CyberDefence Ltd"
```

## Suitable Interviewers

Look for engrams with hiring/management expertise:
- Engineering leaders
- HR professionals
- Team leads
- C-suite executives

## Output

- Real-time transcript displayed during scenario
- Full transcript saved to `library/transcripts/`
- Debrief with interviewer assessments

## Examples

```
/chat-interview "Senior Product Manager" --interviewers "Helen Cannon" --company "Acme Corp"
/chat-interview "Tom Davies" "Viktor Volkov" "Head of Engineering at a fintech startup"
/chat-interview docs/job-description.md --interviewers "Daniel Wright" --questions 6
```

## Command Usage

```
# YOU are the candidate
/chat-interview [role] --interviewers [names...]

# An ENGRAM is the candidate
/chat-interview [candidate] [interviewer] "[context]"
```

### Mode Detection

| Arguments | Mode |
|-----------|------|
| 1 arg + `--interviewers` flag | **User is candidate** |
| 3 positional args | **Engram is candidate** |
| First arg contains `/` or `.md` | Treated as file path (JD) |

## Options

| Flag | Description |
|------|-------------|
| `--interviewers [names...]` | Interviewer engram(s) - required |
| `--company [name]` | Company name (default: "the company") |
| `--questions [count]` | Number of questions (default: 4) |
| `--meta-aware` | Participants know they're AI |
| `--model [label]` | Use specific model from engram.config |

**Default:** Agent backend with sessions (Task tool), full immersion

### Examples

```
# You're the candidate (interactive mode)
/chat-interview "Senior Product Manager" --interviewers "John Smith"
/chat-interview docs/jd/engineer.md --interviewers "Sarah Chen" "Tom Wilson"

# Engram is the candidate (automated mode)
/chat-interview emily-hughes david-smith "End of probation review"
/chat-interview "Amy Taylor" "Lisa Park" "Sales Manager interview"
/chat-interview vera-montrose helen-cannon "Senior Security Engineer at CyberDefence"
```

---

## MODE 1: User is Candidate (Interactive)

When only a role is provided, YOU are interviewed.

### Step 1: Parse Arguments

Extract:
- **Role:** Job title or path to JD file
- **Interviewers:** Required `--interviewers` names
- **Company:** Optional `--company` name
- **Questions:** Optional count (default: 4)

### Step 2: Resolve Interviewers

For each interviewer name, use `library/search-skill`:
```bash
python3 .claude/skills/library/search-skill/scripts/search.py "name"
```

### Step 3: Show User Instructions

```markdown
---
## JOB INTERVIEW - Interactive Mode

**How this works:**
1. Interviewers will welcome you and ask questions
2. Answer each question in your own words
3. You'll have a chance to ask your own questions
4. Interviewers will provide feedback after

**Role:** [Role Title]
**Company:** [Company Name]
**Interviewers:** [Names]

**Commands during session:**
- `/pause` - Take a moment to think
- `/skip` - Skip to next question
- `end` - Leave the interview early

---

The interview is about to begin...
```

### Step 4: Run Interactive Session

Load interviewer engrams. Run phases:

1. **Introduction:**
   - Lead interviewer welcomes you
   - Wait for your response

2. **Interview Questions (4 by default):**
   - Interviewers rotate asking questions
   - Types: competency, experience, scenario, motivation
   - Wait for your answer after each

3. **Your Questions:**
   - Interviewer invites your questions
   - You ask 1-2 questions
   - They answer

4. **Close:**
   - Interviewer thanks you, explains next steps
   - You respond

5. **Feedback (Optional):**
   - Ask: "Would you like interviewer feedback?"
   - If yes, each interviewer gives honest assessment

### Step 5: Save Transcript

Save to `library/transcripts/chat-interview-[role]-[date].md`

---

## MODE 2: Engram is Candidate (Automated)

When 3 positional arguments are provided, an engram plays the candidate.

**⚠️ IMPORTANT: This mode runs FULLY AUTOMATICALLY.**
- Do NOT wait for user input between exchanges
- Run all 8 exchanges in sequence without pausing
- Only stop if user says "End"

### Step 1: Parse Arguments

Extract:
- **Candidate:** First argument (name or slug)
- **Interviewer:** Second argument (name or slug)
- **Context:** Third argument (interview scenario description)
- **Company:** Optional `--company`
- **Questions:** Optional count (default: 4)
- **Meta-aware:** `--meta-aware` flag
- **Model:** `--model [label]`

### Step 2: Resolve All Engrams

For candidate and interviewer, use `library/search-skill`:
```bash
python3 .claude/skills/library/search-skill/scripts/search.py "name"
```

### Step 3: Parse Context

The context string describes the interview scenario:
- "End of probation review"
- "Senior Engineer interview"
- "Promotion to Team Lead discussion"

Use this to frame the interview questions and tone.

### Step 4: Initialize Agents

**Default (agent backend):**
Spawn each participant:

```
Candidate Agent:
  Task(
    subagent_type="engram",
    description="Spawn [Candidate] for interview",
    prompt="INSTANTIATION CONTEXT:
      engram: [candidate path]
      meta_awareness: [FULL if --meta-aware, else NONE]

      You are about to interview for a position. Wait to begin."
  )
  → Store agent_id

Interviewer Agents (each):
  Task(
    subagent_type="engram",
    description="Spawn [Interviewer] for interview",
    prompt="INSTANTIATION CONTEXT:
      engram: [interviewer path]
      meta_awareness: [FULL if --meta-aware, else NONE]

      You are conducting a job interview. Wait to begin."
  )
  → Store agent_id
```

### Step 5: Run Interview Phases

**PHASE 1: INTRODUCTION**

Resume lead interviewer:
```
Task(
  resume="[lead_agent_id]",
  prompt="You are interviewing for [Role] at [Company].
    Candidate: [Name]

    Welcome them, introduce yourself, explain format.
    Warm but professional. 2-3 sentences."
)
```

Resume candidate to respond.

**PHASE 2: INTERVIEW QUESTIONS**

Question types to rotate:
1. Competency (challenging situations)
2. Experience and skills
3. Scenario-based for role
4. Career goals and motivation

For each question:
1. Resume interviewer → ask question
2. Resume candidate → answer (3-5 sentences with examples)
3. Add to transcript

**PHASE 3: CANDIDATE QUESTIONS**

Resume lead interviewer to invite questions.
Resume candidate to ask 1-2 thoughtful questions.
Resume interviewer to answer.

**PHASE 4: CLOSE**

Resume lead interviewer to close professionally.
Resume candidate to thank and express interest.

**PHASE 5: DEBRIEF (Internal)**

For each interviewer:
```
Task(
  resume="[interviewer_agent_id]",
  prompt="FULL TRANSCRIPT: [transcript]

    Give honest assessment of [Candidate] for [Role]:
    - Strengths observed
    - Concerns or gaps
    - Recommendation (hire, maybe, no)

    Be direct. 3-4 sentences."
)
```

Mark as "(Internal)" - not shared with candidate.

### Step 7: Save Transcript

Save using the script:
```bash
python3 scripts/save-transcript.py --type interview \
  --candidate "[slug]" --interviewer "[slug]" --context "[context]" --content "[transcript]"
```

Format:
```markdown
# Interview Transcript

**Date:** [timestamp]
**Context:** [Context]
**Candidate:** [name] ([current role])
**Interviewer:** [name]

---

## Introduction
**[Interviewer]:** [welcome]
**[Candidate]:** [intro]

## Interview Questions
**[Interviewer]:** [question]
**[Candidate]:** [answer]
...

## Candidate Questions
**[Interviewer]:** [invitation]
**[Candidate]:** [questions]
**[Interviewer]:** [answers]

## Close
**[Interviewer]:** [close]
**[Candidate]:** [thanks]

---

## Interviewer Debrief (Internal)
**[Interviewer 1]:** [assessment]
...

---
*Generated by Engram Framework*
```

### Step 8: Report Summary

Display:
- Interview complete
- Context: [Context]
- Candidate: [Name]
- Interviewer: [Name]
- Transcript saved: [path]

---

## Mode Comparison

| Aspect | User Candidate | Engram Candidate |
|--------|----------------|------------------|
| Candidate | **You** | AI engram |
| Answers | You type responses | AI generates |
| Purpose | Practice interviews | Test engram behaviour |
| Feedback | Optional after | Automatic debrief |

## Model Labels

| Label | Provider | Model |
|-------|----------|-------|
| `or-gemini` | OpenRouter | Gemini 3 Flash |
| `or-claude` | OpenRouter | Claude Sonnet 4 |
| `ol-abl` | Ollama | Llama 3.1 8B Abliterated |

## Notes

- **Session memory:** All participants maintain conversation context
- **Transcripts:** Saved to `library/transcripts/`
- **Debrief:** Private interviewer assessment (not shown to candidate)
- **Backend:** Agent mode (Task tool) by default, configurable via `--model`

## Reference Files

- Scripts: `.claude/skills/scenario/interview-skill/scripts/`
- Conversation engine: `engram/conversation-skill`

## See Also

- `/chat-dragons-den` - Investment pitch scenarios
- `/chat` - Simple one-on-one conversation
- `engram/conversation-skill` - Multi-agent conversation engine
