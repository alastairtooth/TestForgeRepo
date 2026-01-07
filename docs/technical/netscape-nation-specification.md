# Netscape Nation Content Automation System
## Technical Specification Document

**Version:** 1.1  
**Date:** 07/12/2025  
**Platform:** n8n workflow automation  
**Target Site:** netscapenation.co.uk

---

## Executive Summary

The Netscape Nation Content Automation System is a sophisticated multi-workflow n8n automation pipeline that generates, reviews, and publishes technology journalism content. The system supports two primary content types: automated daily tech news briefs and manually-triggered feature articles. It employs a multi-agent architecture with distinct author personas, editorial review processes, fact-checking, and full WordPress publishing integration including AI-generated featured images.

---

## System Architecture

### Workflow Inventory

| Workflow Name | Trigger Type | Status | Purpose |
|--------------|--------------|--------|---------|
| NetscapeNation: Get Persona | Webhook | - | Serves persona definitions via API |
| NetscapeNation: Research News Article | Webhook | **Active** | Aggregates news from RSS sources |
| NetscapeNation: Research Tech History | Webhook | **Active** | Historical "This Day in Tech" content |
| NetscapeNation: Write News Article | Scheduled (01:00 daily) | Inactive | Generates daily tech brief |
| NetscapeNation: Review Article | Webhook | Inactive | Editorial review and revision loop |
| NetscapeNation: Write Feature Article | Manual | Inactive | Creates new feature articles from briefs |
| NetscapeNation: Rewrite Feature Article | Manual | Inactive | Rewrites existing published articles |
| Publish WordPress Post | Webhook / Sub-workflow | Inactive | Handles WordPress publishing pipeline |

### Inter-Workflow Communication

Workflows communicate via HTTP webhooks hosted at `n8n.deskpoint.com`:

- `/webhook/netscapenation/getPersona` - Persona retrieval
- `/webhook/netscapenation/researchNewsArticle` - News research trigger
- `/webhook/netscapenation/researchTechHistory` - Tech history research trigger
- `/webhook/netscapenation/reviewArticle` - Editorial review trigger
- `/webhook/post-markdown-to-wp` - WordPress publishing trigger

---

## Workflow 1: Get Persona

### Purpose
Centralised persona management service that provides author and editor persona definitions to other workflows via webhook.

### Available Personas

| Persona ID | Name | Role | Temperature |
|------------|------|------|-------------|
| Sophie | Sophie Calder | Junior Features Editor, 22, Brighton | 0.52 |
| Nathan | Nathan Clarke | Senior Journalist, 52, London | 0.30 |
| Editor | (Editorial persona) | Editorial review | Variable |
| Talia | Talia (surname TBC) | Writer | Variable |
| Gary | Gary (surname TBC) | Open-source/privacy journalist | Variable |
| Rachel | Rachel (surname TBC) | Feature writer | Variable |
| Tom | Tom (surname TBC) | Writer | Variable |

### Persona Structure

Each persona definition includes:

- **PersonaName** - Display name
- **PersonaPrompt** - Comprehensive character definition including:
  - Biographical details and professional background
  - Cultural DNA and personality traits
  - Technical expertise and systems mastered
  - Voice and perspective guidelines
  - Authority markers and credibility sources
  - Banned phrases and patterns
  - Real-life reference bank
  - Signature moves (mandatory per article)
  - Default assumptions (audience, tone, spelling, currency, word count)
- **SamplingTemperature** - LLM temperature setting (0.0-1.0)

### Example Persona: Sophie Calder

Sophie Calder is the 22-year-old Junior Features Editor based in Brighton. A Gen-Z writer who approaches retro tech with academic rigour and hands-on determination. Her BA in Digital Media and Cultural Studies (University of Sussex) provides intellectual framework for understanding retro computing as cultural resistance.

**Technical Arsenal:** Amstrad CPC 464/6128, ZX Spectrum, Amiga 500/1200, Atari ST, BBC Micro, Commodore 64. Skills include motherboard re-capping, CRT degaussing, floppy belt swaps, PSU repair.

**Voice:** Confidently approachable, academically playful, generational bridge between eras.

**Signature Moves Required:**
- Start with compelling technical or cultural hook
- Include at least one realistic British 80s/90s retro reference
- Address readers directly with editorial confidence
- Ground all claims in verifiable sources
- Share insights with professional confidence

### Example Persona: Nathan Clarke

Nathan Clarke is the 52-year-old Senior Journalist and retro technology historian based in London. Former sysop of Byte-Back BBS with 25+ years covering technology for Personal Computer World, Amstrad Action, 8-Bit, and other UK computing magazines.

**Technical Arsenal:** Dragon 32, Amstrad CPC 464/6128, BBC Micro, Atari ST, ZX Spectrum 48K/128K, early PCs (8086-486), Amiga 500/1200, Acorn Archimedes. Network experience includes BBS operation (FidoNet), dial-up networking, UUCP, Usenet.

**Voice:** Scholarly precision with lived experience, measured authority, composed storytelling.

**Core Philosophy:** "The web was never meant to be polished - it was meant to be an adventure."

---

## Workflow 2: Research News Article

### Purpose
Aggregates technology news from multiple RSS sources, filters for relevance to Netscape Nation's editorial priorities, and selects stories for the daily tech brief.

### Trigger
Webhook: `POST /webhook/netscapenation/researchNewsArticle`

### RSS Sources

| Source | Feed URL |
|--------|----------|
| Bing Technology | https://www.bing.com/news/search?q=technology&format=rss |
| The Guardian Technology | Guardian Technology RSS feed |
| Computer Weekly IT News | Computer Weekly RSS feed |
| Reuters Tech News | (Configured but currently disconnected) |

### Processing Pipeline

1. **Parallel RSS Fetch** - All configured RSS feeds are fetched simultaneously
2. **Content Extraction** - Each feed is processed to extract headlines, URLs, and summaries
3. **Content Merge** - All RSS content is combined into a unified content package
4. **Previous Article Retrieval** - Fetches yesterday's Tech Brief from WordPress (category ID 440) to avoid duplicate coverage
5. **Story Extraction** - Parses H3 headlines from previous article to build exclusion list
6. **Perplexity News Curation** - AI-powered story selection using Perplexity's `sonar-reasoning-pro` model

### News Curation Prompt (Perplexity)

The curation prompt implements a sophisticated editorial framework:

**Time Filter:**
- Publication window: Last 72 hours (extends to 96 hours if fewer than 5 candidates)

**Duplicate Exclusion:**
- Stories with >85% headline similarity to previous coverage are excluded
- Same core event with different angle is excluded

**Instant Exclusions:**
- Stock market news, financial analysis, crypto/IPO hype
- Press releases, generic corporate PR
- Explainers, backgrounders, FAQs (unless major breaking news)
- Product reviews/lifestyle tech (unless major retro hardware)
- Video-only content without substantial text

**Editorial Priority Tiers:**

| Tier | Score | Content Types |
|------|-------|---------------|
| Tier 1 | 9-10 | National/regional digital infrastructure, British tech heritage (Sinclair, ARM, Ferranti, BBS, Raspberry Pi), Security/cultural events with UK impact, Regional UK tech hubs |
| Tier 2 | 7-8 | Browser/AI upstarts (Comet, Vivaldi, Perplexity), Scene/community news, digital preservation, Creative hacks, modding, underdog innovation |
| Tier 3 | 6+ | AI/software stories with creative/retro/cultural or British connection |

**Regional Priority Rule:**
Stories featuring UK regions outside London/South East or reviving British computing heritage are automatically treated as Tier 1. At least one regional or UK heritage story must be included if available.

**Source Diversity:**
Maximum two stories per publication per brief.

**Output Requirements:**
- Always select 5 stories minimum, up to 7 if exceptional candidates exist
- Each story includes: Exact headline, URL, Source, Date, Relevance score, Summary, Gen-X Connection

---

## Workflow 3: Research Tech History

### Purpose
Generates "This Day in Tech History" content by looking up historical tech events from a curated Google Sheets database and producing detailed research briefs via Perplexity.

### Trigger
Webhook: `POST /webhook/netscapenation/researchTechHistory`

**Input Parameter:**
- `date` - The date to look up historical events for

### Data Source

**Google Sheets Document:** "This Day in Tech History"
- Document ID: `1gLhP-fKNnaMMO8e-BNHR8qeYuWCmz_R9yHmngAMrsJY`
- Structure: One sheet per month (January, February, etc.)
- Columns: Date, Month, Year, Event, Description
- Lookup: Sheet selected by month name, filtered by day number

### Processing Pipeline

1. **ApiRequest** - Webhook receives date parameter
2. **Read Google Sheets** - Queries the appropriate month sheet, filtering by day number
3. **Generate Prompt** - Builds research prompt from available events for that date
4. **Perplexity (sonar-pro)** - Generates detailed research brief
5. **Clean-up Output** - Strips markdown code blocks, extracts content
6. **ApiResponse** - Returns research to calling workflow

### Research Prompt Structure

When multiple events exist for a date, the prompt presents them as options:

```
Choose ONE event to research:
[Date] [Month] [Year]: [Event] - [Description]
Or
[Date] [Month] [Year]: [Event] - [Description]
```

**Required Coverage (250-350 words):**
1. Event Overview - Date, key people, companies, specs, major facts
2. Historical Context - Industry trends, competing products, user expectations
3. Technical Details - Key technologies, innovations, predecessor systems
4. Key Figures & Companies - Bios, company history, team structure
5. Immediate Impact - Sales, adoption, press reactions
6. Legacy - Influence on later tech, standards, user behaviour
7. Modern Relevance - Links to current tech, lessons, parallels

### Output Format

```json
{
  "techHistoryResearch": "...",
  "storyCount": 1,
  "inputTokens": 0,
  "outputTokens": 0
}
```

### Status
**Active:** true

---

## Workflow 4: Write News Article

### Purpose
Generates the daily Netscape Nation tech brief by combining researched news content with a selected author persona.

### Trigger
Scheduled: Daily at 01:00 (Europe/London timezone)

### Processing Pipeline

1. **Research Trigger** - Calls Research News Article workflow via HTTP
2. **Persona Selection** - Manual selection of author (Choose Persona node)
3. **Persona Retrieval** - Fetches full persona definition from Get Persona workflow
4. **Content Merge** - Combines research output with persona context
5. **Article Generation** - Multi-step agent pipeline:
   - Author: Set up Persona
   - Author: Read Today's News
   - Author: How to Write
   - Author: Write Article
6. **Draft Capture** - Formats and captures generated article
7. **Review Handoff** - Sends to Review Article workflow

### Model Configuration

**Model Selection:** Configurable via SelectEditorModel node

| Provider | Model | Use Case |
|----------|-------|----------|
| OpenAI | GPT-5 | Primary author model |
| Anthropic | Claude Sonnet 4.5 | Alternative author model |

**Supporting Infrastructure:**
- Simple Memory node for conversation context
- Think node for chain-of-thought reasoning

---

## Workflow 5: Review Article

### Purpose
Comprehensive editorial review pipeline including fact-checking, editor review, author revision, and final output processing.

### Trigger
Webhook: `POST /webhook/netscapenation/reviewArticle`

### Processing Pipeline

#### Phase 1: Fact-Checking (Perplexity)

Uses Perplexity's `sonar-pro` model with a detailed fact-checking prompt that prioritises:

**Critical Fixes (Must Fix):**
- Company names, leadership, major dates
- Technical specifications, financial figures
- Legal/regulatory facts
- Metaphors and process descriptions that misrepresent audience experience
- Inaccurate descriptions of technical documentation

**Important Fixes (Fix If Clearly Wrong):**
- Product names and versions
- Corporate relationships, market data
- Geographic details
- Misleading metaphors or descriptions

**Minor Issues (Editorial Judgment):**
- Approximate figures
- Casual timeframes
- Cultural references (if authentic)
- Voice/tone choices

**Voice Preservation Priority:**
The fact-checker is explicitly instructed to preserve Gen-X voice elements including authentic cultural memories, natural approximations, journalistic hedging, and conversational transitions.

**Retro Metaphor Reference:**
The prompt includes a detailed reference bank of correct retro tech metaphors:
- Modems: "screech of dial-up handshake" (NOT "hiss" or "mechanical whirr")
- Ceefax/Teletext: "waiting for pages to cycle round" (NOT "queue")
- Printers: "screech of a dot matrix printer", "tearing perforated paper"
- 1980s Shopping: Maplin, John Menzies, WH Smiths, Boots, Comet, Dixons

#### Phase 2: Editor Review

**Editor Agent Pipeline:**
1. TheEditor - Main editor agent node
2. Editor: Set up Persona - Loads editor persona
3. Editor: Read the draft Article - Feeds draft to editor
4. Editor: Review Article - Evaluates for quality, voice consistency, factual accuracy

**Editor Model Options:**
- GPT-4.1 (primary)
- Claude Sonnet 4.5 (alternative)

#### Phase 3: Author Revision

If revisions are needed:

1. Author: Get up Persona - Reloads author persona
2. Author: Read Draft Article - Feeds draft with editorial feedback
3. Author: Update Article - Revises based on editor feedback

Both editor and author agents maintain separate memory contexts across their interaction chains.

#### Phase 4: Output Processing

1. **Collate Feedback** - Aggregates fact-check and editorial review
2. **Remove em-dashes** - Text cleanup (editorial style requirement)
3. **AISummarise** - Generates excerpt for WordPress and email
4. **Markdown to HTML** - Converts for WordPress and email formats

#### Phase 5: Distribution

**Email Distribution:**
- Markdown to HTML conversion for email
- Email Netscrape News node sends to subscriber list

**WordPress Publishing:**
- Conditional check for new post vs update (Publish if PostId is empty)
- Routes to either Publish Article or Update a post

---

## Workflow 6: Write Feature Article

### Purpose
Generates longer-form feature articles from story briefs, using the same persona and editorial infrastructure as news articles.

### Trigger
Manual execution (When clicking 'Execute workflow')

### Input Configuration

The UserContent node defines article parameters:

```javascript
const model = "claude"           // or "gpt"
const authorId = "Rachel"        // Persona ID
const focusKeywordPhrase = "Ringtone"
const featuredImageStyle = ""    // Optional image generation guidance
const categories = ""            // WordPress categories
const tags = ""                  // WordPress tags
const storyBrief = `...`         // Detailed story brief
const markdown = ``              // Pre-existing content (if any)
```

### Story Brief Structure

Story briefs include:
- Working title
- Brief description
- Key angles to explore
- Research directions
- Emotional/cultural context

**Example Brief (Ringtone article):**
- Title: "Ringtone Realness: The Lost Soundtrack of Our Digital Lives"
- Angles: UK ringtone/ringback explosion, cultural identity through sound, decline of phone sound, digital uniformity vs Gen-X customisation, nostalgia as rebellion

### Article Structure Framework

The ArticlePrompts node provides flexible structural guidance:

**Approach Options:**
- Investigative Deep-Dive
- Market Analysis
- Product Archaeology
- Historical Evolution
- Cultural Analysis
- Present-Day Investigation

**Section Flow Guidance:**
- Introduction: 200-250 words
- Historical Context: 300-400 words
- Modern Implications: 300-400 words
- Future Outlook: 200-300 words
- Conclusion: 150-200 words

### Writing Guidelines

**Primary Rule:** Never use em-dashes (—) or en-dashes (–). Replace all with hyphens, commas, or separate sentences.

**Voice Priority:** If a style rule and persona voice conflict, the persona wins.

**Banned Patterns:**
- "Feels like...", "Echoes..."
- "X meets Y", "X vs Y", "When X Met Y"
- "Remember X?" as opener
- "Those moments seem quaint now"
- Horizontal rules between stories
- Fabricated URLs, sources, or headlines

**Required Elements:**
- Observable facts, real technical details
- British spelling, currency (always convert foreign currencies)
- Short, clear sentences (aim for under 18 words)
- Only one "those who remember..." if unavoidable

### Processing Pipeline

1. **UserContent** - Load story brief and configuration
2. **Article** - Structure article data with category list
3. **TheAuthor** - Fetch persona via webhook
4. **ArticlePrompts** - Load structure and guidelines
5. **Merge** - Combine all inputs
6. **Author Agent Pipeline:**
   - Author: Set up Persona
   - Author: Prepare to write
   - Author: Write Article
7. **DraftArticle** - Capture output
8. **Review and Publish Article** - Hand off to review workflow

### Category List

Available WordPress categories:
- Netscrape News, Digital Culture, Consumer Electronics
- Tech & Society, Internet Evolution, Tech History
- Retail & E-Commerce History, Search Engine History
- Tech Evolution, Artificial Intelligence, Digital Future
- Future of Work, Gaming, Innovation
- Retro, Retro Computing, Retro Gaming, Retro Tech
- Software, Tech News, Technology Trends
- Wearable Technology, Web 1.0 Revival

---

## Workflow 7: Rewrite Feature Article

### Purpose
Retrieves an existing published article from WordPress and rewrites it using the persona system while preserving the original post ID for update.

### Trigger
Manual execution

### Key Differences from Write Feature Article

1. **Source:** Fetches existing post from WordPress via "Get a post" node
2. **Content Extraction:** Converts WordPress HTML back to markdown
3. **Metadata Preservation:** Extracts author, focus keyword, and title from Yoast SEO data
4. **Post ID Tracking:** Passes original post ID to review workflow for update rather than new post creation

### Processing Pipeline

1. **Get a post** - WordPress node retrieves existing article
2. **Markdown** - Converts HTML content to markdown
3. **UserContent** - Extracts metadata (author, keyword, title)
4. **Article** - Structures article data
5. **TheAuthor** - Fetches persona
6. **ArticlePrompts** - Loads guidelines
7. **Author Agent Pipeline** - Rewrites article
8. **Review and Publish Article** - Updates existing post (via postId parameter)

### Model Configuration

| Provider | Model |
|----------|-------|
| OpenAI | GPT-4.1 |
| Anthropic | Claude Sonnet 4 |

---

## Workflow 8: Publish WordPress Post

### Purpose
Comprehensive WordPress publishing pipeline handling content formatting, taxonomy management, metadata generation, featured image creation, and final publication.

### Triggers

- Webhook: `POST /webhook/post-markdown-to-wp`
- Sub-workflow execution from other workflows

### Processing Pipeline

#### Phase 1: Content Preparation

**Clean Markdown and Make HTML Content Section:**
1. **Webhook / When Executed** - Entry points
2. **GetArticle** - Load article data
3. **Markdown to HTML** - Convert markdown to WordPress-compatible HTML

#### Phase 2: Author and Metadata

1. **Get WordPress Author** - Fetch WordPress author ID
2. **GetAuthor** - Extract author data
3. **GetMetadataPrompt** - Build prompt for metadata generation
4. **Create Wordpress Metadata (GPT-4-Turbo)** - Generate SEO metadata
5. **GetMetadata** - Parse generated metadata

**Generated Metadata Includes:**
- Title
- Slug
- Meta description (for Yoast)
- Focus keyword phrase
- Excerpt
- Categories and tags
- Featured image prompt

#### Phase 3: Taxonomy Management

**Create Missing WordPress Tags:**
1. **Initialise Tag List** - Parse tags from metadata
2. **Loop through Tags** - Iterate through each tag
3. **Create Wordpress Tag** - Create new tags via REST API (continues on error for existing tags)
4. **Get WordPress TagId** - Retrieve tag IDs
5. **Match WordPress Tag Ids** - Map to WordPress IDs

**Load Categories:**
1. **Get WordPress Categories** - Fetch all categories (per_page=100)
2. **Match WordPress Category Ids** - Map article categories to WordPress IDs

#### Phase 4: Post Creation

1. **GetCategoriesAndTags** - Compile final taxonomy assignments
2. **Create Wordpress Draft Post** - Create post in draft status with:
   - Title
   - Content (HTML)
   - Slug
   - Author ID
   - Categories
   - Tags
   - Status: draft

#### Phase 5: Featured Image Generation

**Generate and Upload WordPress Featured Image:**
1. **Generate Wordpress Image (GPT Image 1)** - Creates image using OpenAI's gpt-image-1 model
   - Size: 1536x1024
   - Prompt from metadata
2. **Upload Wordpress Image** - POST to `/wp-json/wp/v2/media`
   - Content-Disposition header with slug-based filename
   - Binary data upload
3. **Wait for Image Upload** - Pause for upload completion
4. **Get Uploaded Image Details** - Retrieve image metadata
5. **GetFeaturedImageAltText** - Extract/generate alt text
6. **Update Wordpress Image** - Set image metadata

#### Phase 6: Publication

1. **GetWordPressPostData** - Retrieve created post details including ID
2. **Publish WordPress Post** - PATCH request to update post:
   - featured_media: Image ID
   - excerpt: Generated excerpt
   - yoast_keyword: Focus keyword
   - yoast_description: Meta description
   - slug: Final slug
   - status: publish
3. **Store Post Data** - Persist post data for logging/reference

---

## Model Configuration Summary

### Models in Use

| Model | Provider | Use Cases |
|-------|----------|-----------|
| sonar-reasoning-pro | Perplexity | News curation |
| sonar-pro | Perplexity | Fact-checking |
| GPT-5 | OpenAI | Author agent (news) |
| GPT-4.1 | OpenAI | Author/editor agents |
| GPT-4-Turbo | OpenAI | Metadata generation |
| gpt-image-1 | OpenAI | Featured image generation |
| Claude Sonnet 4.5 | Anthropic | Alternative author/editor |
| Claude Sonnet 4 | Anthropic | Rewrite author |

### Temperature Settings

Temperature is persona-specific and passed to model calls:
- Nathan Clarke: 0.30 (measured precision)
- Sophie Calder: 0.52 (balanced creativity)
- Other personas: Variable

---

## WordPress Integration

### API Endpoints Used

| Endpoint | Method | Purpose |
|----------|--------|---------|
| /wp-json/wp/v2/posts | GET | Fetch posts |
| /wp-json/wp/v2/posts | POST | Create posts |
| /wp-json/wp/v2/posts/{id} | PATCH | Update posts |
| /wp-json/wp/v2/categories | GET | List categories |
| /wp-json/wp/v2/tags | GET | List tags |
| /wp-json/wp/v2/tags | POST | Create tags |
| /wp-json/wp/v2/media | POST | Upload images |
| /wp-json/wp/v2/users | GET | List users/authors |

### Authentication
WordPress API credentials stored in n8n credential store (ID: UhBDbeTT5BYUOobS)

### Yoast SEO Integration
Custom fields populated:
- yoast_keyword
- yoast_description

---

## Editorial Standards

### British English Requirements

- Spelling: realise, colour, organised, -ise endings
- Currency: Always £, convert from $ if needed
- Date format: DD/MM/YYYY
- Measurement: Miles for distance, metric for small measurements

### Content Guidelines

**Word Counts:**
- News briefs: As needed for story count
- Feature articles: 1000-1400 words (Nathan), 1000-1200 words (Sophie)

**Structural Requirements:**
- Title format: # [Title]
- Subheadings format: ### [Subheading]
- No horizontal rules between sections

**Voice Requirements:**
- Persona voice dominates all content
- First-hand anecdotes where natural
- UK retro tech references required
- Economic/human cost angles
- Direct reader address
- Preservation/community memory elements

---

## System Configuration

### Timezone
All workflows configured for Europe/London

### Caller Policy
workflowsFromSameOwner - Workflows can only be called by workflows owned by the same user

### Instance ID
70b4c278e64475e43b49820fe7ff5bb2ce575fc7af7f50d5aba71565972fd62e

### Workflow Tags
All Netscape Nation workflows tagged with "NetscapeNation" (ID: pC5o1eUbJYIozIet)

---

## Appendix A: Complete Workflow Dependency Graph

```
Scheduled Trigger (01:00)
    │
    ▼
NetscapeNation: Write News Article
    │
    ├──► NetscapeNation: Research News Article (HTTP)
    │       │
    │       ├── RSS Feeds (Bing, Guardian, Computer Weekly)
    │       ├── WordPress API (Previous article)
    │       └── Perplexity API (Story curation)
    │
    ├──► NetscapeNation: Research Tech History (HTTP)
    │       │
    │       ├── Google Sheets (This Day in Tech History)
    │       └── Perplexity API (Research brief)
    │
    ├──► NetscapeNation: Get Persona (HTTP)
    │
    └──► NetscapeNation: Review Article (HTTP)
            │
            ├── Perplexity API (Fact-check)
            ├── Editor Agent (GPT-4.1 / Claude)
            ├── Author Agent (GPT-4.1 / Claude)
            │
            └──► Publish WordPress Post (HTTP/Sub-workflow)
                    │
                    ├── GPT-4-Turbo (Metadata)
                    ├── GPT Image 1 (Featured image)
                    └── WordPress API (Tags, Categories, Posts, Media)
```

---

## Appendix B: Noted Items

### Disconnected Components
- **Reuters Tech News RSS** - Configured in Research News Article but output not connected

### Workflow Status Summary
**Active Workflows:**
- NetscapeNation: Research News Article - active: true
- NetscapeNation: Research Tech History - active: true

**Inactive Workflows:**
- NetscapeNation: Get Persona - active: false
- NetscapeNation: Write News Article - active: false
- NetscapeNation: Review Article - active: false
- NetscapeNation: Write Feature Article - active: false
- NetscapeNation: Rewrite Feature Article - active: false
- Publish WordPress Post - active: false

Note: The two research workflows are active, suggesting the system is configured for research components to run continuously while the full publishing pipeline requires manual activation.

---

*End of Specification Document*
