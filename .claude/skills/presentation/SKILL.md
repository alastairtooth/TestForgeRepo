# Presentation Skill

## Description

This skill generates a PowerPoint presentation from a topic using AI.

## Command

`/create-presentation`

## Arguments

| Argument | Description | Required |
|---|---|---|
| `--topic` | The topic of the presentation. | Yes |
| `--output-file` | The name of the output file. | No (defaults to `presentation.pptx`) |

## Workflow

1.  **Content Generation**: The skill uses an AI to generate the presentation content based on the provided topic and the settings in `config.json`.
2.  **User Approval**: The generated content is presented to the user for review and approval.
3.  **Presentation Creation**: Once approved, the skill executes a Python script to create the PowerPoint file using the layouts from the specified template.
