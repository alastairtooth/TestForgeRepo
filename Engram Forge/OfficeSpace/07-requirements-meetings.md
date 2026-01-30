# OfficeSpace - Detailed Requirements: Meeting Rooms

**Version:** 1.0
**Status:** Draft
**Last Updated:** 2026-01-13
**Module:** Meeting Rooms

---

## MEET-001: Access Meeting Room

**Description:** Users can start an instant meeting from the office view.

**Acceptance Criteria:**
- [ ] Meeting room visible in office view (pixel art meeting room area)
- [ ] Clicking meeting room navigates to `/office/meeting-room`
- [ ] Meeting room landing shows:
  - "Start a Meeting" button
  - Recent meetings list (if any)
- [ ] Cannot start meeting if already in active 1:1 chat (prompt to end first)

---

## MEET-002: Start Meeting - Select Attendees

**Description:** User selects which Engrams to invite to the meeting.

**User Flow:**
1. User clicks "Start a Meeting"
2. User selects Engrams to invite (from any pod)
3. User proceeds to set agenda

**Acceptance Criteria:**
- [ ] Attendee selection screen shows all hired Engrams grouped by pod
- [ ] Each Engram card shows:
  - Name and avatar
  - Role/title
  - Seniority level
  - Pod name
- [ ] User selects 2-4 Engrams (minimum 2, maximum 4 for MVP)
- [ ] Selection count shown: "2/4 attendees selected"
- [ ] Cannot proceed with fewer than 2 or more than 4
- [ ] "Next" button to proceed to agenda

---

## MEET-003: Start Meeting - Set Agenda & Coffee Level

**Description:** User sets the meeting topic, attaches relevant documents, and selects complexity level.

**User Flow:**
1. User enters meeting topic/agenda
2. User optionally attaches documents
3. User selects coffee level (model complexity)
4. User starts meeting

**Acceptance Criteria:**
- [ ] Agenda form includes:
  - Meeting topic/title (required, max 100 chars)
  - Agenda details (optional, multi-line, max 1000 chars)
  - Specific questions to address (optional, bulleted list)
- [ ] Document attachment:
  - "Attach Documents" button
  - Shows documents accessible to ALL selected Engrams (intersection of access)
  - Can attach up to 5 documents
  - Documents will be shared context for meeting
- [ ] Coffee Level selector (model complexity):
  - Visual: 1, 2, or 3 coffee cup icons
  - **1 Coffee** - "Light brew" - Simple model, longer meeting duration
  - **2 Coffees** - "Regular" (default) - Mid model, balanced duration
  - **3 Coffees** - "Triple shot" - Complex model, shorter duration
  - Tooltip explains trade-off: "More coffee = sharper thinking, but the team will tire faster"
- [ ] Duration indicator updates based on coffee level:
  - 1 Coffee: "~45 min meeting energy"
  - 2 Coffees: "~30 min meeting energy"
  - 3 Coffees: "~15 min meeting energy"
  - (Actual duration based on token limits, times are indicative)
- [ ] "Start Meeting" button

---

## MEET-004: Meeting Interface

**Description:** Multi-Engram collaborative chat where user asks questions and Engrams respond together.

**User Experience:**
- User types questions or statements
- Engrams collaboratively discuss and respond
- Responses show which Engram is speaking
- User can direct questions to specific Engrams or the group
- Transcript builds on screen in real-time

**Acceptance Criteria:**
- [ ] Meeting view at `/office/meeting-room/[meeting-id]`
- [ ] Visual: Pixel art meeting room with attendees around table
- [ ] Meeting header shows:
  - Meeting topic
  - Attendees (avatars)
  - Coffee level indicator
  - Meeting energy meter (same concept as chat)
- [ ] Chat-style interface:
  - User messages (questions/statements)
  - Engram responses with speaker identified
  - Each Engram's messages styled with their avatar/colour
- [ ] Engrams may:
  - Respond directly to user
  - Build on another Engram's point
  - Respectfully disagree with each other
  - Ask clarifying questions back to user
- [ ] User can direct questions:
  - "@Sarah, what do you think?" - Sarah responds first
  - General question - Engrams collaborate on response order
- [ ] Typing indicators show which Engram(s) are responding
- [ ] Streaming responses for natural conversation flow

---

## MEET-005: Meeting Energy Management

**Description:** Token-based duration represented as meeting energy, scaled by coffee level.

**Acceptance Criteria:**
- [ ] Meeting energy meter visible throughout meeting
- [ ] Energy calculation based on:
  - Total tokens used (all Engrams + user + documents)
  - Maximum tokens determined by coffee level:
    - 1 Coffee: Higher token limit (e.g., 32k)
    - 2 Coffees: Medium token limit (e.g., 16k)
    - 3 Coffees: Lower token limit (e.g., 8k) but more capable model
- [ ] Visual meter shows:
  - Coffee cup(s) depleting
  - Percentage remaining
  - Colour coding: Green → Yellow → Red
- [ ] At 90% energy used, meeting auto-concludes:
  - Lead Engram: "We're running low on steam here. Let me summarise what we've covered..."
  - Triggers meeting conclusion flow

---

## MEET-006: Meeting Conclusion

**Description:** Meetings end with summary generation and action item extraction.

**User Flow:**
1. Meeting energy depletes OR user ends meeting
2. Engrams collaboratively summarise discussion
3. Action items extracted
4. User reviews and confirms outputs
5. Meeting archived

**Acceptance Criteria:**
- [ ] "End Meeting" button available anytime
- [ ] On meeting end:
  - Brief concluding remarks from Engrams (in character)
  - System generates meeting summary
  - System extracts action items
- [ ] Meeting outputs modal shows:
  - Summary (editable before saving)
  - Action items list (editable, assignable)
  - Option to save full transcript
- [ ] User confirms outputs (see Conversation Outputs module)
- [ ] Meeting marked as completed
- [ ] Outputs saved to appropriate locations

---

## MEET-007: Meeting Transcript

**Description:** Full record of meeting conversation.

**Acceptance Criteria:**
- [ ] All messages persisted in real-time
- [ ] Transcript includes:
  - Timestamp for each message
  - Speaker identification
  - Full message content
  - Document references
- [ ] Transcript viewable during meeting (scroll back)
- [ ] Transcript saved on meeting end
- [ ] Completed meetings show read-only transcript

---

## MEET-008: Meeting History

**Description:** Users can view past meetings.

**Acceptance Criteria:**
- [ ] Meeting history at `/office/meeting-room/history`
- [ ] List shows past meetings:
  - Date/time
  - Topic
  - Attendees (avatars)
  - Coffee level used
  - Duration
  - Status (completed, has summary, has actions)
- [ ] Clicking meeting opens:
  - Full transcript (read-only)
  - Summary (if generated)
  - Action items (if generated)
- [ ] Search meetings by topic or attendee
- [ ] Filter by date range

---

## MEET-009: Cross-Pod Collaboration

**Description:** Meetings can include Engrams from different pods.

**Acceptance Criteria:**
- [ ] Any hired Engram can be invited regardless of pod
- [ ] Document access in meetings:
  - Company documents: Always accessible (all Engrams)
  - Pod documents: Only if ALL attendees are from that pod
  - Desk documents: Only owner can reference
- [ ] When attaching documents, only show documents accessible to all attendees
- [ ] If mixed pods, show warning: "Team documents won't be accessible - only company-wide docs"

---

## MEET-010: Meeting Limits

**Description:** MVP constraints on meetings.

**Acceptance Criteria:**
- [ ] Minimum 2 Engrams per meeting
- [ ] Maximum 4 Engrams per meeting (MVP)
- [ ] One active meeting at a time
- [ ] Cannot have active meeting + active 1:1 chat simultaneously
- [ ] Limits enforced at API level

---

## Coffee Level Model Mapping

| Coffee Level | Display Name | Model Tier | Token Budget | Best For |
|--------------|--------------|------------|--------------|----------|
| 1 ☕ | Light Brew | Simple/Fast | High (~32k) | Long brainstorms, general discussion |
| 2 ☕☕ | Regular | Mid/Balanced | Medium (~16k) | Most meetings, balanced depth |
| 3 ☕☕☕ | Triple Shot | Complex/Advanced | Low (~8k) | Complex problems, strategic decisions |

*Actual model mapping configured server-side, abstracted from user*

---

## Meeting Flow Summary

```
┌──────────────────┐
│  Start Meeting   │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Select Attendees │
│    (2-4 max)     │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│   Set Agenda &   │
│   Coffee Level   │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│     Meeting      │
│   (Discussion)   │
└────────┬─────────┘
         │
    Energy depletes
    or user ends
         │
         ▼
┌──────────────────┐
│    Conclusion    │
│ Summary + Actions│
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│    Archived      │
└──────────────────┘
```

---

## AI Integration Points

| Feature | AI Interaction |
|---------|----------------|
| Multi-Engram response | Existing meeting engine (orchestrates turns) |
| Model selection | Coffee level maps to model config server-side |
| Summary generation | AI summarises transcript |
| Action extraction | AI identifies action items from discussion |

---

## UI/Brand Requirements (Meeting Room)

| Element | Specification |
|---------|---------------|
| **Meeting room** | Pixel art conference room with table |
| **Attendee seats** | Engrams seated around table, animated |
| **Coffee level** | 1-3 coffee cup icons, clickable selector |
| **Energy meter** | Coffee cups depleting visually |
| **Messages** | Speech bubbles with Engram avatar/colour |
| **User input** | Bottom input bar, same as chat |
| **Transcript** | Scrollable area, grouped by speaker |

---

## Future Scope (Not MVP)

- More than 4 attendees
- Multiple meeting rooms
- Scheduled/recurring meetings
- Meeting templates (standard agendas)
- Meeting recording playback
- External participant invites (other users - multi-user feature)
