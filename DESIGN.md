# Design Notes

This solution builds on the existing starter implementation rather than replacing it wholesale. The repository already contained loaders, a recursive knowledge-base reader, TF-IDF retrieval, a deterministic urgency engine, a FastAPI entrypoint, and a Pydantic triage model. The work completed here preserves those foundations while adding a deterministic fallback path for triage, a TAM account-brief pipeline, and an evaluation harness that can run without requiring a real Gemini API key.

## Failure modes

1. Retrieval false positives or false negatives. The knowledge-base retriever can over-rank a document that only shares generic terms or under-rank a specialised KB article when wording is slightly different. This is detected by checking whether the top result crosses a minimum relevance threshold and by comparing similarity and keyword-hit evidence. The mitigation is a hybrid score that combines TF-IDF similarity, domain-keyword boosts, and title overlap. This improves generalisation without relying on a single lexical signal.
2. Urgency over-prioritisation or under-prioritisation. A purely LLM urgency call can over-escalate a low-severity ticket or miss a severe incident. This is detected by comparing the LLM urgency with the deterministic rule engine and by preserving the rule engine as a guardrail. The mitigation is a deterministic resolution step that prefers the higher-severity rule signal for severe incidents while still allowing the LLM to provide context.
3. LLM hallucination or unsupported risk synthesis. The TAM brief uses a rule-first pipeline to identify candidate risky tickets and then uses the LLM only for summarisation and explanation. This is detected by requiring every flagged ticket to include an exact direct quote and by keeping the evidence structure explicit. The mitigation is a conservative risk flagging process: only tickets with strong lexical or severity signals are marked, and the final output is grounded in source evidence rather than invented facts.

## Latency vs quality

A concrete trade-off in this implementation is the use of hybrid retrieval plus structured LLM generation for triage. This raises latency versus a purely deterministic path, but it improves classification quality and produces richer, more professional drafts. If latency were the hard constraint, the system would skip the LLM call for simple tickets and rely on deterministic heuristics and the KB retriever alone. That would reduce latency substantially but weaken semantic nuance for ambiguous cases.

## Data sensitivity

Ticket and account data may contain customer PII. In production, the system should minimise data retention, avoid logging raw ticket bodies in application logs, and keep secrets in environment variables rather than source control. The current demo does not promise full production compliance, but the design should be extended with redaction, tokenisation, and short retention windows for prompts and logs. External LLM providers also introduce additional data-handling risk, so prompts should be minimised to the minimum necessary context and any raw customer data should be redacted before transmission where feasible.

## Scaling to 10x

At 10x ticket volume, the first bottlenecks would likely be repeated TF-IDF fitting, in-memory JSON scans, synchronous LLM calls, and lack of concurrency control. The current implementation loads the knowledge base and ticket data on startup and scans the dataset for each request. For a larger workload, the next step would be to persist a precomputed index, store tickets and accounts in a database, and move LLM calls to asynchronous background workers. Caching and partial index refresh would reduce repeated work, while a queue-based architecture would protect API latency under burst traffic.
