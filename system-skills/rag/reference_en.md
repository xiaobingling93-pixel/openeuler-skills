# RAG MCP Tool Parameter Reference

## Knowledge_base_manager

| Parameter | Required | Description |
|-----------|----------|-------------|
| action | Yes | "add" create / "list" list |
| kb_name | When add | Knowledge base name, must be unique |
| chunk_size | When add | Chunk size in tokens, e.g. 512, 1024 |
| embedding_model | No | Embedding model name |
| embedding_endpoint | No | Embedding service endpoint URL |
| embedding_api_key | No | Embedding service API Key |
| keyword | No | Fuzzy search KB name when listing |

**Returns**: `{ success, message, data }`, data contains kb_id/kb_name/chunk_size or knowledge_bases/count/keyword

---

## document_manager

| Parameter | Required | Description |
|-----------|----------|-------------|
| action | Yes | "add" import / "getchunks" get parsing result |
| file_paths | When add | List of absolute paths, supports multiple files |
| kb_name | Yes | Knowledge base name |
| chunk_size | No | Override default chunk size when importing |
| doc_name | When getchunks | Document name |

**Returns**: `{ success, message, data }`, data contains total/success_count/failed_count/success_files/failed_files or doc_id/doc_name/kb_name/chunks/count

---

## search

| Parameter | Required | Description |
|-----------|----------|-------------|
| query | Yes | Query text |
| kb_names | Yes | List of knowledge base names |
| top_k | No | Number of results, default 5 |
| keyword_weight | No | Keyword weight 0-1, default 0.3; vector weight = 1 - keyword_weight |
| banned_chunk_ids | No | List of chunk IDs to exclude |
| online | No | Enable GitHub retrieval, default false |
| online_top_k | No | GitHub result count, only when online=true |

**Returns**: `{ success, message, data }`, data contains chunks (id/doc_id/content/tokens/chunk_index/doc_name/score), count, github_results (issues/commits)
