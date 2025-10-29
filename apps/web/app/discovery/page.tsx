"use client";

import { useState, useCallback } from "react";
import Link from "next/link";
import { ArrowLeft, Upload, FileText, Copy, Download, AlertCircle, CheckCircle2, Sparkles } from "lucide-react";
import { analyzeDiscovery, downloadJSON, fetchSampleText } from "@/lib/api-client";
import type { DiscoveryResult } from "@/lib/types";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Textarea } from "@/components/ui/textarea";
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from "@/components/ui/accordion";

const SAMPLE_TRANSCRIPTS = [
  { label: "Kickoff Meeting", url: "/samples/customer_meeting_transcript_01.txt" },
  { label: "Discovery Notes", url: "/samples/discovery_notes_02.txt" },
];

export default function DiscoveryPage() {
  const [activeTab, setActiveTab] = useState<"upload" | "paste">("paste");
  const [file, setFile] = useState<File | null>(null);
  const [text, setText] = useState("");
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState<DiscoveryResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);
  const [loadingSample, setLoadingSample] = useState<string | null>(null);

  const handleFileChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      if (!selectedFile.name.endsWith('.txt') && !selectedFile.name.endsWith('.pdf')) {
        setError("Only .txt and .pdf files are supported");
        setFile(null);
      } else {
        setFile(selectedFile);
        setError(null);
      }
    }
  }, []);

  const handleAnalyze = async () => {
    setIsAnalyzing(true);
    setError(null);
    setResult(null);

    try {
      let analysisResult: DiscoveryResult;

      if (activeTab === "upload") {
        if (!file) {
          setError("Please select a file to upload");
          return;
        }
        analysisResult = await analyzeDiscovery({ file });
      } else {
        if (!text.trim()) {
          setError("Please enter some text to analyze");
          return;
        }
        analysisResult = await analyzeDiscovery({ text });
      }

      setResult(analysisResult);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Analysis failed");
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleCopy = async () => {
    if (!result) return;

    const jsonString = JSON.stringify(result, null, 2);
    await navigator.clipboard.writeText(jsonString);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownload = () => {
    if (!result) return;
    downloadJSON(result, `discovery-${Date.now()}.json`);
  };

  const handleLoadSample = async (url: string, label: string) => {
    setLoadingSample(label);
    try {
      const sampleText = await fetchSampleText(url);
      setText(sampleText);
      setActiveTab("paste");
      setError(null);
    } catch (err) {
      setError(`Failed to load ${label}`);
    } finally {
      setLoadingSample(null);
    }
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
            DiscoveryBot
          </h1>
          <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
            Extract requirements, risks, and open questions from meeting transcripts
          </p>
        </div>

        {/* Main Content with Sidebar */}
        <div className="max-w-7xl mx-auto">
          <div className="grid lg:grid-cols-[1fr_320px] gap-6">
            {/* Left Column - Main Content */}
            <div className="space-y-6">
          {/* Input Section */}
          <Card>
            <CardHeader>
              <CardTitle>Input Transcript</CardTitle>
              <CardDescription>
                Upload a file or paste your meeting notes
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Tabs value={activeTab} onValueChange={(v) => setActiveTab(v as "upload" | "paste")}>
                <TabsList className="grid w-full grid-cols-2">
                  <TabsTrigger value="upload">Upload File</TabsTrigger>
                  <TabsTrigger value="paste">Paste Text</TabsTrigger>
                </TabsList>

                <TabsContent value="upload" className="space-y-4">
                  <div className="border-2 border-dashed rounded-lg p-8 text-center">
                    <FileText className="w-12 h-12 mx-auto mb-4 text-muted-foreground" />
                    <input
                      type="file"
                      accept=".txt,.pdf"
                      onChange={handleFileChange}
                      className="hidden"
                      id="file-input"
                    />
                    <label htmlFor="file-input">
                      <Button variant="outline" asChild>
                        <span className="cursor-pointer">
                          <Upload className="w-4 h-4 mr-2" />
                          Choose File
                        </span>
                      </Button>
                    </label>
                    {file && (
                      <p className="mt-4 text-sm text-muted-foreground">
                        Selected: {file.name}
                      </p>
                    )}
                    <p className="mt-2 text-xs text-muted-foreground">
                      Supports .txt and .pdf files (max 10MB)
                    </p>
                  </div>
                </TabsContent>

                <TabsContent value="paste" className="space-y-4">
                  <Textarea
                    placeholder="Paste your meeting transcript or notes here..."
                    value={text}
                    onChange={(e) => setText(e.target.value)}
                    rows={10}
                    className="resize-none"
                  />
                  <p className="text-xs text-muted-foreground">
                    {text.length} characters
                  </p>
                </TabsContent>
              </Tabs>

              <Button 
                onClick={handleAnalyze} 
                disabled={isAnalyzing}
                className="w-full mt-6"
                size="lg"
              >
                {isAnalyzing ? "Analyzing..." : "Analyze Transcript"}
              </Button>

              {error && (
                <div className="mt-4 p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg flex items-start gap-3">
                  <AlertCircle className="w-5 h-5 text-red-600 dark:text-red-400 mt-0.5" />
                  <div className="flex-1">
                    <p className="text-sm text-red-700 dark:text-red-300">{error}</p>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Results Section */}
          {result && (
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle>Analysis Results</CardTitle>
                    <CardDescription>
                      Analyzed in {result.latency_ms}ms
                    </CardDescription>
                  </div>
                  <div className="flex gap-2">
                    <Button variant="outline" size="sm" onClick={handleCopy}>
                      {copied ? (
                        <>
                          <CheckCircle2 className="w-4 h-4 mr-2" />
                          Copied!
                        </>
                      ) : (
                        <>
                          <Copy className="w-4 h-4 mr-2" />
                          Copy JSON
                        </>
                      )}
                    </Button>
                    <Button variant="outline" size="sm" onClick={handleDownload}>
                      <Download className="w-4 h-4 mr-2" />
                      Download JSON
                    </Button>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <Accordion type="multiple" defaultValue={["requirements", "risks", "questions"]}>
                  {/* Requirements */}
                  <AccordionItem value="requirements">
                    <AccordionTrigger>
                      <div className="flex items-center gap-2">
                        <span className="font-semibold">Requirements</span>
                        <span className="text-sm text-muted-foreground">
                          ({result.requirements.length})
                        </span>
                      </div>
                    </AccordionTrigger>
                    <AccordionContent>
                      {result.requirements.length === 0 ? (
                        <p className="text-sm text-muted-foreground">No requirements found</p>
                      ) : (
                        <div className="space-y-3">
                          {result.requirements.map((req, idx) => (
                            <div key={idx} className="p-4 bg-muted/50 rounded-lg">
                              <div className="flex items-start justify-between gap-2 mb-2">
                                <p className="font-medium">{req.text}</p>
                                <span className={`text-xs px-2 py-1 rounded ${
                                  req.priority === 'must' 
                                    ? 'bg-red-100 text-red-700 dark:bg-red-900/20 dark:text-red-400' 
                                    : req.priority === 'should'
                                    ? 'bg-yellow-100 text-yellow-700 dark:bg-yellow-900/20 dark:text-yellow-400'
                                    : 'bg-blue-100 text-blue-700 dark:bg-blue-900/20 dark:text-blue-400'
                                }`}>
                                  {req.priority}
                                </span>
                              </div>
                              <p className="text-sm text-muted-foreground">{req.rationale}</p>
                            </div>
                          ))}
                        </div>
                      )}
                    </AccordionContent>
                  </AccordionItem>

                  {/* Risks */}
                  <AccordionItem value="risks">
                    <AccordionTrigger>
                      <div className="flex items-center gap-2">
                        <span className="font-semibold">Risks</span>
                        <span className="text-sm text-muted-foreground">
                          ({result.risks.length})
                        </span>
                      </div>
                    </AccordionTrigger>
                    <AccordionContent>
                      {result.risks.length === 0 ? (
                        <p className="text-sm text-muted-foreground">No risks identified</p>
                      ) : (
                        <div className="space-y-3">
                          {result.risks.map((risk, idx) => (
                            <div key={idx} className="p-4 bg-muted/50 rounded-lg">
                              <p className="font-medium mb-2">{risk.text}</p>
                              <div className="grid grid-cols-2 gap-2 text-sm mb-2">
                                <div>
                                  <span className="text-muted-foreground">Impact: </span>
                                  <span className={
                                    risk.impact === 'high' ? 'text-red-600 dark:text-red-400' :
                                    risk.impact === 'med' ? 'text-yellow-600 dark:text-yellow-400' :
                                    'text-green-600 dark:text-green-400'
                                  }>
                                    {risk.impact}
                                  </span>
                                </div>
                                <div>
                                  <span className="text-muted-foreground">Likelihood: </span>
                                  <span className={
                                    risk.likelihood === 'high' ? 'text-red-600 dark:text-red-400' :
                                    risk.likelihood === 'med' ? 'text-yellow-600 dark:text-yellow-400' :
                                    'text-green-600 dark:text-green-400'
                                  }>
                                    {risk.likelihood}
                                  </span>
                                </div>
                              </div>
                              <p className="text-sm text-muted-foreground">
                                <span className="font-medium">Mitigation: </span>
                                {risk.mitigation}
                              </p>
                            </div>
                          ))}
                        </div>
                      )}
                    </AccordionContent>
                  </AccordionItem>

                  {/* Open Questions */}
                  <AccordionItem value="questions">
                    <AccordionTrigger>
                      <div className="flex items-center gap-2">
                        <span className="font-semibold">Open Questions</span>
                        <span className="text-sm text-muted-foreground">
                          ({result.open_questions.length})
                        </span>
                      </div>
                    </AccordionTrigger>
                    <AccordionContent>
                      {result.open_questions.length === 0 ? (
                        <p className="text-sm text-muted-foreground">No open questions</p>
                      ) : (
                        <div className="space-y-3">
                          {result.open_questions.map((question, idx) => (
                            <div key={idx} className="p-4 bg-muted/50 rounded-lg">
                              <p className="font-medium mb-2">{question.text}</p>
                              <div className="flex gap-4 text-sm text-muted-foreground">
                                {question.owner && (
                                  <div>
                                    <span className="font-medium">Owner: </span>
                                    {question.owner}
                                  </div>
                                )}
                                {question.due_date && (
                                  <div>
                                    <span className="font-medium">Due: </span>
                                    {question.due_date}
                                  </div>
                                )}
                              </div>
                            </div>
                          ))}
                        </div>
                      )}
                    </AccordionContent>
                  </AccordionItem>
                </Accordion>
              </CardContent>
            </Card>
          )}
            </div>

            {/* Right Column - Sample Panel */}
            <div className="space-y-4">
              <Card>
                <CardHeader>
                  <CardTitle className="text-lg flex items-center gap-2">
                    <Sparkles className="w-5 h-5" />
                    Try a Sample Transcript
                  </CardTitle>
                  <CardDescription>
                    Quick start with example transcripts
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-3">
                  {/* Sample Buttons */}
                  {SAMPLE_TRANSCRIPTS.map((sample) => (
                    <Button
                      key={sample.url}
                      onClick={() => handleLoadSample(sample.url, sample.label)}
                      disabled={loadingSample === sample.label}
                      variant="outline"
                      className="w-full"
                    >
                      <FileText className="w-4 h-4 mr-2" />
                      {loadingSample === sample.label ? "Loading..." : `Load ${sample.label}`}
                    </Button>
                  ))}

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
                </CardContent>
              </Card>
            </div>
          </div>
        </div>

        {/* Footer */}
        <footer className="mt-16 text-center text-sm text-muted-foreground">
          <p>
            Deterministic analysis (temperature 0) • Powered by OpenAI
          </p>
        </footer>
      </div>
    </main>
  );
}

