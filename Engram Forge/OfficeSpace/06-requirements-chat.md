# OfficeSpace - Detailed Requirements: Chat Interface

**Version:** 1.0
**Status:** Draft
**Last Updated:** 2026-01-13
**Module:** Chat Interface

---

## CHAT-001: Access Chat

**Description:** Users access 1:1 chat by clicking on an Engram at their desk.

**Acceptance Criteria:**
- [ ] Clicking Engram in pod view opens chat at `/office/pod/[pod-id]/engram/[engram-id]`
- [ ] Chat view shows Engram's desk area (pixel art)
- [ ] Only one chat can be active at a time (single conversation focus)
- [ ] If user tries to open another chat, prompt: "You're already chatting with [Name]. End that conversation first, or invite them both to a meeting room."
- [ ] Link to meeting room option if user wants multiple Engrams

---

## CHAT-002: Chat Interface Component

**Description:** Embedded chat component for conversation with Engrams.

**Technical Approach:**
- [ ] Use [assistant-ui](https://github.com/assistant-ui/assistant-ui) as base chat component (recommended)
- [ ] Alternative: [chatscope/chat-ui-kit-react](https://github.com/chatscope/chat-ui-kit-react) if more styling control needed
- [ ] Custom theme to match OfficeSpace pixel art brand

**Acceptance Criteria:**
- [ ] Chat interface includes:
  - Message history (scrollable)
  - User input field (multi-line support)
  - Send button
  - Engram profile summary in sidebar/header
- [ ] Messages display:
  - Sender (User or Engram name)
  - Timestamp
  - Message content (markdown rendered)
- [ ] User messages styled differently from Engram messages
- [ ] Auto-scroll to newest message
- [ ] Keyboard shortcuts: Enter to send, Shift+Enter for new line

---

## CHAT-003: Typing Indicator

**Description:** Visual feedback while Engram is generating a response.

**Acceptance Criteria:**
- [ ] Typing indicator appears when Engram is responding
- [ ] Animated dots or pixel art "typing" animation
- [ ] Indicator shows in message area where response will appear
- [ ] No "thinking" indicator (just typing)
- [ ] Streaming: Response appears word-by-word as generated

---

## CHAT-004: Conversation Context

**Description:** Engram has access to relevant documents during conversation.

**Acceptance Criteria:**
- [ ] Engram context includes:
  - Company-level documents (from Office)
  - Pod-level documents (from Whiteboard)
  - Individual documents (from their Desk)
  - Conversation history (within limits)
- [ ] Context injected into Engram system prompt
- [ ] User can reference documents: "Look at the Q3 report" - Engram retrieves if accessible
- [ ] Engram acknowledges when document is outside their access

---

## CHAT-005: Document Reference in Chat

**Description:** Users can explicitly attach or reference documents during conversation.

**Acceptance Criteria:**
- [ ] "Attach" button in chat input area
- [ ] Attach opens document picker showing:
  - Engram's accessible documents (Company + Pod + Desk)
  - Search/filter capability
- [ ] Selected document content included in next message context
- [ ] Visual indicator shows attached document
- [ ] Engram can quote/reference specific sections from attached doc
- [ ] User can attach multiple documents (up to 3 per message)

---

## CHAT-006: Conversation Persistence

**Description:** Conversations are saved and can be resumed.

**Acceptance Criteria:**
- [ ] All messages persisted to database
- [ ] Conversation linked to User + Engram pair
- [ ] Conversation history loadable when reopening chat
- [ ] Previous messages shown (most recent first, paginated/scrollable)
- [ ] Clear visual break between sessions: "--- Previous conversation (2 days ago) ---"
- [ ] "Start Fresh" option to begin new conversation thread

---

## CHAT-007: Conversation Energy (Token Management)

**Description:** Context window limits represented as "conversation energy" with graceful handling.

**User Experience:**
- Engrams have limited "energy" for each conversation (maps to context window)
- Visual energy meter shows remaining capacity
- At 90% usage, Engram naturally closes conversation
- Conversation outputs saved, new conversation can continue topic

**Acceptance Criteria:**
- [ ] Token counter tracks usage per conversation:
  - System prompt tokens
  - Conversation history tokens
  - Document context tokens
  - Current message tokens
- [ ] "Conversation Energy" meter displayed in chat UI:
  - Visual bar or percentage
  - Green (0-70%), Yellow (70-90%), Red (90%+)
  - Pixel art style (e.g., coffee cup filling/emptying)
- [ ] At 90% threshold, Engram automatically responds with closure message:
  - "I'm running low on energy, boss. Need to grab a coffee."
  - "Let me write down what we've covered so we can pick this up fresh."
  - Triggers conversation summary generation (see CONV-002)
- [ ] After closure:
  - Conversation marked as "completed"
  - User prompted to start new conversation or go to outputs
  - Previous conversation accessible as history (read-only)
- [ ] "End Conversation" button available anytime for manual closure

---

## CHAT-008: Conversation Closure

**Description:** Graceful end to conversations with output generation.

**User Flow:**
1. User clicks "End Conversation" or Engram runs low on energy
2. Engram says goodbye naturally
3. Conversation outputs prompt appears
4. User selects what to retain
5. Conversation archived

**Acceptance Criteria:**
- [ ] "End Conversation" button always visible
- [ ] On end:
  - Engram responds with natural sign-off in character
  - Outputs modal appears (see Conversation Outputs module)
- [ ] Completed conversations:
  - Marked as closed
  - History viewable but not continuable
  - Can "Start Fresh" for new conversation
- [ ] Promotes clean context management

---

## CHAT-009: Engram Profile in Chat

**Description:** Engram information visible during conversation.

**Acceptance Criteria:**
- [ ] Sidebar or collapsible panel shows:
  - Engram name and avatar
  - Role/title
  - Seniority level
  - Pod membership
  - Key expertise areas (tags)
  - Quick link to desk documents
  - "Coach" and "Let Go" settings access
- [ ] Profile collapsible to maximise chat area
- [ ] Mobile: Profile in header, expandable

---

## CHAT-010: Chat History View

**Description:** Users can browse past conversations with an Engram.

**Acceptance Criteria:**
- [ ] "History" tab/button in chat view
- [ ] Shows list of past conversations:
  - Date/time started
  - Duration or message count
  - First message preview
  - Status (completed, summary available)
- [ ] Clicking opens read-only view of conversation
- [ ] Search within conversation history
- [ ] Filter by date range

---

## CHAT-011: Chat Notifications

**Description:** No real-time notifications (Engrams don't message unprompted), but status indicators.

**Acceptance Criteria:**
- [ ] No push notifications (Engrams respond, don't initiate)
- [ ] In office view, active conversation indicated on Engram desk
- [ ] "In Conversation" indicator if returning to office mid-chat

---

## Token Budget Guidelines

| Component | Typical Tokens | Notes |
|-----------|---------------|-------|
| System prompt | ~500-1000 | Engram identity + instructions |
| Company docs | Variable | Summarised, not full content |
| Pod docs | Variable | Relevant excerpts |
| Desk docs | Variable | Full access |
| Conversation history | ~80% of budget | Main content |
| Buffer | 10% | Safety margin |

**Energy calculation:** `(used_tokens / max_tokens) * 100`

---

## UI/Brand Requirements (Chat Interface)

| Element | Specification |
|---------|---------------|
| **Chat background** | Engram's desk area, pixel art |
| **User messages** | Right-aligned, wooden frame style |
| **Engram messages** | Left-aligned, speech bubble with avatar |
| **Input field** | Wooden frame, cream background |
| **Send button** | Orange accent button |
| **Energy meter** | Pixel art coffee cup or battery |
| **Typing indicator** | Animated pixel dots |

---

## Recommended Libraries

| Library | URL | Use Case |
|---------|-----|----------|
| assistant-ui | https://github.com/assistant-ui/assistant-ui | Primary recommendation - AI-focused, streaming, theming |
| chatscope | https://github.com/chatscope/chat-ui-kit-react | Alternative - more styling control |
| Shadcn AI | https://www.shadcn.io/ai | Alternative - quick start option |

---

## Future Scope (Not MVP)

- Voice input/output
- Message reactions
- Message editing
- Code syntax highlighting in messages
- Image/file sharing in chat
- Conversation export (PDF/markdown)
