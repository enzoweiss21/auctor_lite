"use client";

import { useState, useEffect } from "react";
import { Send, BookOpen } from "lucide-react";
import { queryDocuments } from "@/lib/api-client";
import type { Answer } from "@/lib/types";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./ui/card";
import { Input } from "./ui/input";
import { Button } from "./ui/button";

interface ChatProps {
  externalQuestion?: string | null;
}

export default function Chat({ externalQuestion }: ChatProps = {}) {
  const [question, setQuestion] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [answer, setAnswer] = useState<Answer | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Listen for external question insertion
  useEffect(() => {
    const handleInsertQuestion = (event: any) => {
      const questionText = event.detail;
      setQuestion(questionText);
      // Auto-submit after a brief delay
      setTimeout(() => {
        const form = document.querySelector('form');
        if (form) {
          form.dispatchEvent(new Event('submit', { cancelable: true, bubbles: true }));
        }
      }, 100);
    };

    window.addEventListener('insertQuestion', handleInsertQuestion);
    return () => window.removeEventListener('insertQuestion', handleInsertQuestion);
  }, []);

  // Handle external question prop
  useEffect(() => {
    if (externalQuestion) {
      setQuestion(externalQuestion);
    }
  }, [externalQuestion]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!question.trim()) return;

    setIsLoading(true);
    setError(null);
    setAnswer(null);

    try {
      const result = await queryDocuments({ question });
      setAnswer(result);
      setQuestion(""); // Clear input on success
    } catch (err) {
      setError(err instanceof Error ? err.message : "Query failed");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Ask Questions</CardTitle>
        <CardDescription>
          Get answers from your uploaded documents with citations
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <form onSubmit={handleSubmit} className="flex gap-2">
          <Input
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="What is our PTO policy?"
            disabled={isLoading}
            className="flex-1"
          />
          <Button type="submit" disabled={isLoading || !question.trim()}>
            {isLoading ? (
              "Searching..."
            ) : (
              <>
                <Send className="w-4 h-4 mr-2" />
                Ask
              </>
            )}
          </Button>
        </form>

        {error && (
          <div className="p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
            <p className="text-sm text-red-700 dark:text-red-300">{error}</p>
          </div>
        )}

        {answer && (
          <div className="space-y-4">
            {/* Answer */}
            <div className="p-4 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg">
              <div className="flex items-start gap-3">
                <BookOpen className="w-5 h-5 text-blue-600 dark:text-blue-400 mt-0.5" />
                <div className="flex-1 space-y-2">
                  <p className="text-sm leading-relaxed whitespace-pre-wrap">
                    {answer.answer}
                  </p>
                  <div className="flex items-center gap-4 text-xs text-muted-foreground">
                    <span>Citations: {answer.citations.join(", ")}</span>
                    <span>•</span>
                    <span>{answer.latency_ms}ms</span>
                  </div>
                </div>
              </div>
            </div>

            {/* Retrieved Sources */}
            {answer.retrieved_chunks && answer.retrieved_chunks.length > 0 && (
              <div className="space-y-2">
                <h4 className="text-sm font-medium">Sources:</h4>
                <div className="space-y-2">
                  {answer.retrieved_chunks.map((chunk) => (
                    <div
                      key={chunk.label}
                      className="p-3 bg-muted/50 rounded-lg text-sm"
                    >
                      <div className="flex items-start gap-2">
                        <span className="font-mono font-medium text-xs bg-primary/10 text-primary px-2 py-1 rounded">
                          [{chunk.label}]
                        </span>
                        <div className="flex-1 space-y-1">
                          <p className="text-xs text-muted-foreground">
                            {chunk.source}
                            {chunk.page && ` (page ${chunk.page})`}
                            {" • "}
                            Score: {chunk.score.toFixed(3)}
                          </p>
                          <p className="leading-relaxed line-clamp-3">
                            {chunk.text}
                          </p>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  );
}

