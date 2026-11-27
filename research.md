# Research

Sources behind the insights, each with what it says and how the tool uses it. Keep numbers exact, note sample sizes, and say when a finding is weak or conflicting.

## Conversation length and failure loops

- [Laban et al., LLMs Get Lost in Multi-Turn Conversation (ICLR 2026)](https://arxiv.org/abs/2505.06120): average 39% drop from single-turn to multi-turn across six tasks; models lock onto early assumptions and rarely recover. Recap/snowball strategies help partly. User advice in the paper: "If time allows, try again" and "Consolidate before retrying". **Use**: session-depth insight, "two strikes then reset" habit.
- [Chroma: Context Rot](https://trychroma.com/research/context-rot): performance degrades as input length grows, even on simple tasks. **Use**: long-session caveat.
- [IFScale: How Many Instructions Can LLMs Follow at Once?](https://arxiv.org/abs/2507.11538): instruction following degrades as the number of instructions grows. **Use**: "long bundled asks" insight, "number your asks" habit.
- [Ambig-SWE](https://arxiv.org/html/2502.13069v3): underspecified issues lower agent success; asking clarifying questions recovers much of it, but agents rarely ask. **Use**: "send the error / give scope" habit.
- [Google: Prompting LLMs for code editing, struggles and remedies (2025)](https://arxiv.org/pdf/2504.20196v2): about 7% of in-IDE edit requests are identical or near-identical re-prompts (a struggle signal); failed prompts usually miss specifics, an operationalization plan, scope, codebase context, or intent. **Use**: re-prompt rate comparison, five-things checklist.

## Productivity and learning

- [METR, early-2025 study](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/): experienced developers took 19% longer with AI (CI +2% to +39%) but believed they were about 20% faster.
- [METR, uplift update (Feb 2026)](https://metr.org/blog/2026-02-24-uplift-update/): new estimates lean toward a speedup (-18%, CI -38% to +9%; -4%, CI -15% to +9%), but METR calls the data unreliable because developers increasingly refuse to work without AI. **Use**: "feeling fast isn't proof" insight.
- [Anthropic: AI assistance and coding skill formation (2026)](https://www.anthropic.com/research/AI-assistance-coding-skills): people who delegated scored 17% lower on a later quiz; those who asked conceptual follow-ups kept their learning. **Use**: curiosity metric.
- [Bastani et al., PNAS 2025](https://knowledge.wharton.upenn.edu/article/without-guardrails-generative-ai-can-harm-education/): ~1,000 high school students; plain GPT access lowered unassisted exam scores 17%, a tutor-style AI showed no drop.
- [MIT Media Lab: Your Brain on ChatGPT](https://www.media.mit.edu/publications/your-brain-on-chatgpt/) and [Lee et al., CHI 2025](https://www.microsoft.com/en-us/research/?p=1135061): cognitive offloading and lower critical-thinking effort with high AI trust.
- [Huang et al., Professional developers don't vibe, they control (2025)](https://arxiv.org/abs/2512.14012): 13 observations + 99 surveyed experienced developers; they plan with clear context, keep agents on few tasks at a time, and validate with tests and version control. **Use**: parallel-session and juggling insight.

## Population baselines

- [OpenAI: How people are using ChatGPT](https://openai.com/index/how-people-are-using-chatgpt/): 1.5M messages; 49% asking, 40% doing, 11% expressing.
- [Anthropic Economic Index: software development](https://anthropic.com/research/impact-software-development): Claude Code 79% automation vs 49% on Claude.ai; feedback-loop pattern 35.8% vs 21.3%.
- [Anthropic: How people use Claude for support, advice and companionship (2025)](https://www.anthropic.com/research/how-people-use-claude-for-support-advice-and-companionship): about 4.5M Claude.ai chats; affective conversations are 2.9%, companionship and roleplay under 0.5%; sentiment usually improves over a conversation. **Use**: baseline for "expressing" share (conversation-level, not prompt-level).
- [OpenAI and MIT Media Lab: affective use and emotional well-being (2025)](https://arxiv.org/abs/2504.03888): 3M+ conversations and a 4,000+ user survey; affective cues absent from most conversations and concentrated in a small group of heavy users; very high use correlates with self-reported dependence. Correlational, US/English only. **Use**: context for emotional-expression metrics.
- [Fang et al., AI-Wrapped (MIT Media Lab, 2026)](https://arxiv.org/abs/2602.18415): 82 users, 48,495 conversations; use peaks at 12–15h and 22–23h; emotional/existential themes in 75.6% of users. Self-selected sample, GPT-5 labels.
- [Semrush: real ChatGPT conversations](https://www.semrush.com/news/251916-user-strategies-and-insights-from-real-chatgpt-conversations/): median 15 words per message (2023 data).
- [YouGov 2025](https://today.yougov.com/topics/technology/survey-results/daily/2025/04/30/dcf71/2): 43% of 12,000 AI users in 17 countries regularly say please or thank you.
- [Dhakal et al., 136M keystrokes](https://userinterfaces.aalto.fi/136Mkeystrokes/): average 52 wpm.
- [Brysbaert 2019](https://www.bps.org.uk/research-digest/most-comprehensive-review-date-finds-average-persons-reading-speed-slower): adults read 238 wpm (non-fiction), slower in a second language.

## Language, tone, time

- [Pennebaker, The secret language code](https://www.scientificamerican.com/article/the-secret-language-code/): pronouns track status and focus; higher-status people say "I" less; "we" rises after shared experiences.
- [Liu et al., ESL and typos (2026)](https://arxiv.org/abs/2604.04723): ESL variation plus typos hurts more than either alone, but not additively.
- Politeness: mixed (2024 study: rude prompts worse; 2025: slightly better on GPT-4o; later work: model-dependent). Treat tone as low impact.
- [Fucci et al., Need for Sleep](https://arxiv.org/abs/1805.02544): sleep-deprived novice developers produced ~50% lower quality code.
- [Wharton: chronotype](https://knowledge.wharton.upenn.edu/article/whats-your-chronotype-how-brain-science-can-boost-performance/): performance follows a person's own peak hours; the "night owls are more creative" claim is weak.
- [DesignBench](https://arxiv.org/html/2506.06251v1): for front-end edits, code context beats images.

## Similar self-audits and tools

- [Yao, I audited 1,000 prompts](https://dev.to/chrishohoho/i-audited-1000-prompts-i-sent-to-ai-coding-tools-heres-what-i-found-4bp9): 50–70% of turns carried almost no information.
- [Indie Hackers: 31 days of Claude Code prompts](https://www.indiehackers.com/post/i-tracked-every-prompt-i-sent-to-claude-code-for-31-days-and-heres-what-the-data-said-about-my-actual-workflow-6b1a035faf): about 75 prompts a day.
- [Yurukusa, Spotify Wrapped for Claude Code](https://dev.to/yurukusa/i-built-spotify-wrapped-for-claude-code-heres-what-3400-sessions-look-like-21e2): 3,446 sessions, 35-day streak, 8 persona types by hours and project spread.
- [Peppercorn, 33,469 AI conversations](https://dev.to/peppercorn_llm/day-17-i-analyzed-33469-of-my-own-ai-conversations-to-audit-how-i-actually-use-ai-27ap): terminal prompts more detailed and verification-heavy than browser prompts; 0 custom skills, plan mode once in 17 months.
- Tools: cc-wrapped (levifig), claude-wrapped / claude-code-wrapped (PyPI), Year in Code (ccusage), CC Wrapped (Yurukusa).
- [Anthropic: Be clear and direct](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/be-clear-and-direct).

## Agent autonomy and fluency

- [Anthropic: Measuring AI agent autonomy in practice (Feb 2026)](https://www.anthropic.com/research/measuring-agent-autonomy): Claude Code median turn about 45 s (40–55 s band); 99.9th percentile turn grew from under 25 min (late Sep 2025) to over 45 min (early Jan 2026). Full auto-approve in about 20% of sessions for new users (<50 sessions) vs over 40% for experienced users (~750 sessions); interrupts in 5% of turns for new users vs about 9% for experienced. Top human interrupt reason: missing context or corrections (32%); top Claude stop reason: presenting a choice (35%). **Use**: turn-duration, auto-mode and interrupt-rate baselines.
- [Anthropic: Claude Code expertise (2026)](https://www.anthropic.com/research/claude-code-expertise): ~400,000 sessions from ~235,000 people, Oct 2025–Apr 2026. About 10 actions per prompt on average (5 novice, 12 expert); output per prompt ~600 words novice vs 3,200 expert; verified success 15% novice vs 28–33% intermediate and above; abandonment 19% novice vs 5–7% others; users make ~70% of planning and ~20% of execution decisions; tool running ~20 h/week. Classifier-based. **Use**: actions-per-prompt and leverage comparisons (count definitions differ, check before comparing).
- [Anthropic: AI Fluency Index (Feb 2026)](https://academy.claude.com/tutorials/the-ai-fluency-index): 9,830 multi-turn Claude.ai conversations, 20–26 Jan 2026, 11 behaviours: iterates 85.7%, clarifies goal 51.1%, gives examples 41.1%, specifies format 30.0%, sets interaction mode 30.0%, tone/style 22.7%, flags missing context 20.3%, defines audience 17.6%, questions reasoning 15.8%, consults on approach first 10.1%, checks facts 8.7%. In artifact conversations directive behaviours rise and all three discernment behaviours fall (questioning reasoning 13.0% vs 16.2%). Diligence is not observable in chat. Skews to early adopters. **Use**: 4D fluency fingerprint (regex proxies are much rougher than their classifier).

## Emotion and expression in developer prompts

- [Nam, Salawa & Chandra, Implicit sentiment in developer prompts (Google, 2025)](https://arxiv.org/abs/2509.18361): 372 professional developers, ~36,000 turns in an internal IDE agent; turns ~7% negative, ~1% positive, ~75% neutral; sentiment gives a feedback signal on ~8% of turns, 13x more than thumbs feedback (0.6%); negative conversations are longer (~10 vs ~6 turns). LLM-scored. **Use**: mood-ratio baseline.
- [Emotional strain and frustration in LLM interactions in software engineering (2025)](https://arxiv.org/abs/2504.10050): survey study; unhelpful and incorrect output is the main frustration driver. **Use**: context for frustration metrics.
- [Stephens, Atkins & Kingston, Swearing as a response to pain (2009)](https://pubmed.ncbi.nlm.nih.gov/19590391/): 67 students tolerated ice water longer and felt less pain when swearing; later work found a weaker effect for daily swearers. **Use**: light context for a swearing card; not evidence about prompt quality.
- [The Register: Claude Code's "You're absolutely right" (Aug 2025)](https://www.theregister.com/2025/08/13/claude_codes_copious_coddling_confounds/): reports the GitHub issue about the phrase; it became a shorthand for agent sycophancy. Anthropic's later sycophancy-reduction figures were not verified. **Use**: framing for an agreement-phrase count.

## Learning and attention

- [Bisra et al., Inducing self-explanation: a meta-analysis (2018)](https://doi.org/10.1007/s10648-018-9434-x): 64 reports, 69 effect sizes, g = 0.55; mostly undergraduates. **Use**: teach-back ("so X is Y?") metric.
- [Mark, Gudith & Klocke, The cost of interrupted work (CHI 2008)](https://www.ics.uci.edu/~gmark/chi08-mark.pdf): interrupted tasks were finished faster with similar quality but more stress, frustration and time pressure. **Use**: context for switching to another agent while one works.
