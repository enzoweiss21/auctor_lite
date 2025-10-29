#!/usr/bin/env python3
"""
Evaluate Auctor-lite API performance.

Runs test queries and measures latency and quality.
"""

import os
import json
import time
from datetime import datetime
import requests

API_BASE = os.getenv("API_BASE", "http://localhost:8000")
AUTH_TOKEN = os.getenv("AUTH_TOKEN", "dev-secret")

# Test queries
TEST_QUERIES = [
    "What is our PTO policy?",
    "How do I submit expense reports?",
    "What are the working hours?",
    "How do I set up VPN access?",
    "What benefits are available?",
]


def query_api(question: str, top_k: int = 5):
    """Query the API."""
    headers = {
        "Authorization": f"Bearer {AUTH_TOKEN}",
        "Content-Type": "application/json",
    }
    
    payload = {
        "question": question,
        "top_k": top_k,
    }
    
    try:
        response = requests.post(
            f"{API_BASE}/query",
            json=payload,
            headers=headers,
            timeout=30,
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error querying API: {e}")
        return None


def evaluate():
    """Run evaluation."""
    print("Auctor-lite Evaluation")
    print("=" * 60)
    print(f"API Base: {API_BASE}")
    print(f"Test Queries: {len(TEST_QUERIES)}")
    print("-" * 60)
    
    results = []
    total_latency = 0
    success_count = 0
    
    for i, question in enumerate(TEST_QUERIES, 1):
        print(f"\n[{i}/{len(TEST_QUERIES)}] {question}")
        
        start = time.time()
        result = query_api(question)
        client_latency = int((time.time() - start) * 1000)
        
        if result:
            success_count += 1
            server_latency = result.get("latency_ms", 0)
            total_latency += server_latency
            
            print(f"  Answer: {result['answer'][:100]}...")
            print(f"  Citations: {result.get('citations', [])}")
            print(f"  Latency: {server_latency}ms (server) | {client_latency}ms (total)")
            
            results.append({
                "question": question,
                "answer": result["answer"],
                "citations": result.get("citations", []),
                "latency_ms": server_latency,
                "client_latency_ms": client_latency,
            })
        else:
            print(f"  ✗ Failed")
            results.append({
                "question": question,
                "error": "Query failed",
            })
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("-" * 60)
    print(f"Total Queries: {len(TEST_QUERIES)}")
    print(f"Successful: {success_count}")
    print(f"Failed: {len(TEST_QUERIES) - success_count}")
    print(f"Success Rate: {success_count / len(TEST_QUERIES):.1%}")
    
    if success_count > 0:
        avg_latency = total_latency / success_count
        print(f"Average Latency: {avg_latency:.0f}ms")
    
    # Save report
    report = {
        "timestamp": datetime.now().isoformat(),
        "api_base": API_BASE,
        "total_queries": len(TEST_QUERIES),
        "successful": success_count,
        "failed": len(TEST_QUERIES) - success_count,
        "success_rate": success_count / len(TEST_QUERIES),
        "avg_latency_ms": total_latency / success_count if success_count > 0 else 0,
        "queries": results,
    }
    
    output_file = "eval_report.json"
    with open(output_file, "w") as f:
        json.dump(report, f, indent=2)
    
    print(f"\nReport saved to {output_file}")


if __name__ == "__main__":
    evaluate()

