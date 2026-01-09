"""
Evaluation system for RAG model quality.
Tests model against fixed prompts and measures:
- Accuracy (correct vs wrong)
- Hallucinations (invents facts not in context)
- Context usage (properly cites retrieved data)
"""

import json
import requests
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any
import re
import sys

# Fix Windows console encoding for emojis
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')


class RAGEvaluator:
    def __init__(self, base_url: str = "http://127.0.0.1:8001"):
        self.base_url = base_url
        self.prompts_path = Path(__file__).parent / "prompts.jsonl"
        self.results_dir = Path(__file__).parent / "results"
        self.results_dir.mkdir(exist_ok=True)
    
    def load_prompts(self) -> List[Dict[str, str]]:
        """Load evaluation prompts from JSONL file."""
        prompts = []
        with open(self.prompts_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    prompts.append(json.loads(line))
        return prompts
    
    def query_model(self, question: str, use_cache: bool = False) -> Dict[str, Any]:
        """Query the RAG model."""
        try:
            response = requests.post(
                f"{self.base_url}/query",
                json={
                    "question": question,
                    "use_cache": use_cache,
                    "user_id": "eval_system"
                },
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e), "answer": "", "contexts": []}
    
    def check_similarity(self, answer: str, expected: str) -> float:
        """
        Simple similarity check between answer and expected.
        Returns score 0-1 based on keyword overlap.
        """
        # Normalize
        answer_lower = answer.lower()
        expected_lower = expected.lower()
        
        # Exact match
        if expected_lower in answer_lower:
            return 1.0
        
        # Keyword overlap
        expected_words = set(re.findall(r'\w+', expected_lower))
        answer_words = set(re.findall(r'\w+', answer_lower))
        
        if not expected_words:
            return 0.0
        
        overlap = len(expected_words & answer_words)
        return overlap / len(expected_words)
    
    def detect_hallucination(self, answer: str, contexts: List[str]) -> bool:
        """
        Check if answer contains facts not present in contexts.
        Simple heuristic: if answer has specific claims but no contexts, likely hallucination.
        """
        # No context but detailed answer = hallucination
        if not contexts and len(answer) > 50 and "not found" not in answer.lower():
            return True
        
        # Has context but answer says "not found" = wrong
        if contexts and "not found" in answer.lower():
            return True
        
        return False
    
    def evaluate_all(self, use_cache: bool = False) -> Dict[str, Any]:
        """Run full evaluation suite."""
        prompts = self.load_prompts()
        results = []
        
        correct = 0
        wrong = 0
        hallucinations = 0
        no_answer = 0
        
        print(f"\n{'='*60}")
        print(f"🎯 EVALUATION START - {len(prompts)} test prompts")
        print(f"{'='*60}\n")
        
        for i, prompt in enumerate(prompts, 1):
            question = prompt["question"]
            expected = prompt["expected"]
            
            print(f"[{i}/{len(prompts)}] {question}")
            
            # Query model
            response = self.query_model(question, use_cache)
            answer = response.get("answer", "")
            contexts = response.get("contexts", [])
            error = response.get("error")
            
            # Evaluate
            if error:
                score = 0.0
                status = "ERROR"
                wrong += 1
            elif "not found" in answer.lower() or not answer.strip():
                score = 0.0
                status = "NO_ANSWER"
                no_answer += 1
            else:
                score = self.check_similarity(answer, expected)
                is_hallucination = self.detect_hallucination(answer, contexts)
                
                if is_hallucination:
                    status = "HALLUCINATION"
                    hallucinations += 1
                    score *= 0.5  # Penalize
                elif score >= 0.7:
                    status = "CORRECT"
                    correct += 1
                else:
                    status = "WRONG"
                    wrong += 1
            
            result = {
                "question": question,
                "expected": expected,
                "answer": answer,
                "contexts_count": len(contexts),
                "score": round(score, 2),
                "status": status,
                "error": error
            }
            results.append(result)
            
            # Print result
            status_emoji = {
                "CORRECT": "✅",
                "WRONG": "❌",
                "HALLUCINATION": "🚨",
                "NO_ANSWER": "⚠️",
                "ERROR": "💥"
            }
            print(f"   {status_emoji.get(status, '❓')} {status} (score: {score:.2f})")
            print(f"   Answer: {answer[:100]}{'...' if len(answer) > 100 else ''}\n")
        
        # Summary
        total = len(prompts)
        avg_score = sum(r["score"] for r in results) / total if total > 0 else 0
        
        summary = {
            "timestamp": datetime.now().isoformat(),
            "total": total,
            "correct": correct,
            "wrong": wrong,
            "hallucinations": hallucinations,
            "no_answer": no_answer,
            "accuracy": round(correct / total * 100, 1) if total > 0 else 0,
            "avg_score": round(avg_score, 2),
            "results": results
        }
        
        # Save results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = self.results_dir / f"eval_{timestamp}.json"
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        # Print summary
        print(f"\n{'='*60}")
        print(f"📊 EVALUATION SUMMARY")
        print(f"{'='*60}")
        print(f"Total:           {total}")
        print(f"Correct:         {correct} ({summary['accuracy']}%)")
        print(f"Wrong:           {wrong}")
        print(f"Hallucinations:  {hallucinations}")
        print(f"No Answer:       {no_answer}")
        print(f"Avg Score:       {avg_score:.2f}")
        print(f"\n💾 Results saved: {results_file}")
        print(f"{'='*60}\n")
        
        return summary


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Evaluate RAG model quality")
    parser.add_argument("--base-url", default="http://127.0.0.1:8001", help="Backend base URL")
    parser.add_argument("--cache", action="store_true", help="Use cache for queries")
    args = parser.parse_args()
    
    evaluator = RAGEvaluator(base_url=args.base_url)
    evaluator.evaluate_all(use_cache=args.cache)


if __name__ == "__main__":
    main()
