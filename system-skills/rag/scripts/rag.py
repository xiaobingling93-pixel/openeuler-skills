#!/usr/bin/env python3
"""RAG CLI. Run from Agent-skills/rag/ or with Python path set.
Usage:
  python scripts/rag.py list [--keyword "x"]
  python scripts/rag.py create --kb_name "name" --chunk_size 512
  python scripts/rag.py delete-kb --kb_names "kb1" "kb2"
  python scripts/rag.py list-doc --kb_names "kb1" [--keyword "x"]
  python scripts/rag.py import --file_paths /path/to/doc.pdf --kb_name "name"
  python scripts/rag.py delete-doc --doc_names "doc1" "doc2" --kb_name "name"
  python scripts/rag.py getchunks --doc_name "doc1" --kb_name "name"
  python scripts/rag.py search --query "..." --kb_names "kb1" [kb2 ...]
"""
import argparse
import asyncio
import json
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "rag"))
from tool import (
    list_knowledge_bases,
    create_knowledge_base,
    delete_knowledge_base,
    list_documents,
    import_document,
    delete_document,
    get_document_chunks,
    search,
)


def cmd_list(args):
    return list_knowledge_bases(keyword=args.keyword)


def cmd_create(args):
    return create_knowledge_base(
        kb_name=args.kb_name,
        chunk_size=args.chunk_size,
        embedding_model=args.embedding_model,
        embedding_endpoint=args.embedding_endpoint,
        embedding_api_key=args.embedding_api_key,
    )


def cmd_delete_kb(args):
    return delete_knowledge_base(kb_names=args.kb_names)


def cmd_list_doc(args):
    return list_documents(kb_names=args.kb_names, keyword=args.keyword)


def cmd_import(args):
    return asyncio.run(import_document(
        file_paths=args.file_paths,
        kb_name=args.kb_name,
        chunk_size=args.chunk_size,
    ))


def cmd_delete_doc(args):
    return delete_document(doc_names=args.doc_names, kb_name=args.kb_name)


def cmd_getchunks(args):
    return get_document_chunks(doc_name=args.doc_name, kb_name=args.kb_name)


def cmd_search(args):
    return asyncio.run(search(
        query=args.query,
        kb_names=args.kb_names,
        top_k=args.top_k,
        keyword_weight=args.keyword_weight,
        banned_chunk_ids=args.banned_chunk_ids or [],
        online=args.online,
        online_top_k=args.online_top_k,
    ))


def main():
    p = argparse.ArgumentParser(prog="rag.py", description="RAG knowledge base CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    # list
    sp_list = sub.add_parser("list", help="List knowledge bases")
    sp_list.add_argument("--keyword", type=str, default=None, help="Fuzzy filter by KB name")
    sp_list.set_defaults(func=cmd_list)

    # create
    sp_create = sub.add_parser("create", help="Create knowledge base")
    sp_create.add_argument("--kb_name", required=True, help="Knowledge base name")
    sp_create.add_argument("--chunk_size", type=int, required=True, help="Chunk size in tokens")
    sp_create.add_argument("--embedding_model", type=str, default=None)
    sp_create.add_argument("--embedding_endpoint", type=str, default=None)
    sp_create.add_argument("--embedding_api_key", type=str, default=None)
    sp_create.set_defaults(func=cmd_create)

    # delete-kb
    sp_delete_kb = sub.add_parser("delete-kb", help="Delete knowledge bases (soft delete)")
    sp_delete_kb.add_argument("--kb_names", nargs="+", required=True, help="Knowledge base names")
    sp_delete_kb.set_defaults(func=cmd_delete_kb)

    # list-doc
    sp_list_doc = sub.add_parser("list-doc", help="List documents in knowledge bases")
    sp_list_doc.add_argument("--kb_names", nargs="+", required=True, help="Knowledge base names")
    sp_list_doc.add_argument("--keyword", type=str, default=None, help="Fuzzy filter by document name")
    sp_list_doc.set_defaults(func=cmd_list_doc)

    # import
    sp_import = sub.add_parser("import", help="Import documents")
    sp_import.add_argument("--file_paths", nargs="+", required=True, help="Absolute paths to files")
    sp_import.add_argument("--kb_name", required=True, help="Knowledge base name")
    sp_import.add_argument("--chunk_size", type=int, default=None)
    sp_import.set_defaults(func=cmd_import)

    # delete-doc
    sp_delete_doc = sub.add_parser("delete-doc", help="Delete documents (soft delete)")
    sp_delete_doc.add_argument("--doc_names", nargs="+", required=True, help="Document names")
    sp_delete_doc.add_argument("--kb_name", required=True, help="Knowledge base name")
    sp_delete_doc.set_defaults(func=cmd_delete_doc)

    # getchunks
    sp_getchunks = sub.add_parser("getchunks", help="Get document parsing result (chunks)")
    sp_getchunks.add_argument("--doc_name", required=True, help="Document name")
    sp_getchunks.add_argument("--kb_name", required=True, help="Knowledge base name")
    sp_getchunks.set_defaults(func=cmd_getchunks)

    # search
    sp_search = sub.add_parser("search", help="Search in knowledge bases")
    sp_search.add_argument("--query", required=True, help="Query text")
    sp_search.add_argument("--kb_names", nargs="+", required=True, help="Knowledge base names")
    sp_search.add_argument("--top_k", type=int, default=None)
    sp_search.add_argument("--keyword_weight", type=float, default=None)
    sp_search.add_argument("--banned_chunk_ids", nargs="*", default=None)
    sp_search.add_argument("--online", action="store_true")
    sp_search.add_argument("--online_top_k", type=int, default=None)
    sp_search.set_defaults(func=cmd_search)

    args = p.parse_args()
    result = args.func(args)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
