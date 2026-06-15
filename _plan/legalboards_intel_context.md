# Legalboards Intelligence System — Context & Knowledge Base

> This document is the master reference for the daily legal intelligence search system.
> It defines who Legalboards is, who they serve, what to search for, how to evaluate results, and how to categorize them.
> Every AI-powered search run should load this document as its primary context.

---

## 1. About Legalboards

**What it is:**
Legalboards is a visual workflow management platform built exclusively for law firms. It is not a case management system (CMS) — it is the workflow layer that sits on top of tools like Clio, MyCase, and PracticePanther to make work visible, structured, and owned.

**Core positioning:**
- CMS tools (Clio, MyCase) store data. Legalboards moves work.
- Law firms don't have a workload problem — they have a workflow problem. Work fails between steps, not inside tasks.
- Legalboards gives every matter clear stages, ownership, and next steps so work keeps moving without follow-ups.

**Three core problems it solves:**
1. **Operational Visibility** — See what stage every matter is in, what is pending, and what is stuck. No meetings, no follow-ups.
2. **Workflow Automation** — Automate handoffs, assignments, and stage transitions. Automatic task creation on stage change.
3. **Deadline Tracking** — Visual preparation pipelines so stalled work is caught before it becomes urgent.

**Key differentiator:**
Legalboards is the "movement layer" — not a filing cabinet. It answers "what happens next?" not "where is the file?"

**Integrations:**
Clio (primary), MyCase, PracticePanther, Filevine, LawPay, Office 365, G Suite.
Deep integration with Clio — Legalboards is a Clio App Partner and part of the Clio Embedded Apps program since 2019.

**Pricing:**
- Starter: $24/user/mo — up to 5 boards, 10 automations
- Standard: $39/user/mo — up to 10 boards, 60 automations, dashboard & reports (most popular)
- Professional: $58/user/mo — unlimited everything, CRM solution
- All plans: 7-day free trial, no credit card required

**Proof point:**
Goldberg & Osborne (Personal Injury firm) automated 7,618+ tasks/month, saved 380 hours/month, $10,951 in monthly operational costs.

**Markets:** US and Canada, English-language law firms, 5–50 staff.

**Company:** Built by Box Suite Inc. (Ultrahaus Digital Services), Toronto, Canada.

---

## 2. Ideal Customer Profile (ICP)

### Primary Personas

**Paralegal / Law Clerk**
- Predominantly female, late 20s–40s
- 5–15+ years of legal experience
- Manages 40–200+ active matters simultaneously
- Core pain: juggling too many tasks with no clear system, constant fire drills, missed deadlines, chasing clients and attorneys for information
- Tech profile: power user of whatever software the firm has, open to tools that genuinely help
- Emotional state: chronic overload, compassion fatigue, fear of making mistakes, feeling undervalued
- Language they use: "I'm dying," "drowning in paperwork," "always on fire," "herding cats," "it's just us"

**Office Manager / Firm Administrator**
- Often rose from paralegal/legal secretary ranks
- 30s–50s, reports directly to managing partner
- Responsible for billing, HR, IT, vendor management, workflow processes, firm operations
- Core pain: implementing change in a firm resistant to it, holding everything together with no authority to enforce it, burnout from wearing too many hats
- Tech profile: pragmatic, skeptical of hype, evaluates ROI carefully, wants proof before committing
- Emotional state: process-driven, craves efficiency, frustrated by attorney resistance, carries firm-wide risk on her shoulders

### Firm Profile
- 10–50 staff total (2–15 attorneys + paralegals + admin)
- Single or small number of offices
- Practice areas: Family Law, Personal Injury, Immigration, Probate/Estate Planning, Criminal Defense, Civil Litigation, Workers' Comp, Bankruptcy, Small Business/Corporate
- Uses Clio or MyCase as primary CMS
- Often has incomplete software adoption — attorneys don't use the tools consistently
- High volume, high stress, policy-light environment

### Key Buying Triggers
- Rapid firm growth or sudden staff changes
- A missed or near-missed deadline (malpractice scare)
- Client complaints about disorganization or communication
- Financial pressure to do more with fewer people
- New court rules or compliance requirements
- New office manager or managing partner with a modernization mandate

### Core Messaging That Resonates
- "Stop chasing. Start finishing."
- "See every matter status without asking."
- "Work fails between steps — not inside tasks."
- "No more missed deadlines."
- "Reclaim your evenings."
- "An extra pair of hands, not another tool to manage."
- Pain-first, outcome-led — lead with their problem, not the product

---

## 3. Search Categories & Intent

The system searches daily across five categories. Each has a defined intent so the AI knows what it's looking for within that category.

### Category 1: Legal Workflow Trends
**Intent:** Industry shifts in how law firms operate, manage matters, coordinate teams, and adopt new processes. Signs of the market moving toward or away from operational tools.
**Anchor terms:** legal case management, legal project management, legal operations, law firm workflow, matter management
**What makes a result relevant:** Discusses how law firms are changing how they work internally, not just legal outcomes.

### Category 2: Legal AI & Technology Adoption
**Intent:** How AI is entering law firm operations — tools, adoption rates, attorney reactions, paralegal impact. The dominant trend signal in the US market.
**Anchor terms:** legal AI, legal tech, law firm automation, legal technology, law firm software
**What makes a result relevant:** Practical implications for how law firms run, especially for non-attorney staff.

### Category 3: Office Manager & Paralegal Topics
**Intent:** Conversations, articles, or posts by or for the ICP personas about their daily challenges, tools, job satisfaction, and workflow pain points.
**Anchor terms:** paralegal challenges, law firm office manager, legal staff tools, paralegal productivity, law office management
**What makes a result relevant:** ICP is the subject or the author. Pain points, tool discussions, job realities.

### Category 4: Clio Ecosystem
**Intent:** Updates, news, integrations, community discussions, or opinion pieces about Clio and its app partner ecosystem. High-priority given Clio is the primary integration and the #1 search signal in the US.
**Anchor terms:** Clio Manage, Clio integration, Clio app partner, Clio update, Clio law firm
**What makes a result relevant:** Anything that affects the Clio ecosystem Legalboards operates in.

### Category 5: Legalboards Brand Mentions
**Intent:** Any external mention of Legalboards outside of owned channels — reviews, comparisons, social posts, forum discussions, press.
**Anchor terms:** "Legalboards" -site:legalboards.com
**What makes a result relevant:** Any third-party reference, positive or negative.

---

## 4. Search Sources

### Web (News, Blogs, Industry Sites)
Priority sources:
- Law Technology Today
- Above the Law
- ABA Journal
- Legal Tech News
- Clio Blog
- The Lawyerist
- Thomson Reuters Legal blog

### Reddit Subreddits
Pull last 24h posts. Pass titles + body to AI for relevance filtering — do not keyword match on Reddit.
- r/paralegal — primary ICP community
- r/Lawyertalk — attorney + staff discussions
- r/LawFirm — firm operations topics
- r/legaltech — legal technology discussions
- r/LegalAdvice — monitor only for pain point signals, not tool discussions

### LinkedIn (future — on hold)
Pending evaluation of Apify or PhantomBuster for ethical scraping.

---

## 5. Relevance Filter Criteria

A result is worth capturing if it answers YES to at least one of these:

1. Could this inform a content piece Legalboards could write or share?
2. Does this reflect a pain point, trend, or conversation our ICP is having?
3. Does this affect the Clio ecosystem we operate in?
4. Is this a competitor move or market signal Legalboards should be aware of?
5. Is this a direct mention of Legalboards outside our own channels?

**Filter OUT if:**
- It is a court case summary with no operational angle
- It is academic or bar association theory with no practice implications
- It is not written for or about law firm operations
- It is from Legalboards own channels (blog, social, website)
- It is a duplicate of a story already captured this week

---

## 6. Output Schema (Google Sheet Columns)

Each captured result produces one row with the following fields:

| Column | Description |
|---|---|
| Date Captured | ISO date the script ran |
| Published Date | When the content was originally published |
| Title | Article/post title or first line of post |
| Source | Publication name, subreddit, website |
| URL | Direct link to the content |
| Category | One of: Legal Workflow Trends / Legal AI & Tech / Office Manager & Paralegal Topics / Clio Ecosystem / Legalboards Mentions |
| Signal Type | News / Opinion / Discussion / Review / Mention / Research |
| Summary | 2–3 sentence neutral summary of what the content says |
| Relevance Notes | 1 sentence on why this was captured — what it signals for Legalboards |
| Reviewed | Human fills this in: Yes / No / Used |

---

## 7. What This System Is NOT For

- Generating content (that is a human decision after review)
- Editorial judgment on tone or positioning
- Summarizing Legalboards own content
- Legal advice or case outcome monitoring
- Competitive pricing intelligence (separate process)

---

## 8. Key Language & Terms to Know

| Term | Meaning in context |
|---|---|
| CMS / Case Management Software | Clio, MyCase, PracticePanther — what Legalboards sits on top of |
| Workflow layer / movement layer | Legalboards' category positioning |
| Matter | A legal case or client project |
| Board | A Kanban-style visual workflow in Legalboards |
| Automation | Triggered task creation or notification on stage change |
| ICP | Ideal Customer Profile — paralegal or office manager in a 10–50 staff US/Canada law firm |
| Clio App Partner | Legalboards' official status in the Clio ecosystem since 2019 |
| LPM | Legal Project Management — growing discipline in law firms |
| Legal ops | Legal operations — the business/process side of running a law firm |

---

*Last updated: June 2026*
*Maintained by: Legalboards / Box Suite Inc.*
