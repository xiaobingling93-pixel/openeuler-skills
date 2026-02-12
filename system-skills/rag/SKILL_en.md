---
name: rag
description: Manages RAG knowledge bases via MCP tools. Supports creating/listing knowledge bases, importing documents (TXT/DOCX/PDF), and hybrid search (keyword + vector). Use when the user asks about knowledge bases, document retrieval, RAG search, semantic search, importing docs, or answering questions based on existing documents. Requires RAG MCP to be configured.
---

# RAG Knowledge Base Usage Guide

This skill guides the agent to manage knowledge bases, import documents, and perform retrieval via RAG MCP tools. Ensure RAG MCP is configured before use.

## Tool Overview

| Tool | Purpose |
|------|---------|
| Knowledge_base_manager | Create and list knowledge bases |
| document_manager | Import documents, get document parsing results (chunks) |
| search | Hybrid retrieval (FTS5 keyword + sqlite-vec vector) |

## Basic Workflows

### Retrieval Workflow

1. **Identify knowledge bases**: Call `Knowledge_base_manager` (action="list") to get available knowledge bases
2. **Select kb_names**: If user does not specify, infer from query topic or list all for selection
3. **Execute search**: Call `search` with query and kb_names
4. **If results are poor**: Adjust keyword_weight or add irrelevant chunk ids to banned_chunk_ids and retry

### Document Import Workflow

1. **Confirm KB exists**: Call `Knowledge_base_manager` (action="list") first
2. **Create if missing**: `Knowledge_base_manager` (action="add", kb_name, chunk_size)
3. **Import**: `document_manager` (action="add", file_paths, kb_name)

## Search Parameter Strategy

- **query**: User question or retrieval intent, pass through directly
- **kb_names**: Required, from list results; multiple KBs supported
- **top_k**: Default 5, increase when more context is needed
- **keyword_weight** (0–1):
  - More specific keywords, terms, or exact match → increase (0.5–0.7)
  - More semantic or conceptual → decrease (0.1–0.3)
  - Default 0.3
- **banned_chunk_ids**: When first search is poor, add irrelevant chunk ids for exclusion on retry

## Retrieval Optimization

1. **No results or irrelevant**: Rewrite query (more specific or general), add synonyms, or split the question
2. **Some results poor**: Add those chunk ids to banned_chunk_ids, adjust keyword_weight, then search again
3. **Need GitHub info**: Set online=true, adjust online_top_k as needed

## Fallback: Run Scripts When MCP Is Unavailable

When RAG MCP is not configured, the agent can run `scripts/rag.py` from the skill root (`Agent-skills/rag/`):

- **List KBs**: `python scripts/rag.py list [--keyword "x"]`
- **Create KB**: `python scripts/rag.py create --kb_name "name" --chunk_size 512`
- **Delete KBs**: `python scripts/rag.py delete-kb --kb_names "kb1" "kb2"`
- **List docs**: `python scripts/rag.py list-doc --kb_names "kb1" [--keyword "x"]`
- **Import doc**: `python scripts/rag.py import --file_paths /path/to/doc.pdf --kb_name "name"`
- **Delete docs**: `python scripts/rag.py delete-doc --doc_names "doc1" "doc2" --kb_name "name"`
- **Get chunks**: `python scripts/rag.py getchunks --doc_name "doc1" --kb_name "name"`
- **Search**: `python scripts/rag.py search --query "..." --kb_names "kb1" [kb2 ...]`

Prerequisites: `pip install -r scripts/requirements.txt`. Config: `scripts/rag/config.toml` (copy from `config.toml.example`).

## Tool Call Examples

**List knowledge bases**:
```
Knowledge_base_manager(action="list", keyword=None)
```

**Create knowledge base**:
```
Knowledge_base_manager(action="add", kb_name="ProjectDocs", chunk_size=512)
```

**Import document**:
```
document_manager(action="add", file_paths=["/abs/path/doc.pdf"], kb_name="ProjectDocs")
```

**Search**:
```
search(query="How to configure embedding model", kb_names=["ProjectDocs"], top_k=5, keyword_weight=0.3)
```

**Retry with banned chunks**:
```
search(query="...", kb_names=["..."], banned_chunk_ids=["chunk-id-1", "chunk-id-2"])
```

## Further Reference

See [reference.md](reference.md) for detailed parameters and return structures.
