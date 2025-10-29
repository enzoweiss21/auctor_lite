"use client";

import { useState } from "react";
import UploadBox from "@/components/UploadBox";
import Chat from "@/components/Chat";
import Link from "next/link";
import { ArrowLeft, Download, Sparkles, FileText } from "lucide-react";
import { ingestFromUrl } from "@/lib/api-client";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

const SAMPLE_DOCS = [
  { label: "Onboarding Guide", url: "/samples/onboarding_guide.txt" },
  { label: "Security Policy", url: "/samples/security_policy.txt" },
];

const EXAMPLE_QUESTIONS = [
  "Who approves SSO configurations?",
  "Where are SSO approvals tracked?",
  "What is the average onboarding duration?",
  "What are the supported SSO methods?",
  "How long does tenant provisioning take?",
];

export default function AgentPage() {
  const [ingestingFile, setIngestingFile] = useState<string | null>(null);
  const [ingestStatus, setIngestStatus] = useState<string>("");
  const [selectedQuestion, setSelectedQuestion] = useState<string | null>(null);

  const handleIngestSample = async (url: string, label: string) => {
    setIngestingFile(label);
    setIngestStatus(`Ingesting ${label}...`);

    try {
      await ingestFromUrl(url);
      setIngestStatus(`✓ Successfully ingested ${label}!`);
      setTimeout(() => setIngestStatus(""), 5000);
    } catch (error) {
      setIngestStatus(`✗ Error: ${error instanceof Error ? error.message : 'Ingestion failed'}`);
      setTimeout(() => setIngestStatus(""), 5000);
    } finally {
      setIngestingFile(null);
    }
  };

  const handleQuestionClick = (question: string) => {
    setSelectedQuestion(question);
    // Trigger the chat component to use this question
    const event = new CustomEvent('insertQuestion', { detail: question });
    window.dispatchEvent(event);
  };

  return (
    <main className="min-h-screen bg-gradient-to-b from-background to-muted/20">
      <div className="container mx-auto px-4 py-12">
        {/* Header */}
        <div className="mb-8">
          <Link 
            href="/" 
            className="inline-flex items-center text-sm text-muted-foreground hover:text-foreground transition-colors"
          >
            <ArrowLeft className="w-4 h-4 mr-2" />
            Back to Home
          </Link>
        </div>

        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold tracking-tight mb-3">
            Onboarding Agent
          </h1>
          <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
            AI-powered onboarding assistant. Upload your documents and get instant answers with citations.
          </p>
        </div>

        {/* Main Content with Sidebar */}
        <div className="max-w-7xl mx-auto">
          <div className="grid lg:grid-cols-[1fr_320px] gap-6">
            {/* Left Column - Main Content */}
            <div className="space-y-8">
              <UploadBox />
              <Chat externalQuestion={selectedQuestion} />
            </div>

            {/* Right Column - Sample Panel */}
            <div className="space-y-4">
              <Card>
                <CardHeader>
                  <CardTitle className="text-lg flex items-center gap-2">
                    <Sparkles className="w-5 h-5" />
                    Test with Samples
                  </CardTitle>
                  <CardDescription>
                    Quick start with pre-loaded documents
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-3">
                  {/* Individual Sample Buttons */}
                  {SAMPLE_DOCS.map((sample) => (
                    <Button
                      key={sample.url}
                      onClick={() => handleIngestSample(sample.url, sample.label)}
                      disabled={ingestingFile === sample.label}
                      variant="outline"
                      className="w-full"
                    >
                      <FileText className="w-4 h-4 mr-2" />
                      {ingestingFile === sample.label ? "Ingesting..." : `Ingest ${sample.label}`}
                    </Button>
                  ))}

                  {ingestStatus && (
                    <div className={`text-sm p-3 rounded-md ${
                      ingestStatus.startsWith('✓') 
                        ? 'bg-green-50 text-green-700 dark:bg-green-900/20 dark:text-green-300'
                        : ingestStatus.startsWith('✗')
                        ? 'bg-red-50 text-red-700 dark:bg-red-900/20 dark:text-red-300'
                        : 'bg-blue-50 text-blue-700 dark:bg-blue-900/20 dark:text-blue-300'
                    }`}>
                      {ingestStatus}
                    </div>
                  )}

                  {/* Download ZIP */}
                  <div className="pt-3 border-t">
                    <Button 
                      asChild
                      variant="outline"
                      className="w-full"
                    >
                      <a href="/samples/samples_pack.zip" download>
                        <Download className="w-4 h-4 mr-2" />
                        Download All Samples
                      </a>
                    </Button>
                  </div>

                  {/* Example Questions */}
                  <div className="pt-4 border-t">
                    <div className="mb-3">
                      <h3 className="text-sm font-medium">Example Questions</h3>
                      <p className="text-xs text-muted-foreground mt-1">Click to test questions</p>
                    </div>
                    <div className="space-y-2">
                      {EXAMPLE_QUESTIONS.map((question, idx) => (
                        <button
                          key={idx}
                          onClick={() => handleQuestionClick(question)}
                          className="w-full text-left text-sm p-2 rounded-md hover:bg-accent transition-colors border border-transparent hover:border-border"
                        >
                          {question}
                        </button>
                      ))}
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>

        {/* Footer */}
        <footer className="mt-16 text-center text-sm text-muted-foreground">
          <p>
            Built with Next.js, FastAPI, OpenAI, and Pinecone
          </p>
        </footer>
      </div>
    </main>
  );
}
