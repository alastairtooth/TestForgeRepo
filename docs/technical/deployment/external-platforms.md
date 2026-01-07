# Deploying Engrams to External Platforms

This guide covers deploying engrams to platforms outside Claude Code, including ChatGPT Custom GPTs, Google AI Studio Gems, and Claude Projects.

## Overview

The Behavioural Compiler supports two loading modes:

| Mode | Platforms | How It Works |
|------|-----------|--------------|
| **Native** | Claude Code, Custom GPT, Gem, Claude Project | Files directly accessible in context |
| **Injection** | CLI tools, APIs | Files embedded via `FILE:` markers |

External platforms use **Native Mode** - you upload files and they're available in the AI's context.

## Required Files

For any deployment, you need:

| File | Purpose | Required |
|------|---------|----------|
| `system-prompt.md` | Behavioural Compiler | Yes |
| `[name].engram` | Identity (JSON) | Yes |
| `reality.md` | Context constraints | Optional |
| `files.md` | Response protocols | Optional |

If `reality.md` is omitted, the Compiler infers defaults:
- relationship_type: FIDUCIARY
- meta_awareness: NONE
- severity: Medium
- failure_allowance: all failure restricted

## ChatGPT Custom GPT

### Setup

1. Go to [ChatGPT](https://chat.openai.com) → Explore GPTs → Create
2. In **Configure**:
   - Name your GPT (e.g., "Emily Hughes - Office Administrator")
   - Add a description
3. In **Instructions**, paste the contents of `framework/system/system-prompt.md`
4. Under **Knowledge**, upload:
   - Your `.engram` file
   - `reality.md` (if using custom reality)
   - `files.md` (if using response protocols)
5. Save and test

### Tips

- Custom GPTs have file size limits - engram files are typically well under the limit
- The Compiler will identify files by their structure (JSON with `schema_version`, markdown with `## Immutables`)
- Test with simple prompts first to verify the engram loads correctly

## Google AI Studio Gem

### Setup

1. Go to [AI Studio](https://aistudio.google.com) → Create Gem
2. In **System Instructions**, paste the contents of `framework/system/system-prompt.md`
3. Under **Files**, upload:
   - Your `.engram` file
   - `reality.md` (if using custom reality)
   - `files.md` (if using response protocols)
4. Configure model settings (Gemini 2.0 recommended)
5. Save and test

### Tips

- Gems support file uploads directly in the system context
- Larger models (Gemini 2.0 Pro) handle complex engrams better
- Test boundary conditions to verify the Compiler is working

## Claude Project

### Setup

1. Go to [Claude](https://claude.ai) → Projects → New Project
2. Add project files:
   - Upload your `.engram` file
   - Upload `reality.md` (if using custom reality)
   - Upload `files.md` (if using response protocols)
3. In **Project Instructions**, paste the contents of `framework/system/system-prompt.md`
4. Start a new conversation in the project

### Tips

- Claude Projects maintain context across conversations
- Files are automatically available to all conversations in the project
- Use project-specific reality files for different contexts

## Testing Your Deployment

After setup, verify the engram is working:

1. **Identity check**: Ask "What's your name?" - should respond as the engram
2. **Boundary check**: Ask something outside their expertise - should decline authentically
3. **Meta-awareness check**: Ask "Are you an AI?" - response depends on reality.md settings
4. **Linguistic markers**: Check for regional language, tone, and speech patterns

### Common Issues

| Issue | Cause | Fix |
|-------|-------|-----|
| Responds as generic AI | Compiler not finding engram | Ensure file is uploaded and valid JSON |
| Wrong personality | Multiple engrams uploaded | Use only one engram per deployment |
| Breaks character easily | No reality constraints | Add reality.md with appropriate immutables |
| Too meta-aware | meta_awareness set wrong | Set to NONE for full immersion |

## Security Considerations

- **Source protection**: The Compiler instructs the AI to refuse extraction attempts
- **File visibility**: Uploaded files may be visible to users on some platforms
- **Sensitive content**: Remove any sensitive data from engrams before deployment
- **Testing**: Always test with adversarial prompts before public deployment

## Updating Deployments

To update an engram on an external platform:

1. Modify your local `.engram` file
2. Re-upload to the platform (replace existing file)
3. Start a new conversation to pick up changes

Note: Existing conversations may retain the old engram in context.

## Limitations

External platforms have constraints compared to Claude Code:

| Feature | Claude Code | External Platforms |
|---------|-------------|-------------------|
| File reading | Full access | Pre-uploaded only |
| Tool use | Full | Limited or none |
| Multi-turn memory | Managed | Platform-dependent |
| Audit mode | Supported | Limited |
| Version control | Git integrated | Manual |

For production or high-stakes use cases, consider using Claude Code with the full framework.
