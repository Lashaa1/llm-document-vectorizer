# Architecture Decision Records

## ADR-001: Event-Driven Serverless Architecture

**Status:** Accepted

**Context:** Need a cost-effective, scalable document processing pipeline that triggers automatically on file upload.

**Decision:** Use Google Cloud Run + Eventarc with GCS event triggers instead of always-on VMs or scheduled batch processing.

**Rationale:**
- Scale-to-zero eliminates idle costs
- Auto-scaling handles burst uploads
- Event-driven triggers ensure immediate processing
- Managed infrastructure reduces operational overhead
- Pay-per-request pricing model

---

## ADR-002: Modular Extractor Pattern

**Status:** Accepted

**Context:** Support multiple document formats with potential for future expansion.

**Decision:** Implement Strategy pattern with `BaseExtractor` abstract class and format-specific implementations.

**Rationale:**
- Adding new formats requires only a new extractor class
- Each extractor is independently testable
- Format detection is decoupled from processing logic
- Open/Closed principle: open for extension, closed for modification

---

## ADR-003: Recursive Chunking as Default Strategy

**Status:** Accepted

**Context:** Text chunking quality directly impacts RAG retrieval quality.

**Decision:** Default to recursive separator-based chunking over fixed-size character splits.

**Rationale:**
- Preserves semantic boundaries (paragraphs > sentences > words)
- Produces higher-quality chunks for embedding
- Configurable overlap ensures context continuity
- Falls back to character splitting only as last resort

---

## ADR-004: Hash Embeddings as Default with Provider Abstraction

**Status:** Accepted

**Context:** Need embeddings for vectorization, but not all environments have API access.

**Decision:** Default to hash-based embeddings with a pluggable provider system supporting HuggingFace API.

**Rationale:**
- Hash embeddings work offline without API keys (ideal for dev/testing)
- Provider abstraction enables seamless switching via environment variable
- HuggingFace API provides real semantic embeddings for production
- No vendor lock-in: new providers can be added easily

---

## ADR-005: Structured JSON Output with Metadata

**Status:** Accepted

**Context:** Vector outputs need to be useful for downstream RAG systems.

**Decision:** Include comprehensive metadata alongside vectors: source file info, chunking parameters, extraction details, and processing timestamps.

**Rationale:**
- Metadata enables reproducibility and debugging
- Downstream systems can filter/sort by metadata
- Processing parameters are preserved for audit
- Source traceability for compliance requirements
