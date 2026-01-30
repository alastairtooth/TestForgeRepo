# OfficeSpace - Detailed Requirements: Conversation Outputs

**Version:** 1.0
**Status:** Draft
**Last Updated:** 2026-01-13
**Module:** Conversation Outputs

---

## CONV-001: Output Generation Triggers

**Description:** When and how conversation outputs are generated.

**Acceptance Criteria:**
- [ ] **Transcripts:** Generated automatically throughout conversation/meeting
- [ ] **Summaries:** Generated on user request only ("Create Summary" button)
- [ ] **To-Do Lists:** Generated on user request only ("Create To-Do" button)
- [ ] Output buttons appear in chat/meeting interface:
  - Available during conversation (can generate mid-conversation)
  - Prominently shown when user clicks "End Conversation/Meeting"
- [ ] Multiple outputs can be generated from same conversation

---

## CONV-002: Conversation Summary

**Description:** AI-generated summary of conversation or meeting content.

**User Flow:**
1. User clicks "Create Summary" during or after conversation
2. AI generates summary from transcript
3. User reviews and edits summary
4. User saves summary
5. Summary stored and linked to participants

**Acceptance Criteria:**
- [ ] "Create Summary" button in chat/meeting interface
- [ ] On click:
  - Loading state while AI processes transcript
  - Summary generated with:
    - Key topics discussed
    - Decisions made
    - Important points raised
    - Unresolved questions (if any)
- [ ] Summary displayed in editable modal/panel
- [ ] User can:
  - Edit text directly
  - Regenerate ("Try Again" button)
  - Cancel without saving
  - Save summary
- [ ] On save:
  - Summary stored in Meeting/Conversation History
  - Summary linked to conversation record
  - Summary accessible from Engram desk(s) involved
- [ ] Summary format: Markdown document

---

## CONV-003: To-Do List Generation

**Description:** AI extracts action items from conversation.

**User Flow:**
1. User clicks "Create To-Do" during or after conversation
2. AI extracts action items from transcript
3. User reviews, edits, and assigns items
4. User saves to-do list
5. To-do list stored and accessible to relevant parties

**Acceptance Criteria:**
- [ ] "Create To-Do" button in chat/meeting interface
- [ ] On click:
  - Loading state while AI processes
  - Action items extracted with:
    - Task description
    - Suggested assignee (Engram mentioned, or "Unassigned")
    - Priority (if inferable from context)
    - Due date (if mentioned in conversation)
- [ ] To-do list displayed in editable modal
- [ ] User can:
  - Edit task descriptions
  - Change/add assignees (dropdown of meeting participants + "Me")
  - Add new tasks manually
  - Remove tasks
  - Set/change priority (High/Medium/Low)
  - Set/change due dates
  - Regenerate list
  - Cancel without saving
  - Save to-do list
- [ ] On save:
  - To-do list stored in Meeting/Conversation History
  - To-do list linked to conversation record
  - To-do list accessible from Engram desk(s) involved
  - Tasks with assignees appear on that Engram's desk
- [ ] To-do list format: Structured data + markdown view

---

## CONV-004: Transcript Storage

**Description:** Full conversation transcript automatically saved.

**Acceptance Criteria:**
- [ ] Transcript captured in real-time during conversation
- [ ] Transcript includes:
  - All messages (user and Engram(s))
  - Timestamps
  - Speaker identification
  - Document references/attachments
  - System events (conversation started, energy warning, etc.)
- [ ] Transcript automatically saved on conversation end
- [ ] Transcript stored in conversation record
- [ ] Transcript viewable from:
  - Conversation history
  - Meeting history
  - Engram desk (for their conversations)
- [ ] Transcript format: Markdown with metadata

---

## CONV-005: User Document Hub

**Description:** Central location where user can view ALL documents in their office.

**Acceptance Criteria:**
- [ ] Document hub accessible from office view (e.g., "My Documents" or filing cabinet area)
- [ ] Hub at `/office/documents`
- [ ] Shows ALL documents across entire office:
  - Company documents
  - All pod whiteboard documents
  - All Engram desk documents
  - All conversation transcripts
  - All meeting summaries
  - All to-do lists
- [ ] Each document shows:
  - Title
  - Type (Document/Transcript/Summary/To-Do)
  - Location (Company/Pod name/Engram name)
  - Tags
  - Last updated
  - Access level indicator
- [ ] Filter by:
  - Type
  - Location
  - Tags
  - Date range
  - Search (title + content)
- [ ] Sort by: Title, Date, Type, Location
- [ ] From hub, user can:
  - View any document
  - Edit documents they own
  - Share/move documents to other locations
  - Delete documents

---

## CONV-006: Document Sharing from Hub

**Description:** User can share documents with pods or Engrams from central hub.

**User Flow:**
1. User selects document in hub
2. User clicks "Share" or "Move"
3. User selects destination(s)
4. Document access updated

**Acceptance Criteria:**
- [ ] "Share" action on any document
- [ ] Share modal shows:
  - Current access (who can see this)
  - Add access to:
    - Specific pod(s) - adds to their whiteboard
    - Specific Engram(s) - adds to their desk
    - Company-wide - moves to company level
- [ ] Sharing ADDS access (original location retained unless moved)
- [ ] "Move" action relocates document (removes from original)
- [ ] "Remove Access" option to revoke sharing
- [ ] Changes reflected immediately across all views

---

## CONV-007: Engram Desk Document Access

**Description:** Engrams see documents relevant to their involvement.

**Acceptance Criteria:**
- [ ] Engram desk shows documents from:
  - Directly shared to this Engram
  - Generated from their 1:1 conversations (transcripts, summaries, to-dos)
  - Generated from meetings they attended
  - Pod whiteboard (inherited access)
  - Company documents (inherited access)
- [ ] Desk view clearly indicates document source:
  - "From conversation on [date]"
  - "From meeting: [topic]"
  - "Shared by you"
  - "Team document"
  - "Company document"
- [ ] Engram references these documents in future conversations

---

## CONV-008: Conversation Continuity

**Description:** Users can link new conversations to previous ones for context continuity.

**User Flow:**
1. User starts new conversation with Engram
2. User can attach "Previous Conversation" as context
3. Engram has access to that conversation's summary/key points
4. Conversation continues with shared context

**Acceptance Criteria:**
- [ ] "Continue Previous Topic" or "Reference Past Conversation" option when starting chat
- [ ] Shows list of past conversations with this Engram:
  - Date
  - Topic/first message preview
  - Has summary (indicator)
- [ ] Selecting previous conversation:
  - Loads summary (if exists) into Engram context
  - Or loads last N messages if no summary
  - Visual indicator shows linked conversation
- [ ] Engram can reference: "As we discussed last time..."
- [ ] Multiple past conversations can be linked (up to 3)
- [ ] Linked conversations consume energy/tokens

---

## CONV-009: Memory Document Creation

**Description:** User can save specific information from conversation as a permanent desk document.

**User Flow:**
1. During/after conversation, user selects text or requests retention
2. User clicks "Save to Memory" or "Keep This"
3. Content saved as document on Engram's desk
4. Engram can reference this in future conversations

**Acceptance Criteria:**
- [ ] "Save to [Engram]'s Notes" action available:
  - On selected text in conversation
  - As general action to save key points
- [ ] Save modal allows:
  - Title for the note
  - Edit content before saving
  - Add tags
- [ ] On save:
  - Document created on Engram's desk
  - Document tagged as "Conversation Note" or similar
  - Document linked to source conversation
- [ ] Engram's future conversations include desk documents in context
- [ ] User can manage (edit/delete) these notes from Engram's desk

---

## CONV-010: Output Notifications

**Description:** User notified when outputs are ready or need attention.

**Acceptance Criteria:**
- [ ] When to-do items are assigned:
  - Item appears on assigned Engram's desk
  - User sees indicator on Engram in office view (optional)
- [ ] When summary/to-do generation completes:
  - Modal displays result
  - No background notifications (user initiated action)
- [ ] Overdue to-dos (if due date set):
  - Visual indicator in document hub
  - No push notifications for MVP

---

## Data Model: Conversation Outputs

| Output Type | Storage Location | Accessible From |
|-------------|------------------|-----------------|
| Transcript | Conversation/Meeting record | History views, participant desks |
| Summary | Conversation/Meeting record | History views, participant desks, document hub |
| To-Do List | Conversation/Meeting record | History views, participant desks, document hub |
| Memory Note | Engram desk | Engram desk, document hub |

---

## Output Generation Flow

```
Conversation/Meeting
        │
        ▼
   ┌─────────────────────────────────────┐
   │         During or End               │
   │                                     │
   │  ┌─────────┐  ┌─────────┐  ┌─────┐ │
   │  │ Create  │  │ Create  │  │Save │ │
   │  │ Summary │  │ To-Do   │  │Note │ │
   │  └────┬────┘  └────┬────┘  └──┬──┘ │
   └───────┼────────────┼──────────┼────┘
           │            │          │
           ▼            ▼          ▼
      AI Generates  AI Extracts   User
        Summary     Actions       Selects
           │            │          │
           ▼            ▼          ▼
      ┌────────────────────────────────┐
      │       User Reviews/Edits       │
      └───────────────┬────────────────┘
                      │
                      ▼
      ┌────────────────────────────────┐
      │            Saved               │
      │   • Linked to conversation     │
      │   • Accessible from desks      │
      │   • Visible in document hub    │
      └────────────────────────────────┘
```

---

## AI Integration Points

| Feature | AI Interaction |
|---------|----------------|
| Summary generation | AI summarises transcript on request |
| To-do extraction | AI identifies action items on request |
| Context injection | Summaries/notes loaded into future conversation context |

---

## UI/Brand Requirements (Outputs)

| Element | Specification |
|---------|---------------|
| **Create Summary button** | Pixel art notepad icon |
| **Create To-Do button** | Pixel art checklist icon |
| **Output modals** | Wooden frame, editable text area |
| **Document hub** | Filing cabinet or archive room visual |
| **To-do items** | Checkbox style, assignee avatar |
| **Memory notes** | Sticky note or index card visual |

---

## Future Scope (Not MVP)

- Engram learning from past conversations (RAG/fine-tuning)
- Automated recurring summaries (weekly digest)
- To-do integrations (export to Trello, Asana, etc.)
- Voice transcription for meeting notes
- Collaborative editing of outputs
- Template-based summaries (different formats for different meeting types)
