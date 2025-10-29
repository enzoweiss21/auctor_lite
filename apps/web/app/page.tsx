import Link from "next/link";
import { MessageSquare, Search, Github, Linkedin, Globe } from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-b from-background to-muted/20">
      <div className="container mx-auto px-4 py-16">
        {/* Header */}
        <div className="text-center mb-16">
          <div className="mb-3">
            <span className="inline-block px-4 py-2 rounded-full bg-primary/10 text-primary text-sm font-medium">
              Application to Auctor internship - built by enzo weiss
            </span>
          </div>
          <h1 className="text-5xl font-bold tracking-tight mb-4">
            Auctor-lite
          </h1>
          <p className="text-xl text-muted-foreground max-w-2xl mx-auto mb-6">
            Choose a tool to get started
          </p>
          
          {/* Social Links */}
          <div className="flex items-center justify-center gap-4">
            <a
              href="https://www.enzoweiss.com/"
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-2 px-4 py-2 rounded-lg bg-background/50 border border-border hover:bg-accent hover:border-primary transition-all group"
            >
              <Globe className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
              <span className="text-sm font-medium">Website</span>
            </a>
            <a
              href="https://www.linkedin.com/in/enzoweiss/"
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-2 px-4 py-2 rounded-lg bg-background/50 border border-border hover:bg-accent hover:border-primary transition-all group"
            >
              <Linkedin className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
              <span className="text-sm font-medium">LinkedIn</span>
            </a>
            <a
              href="https://github.com/enzoweiss21/"
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-2 px-4 py-2 rounded-lg bg-background/50 border border-border hover:bg-accent hover:border-primary transition-all group"
            >
              <Github className="w-4 h-4 text-muted-foreground group-hover:text-primary transition-colors" />
              <span className="text-sm font-medium">GitHub</span>
            </a>
          </div>
        </div>

        {/* Tool Cards */}
        <div className="max-w-4xl mx-auto grid md:grid-cols-2 gap-8">
          {/* Onboarding Agent Card */}
          <Link href="/agent" className="block group">
            <Card className="h-full transition-all hover:shadow-lg hover:scale-105 border-2 hover:border-primary">
              <CardHeader>
                <div className="flex items-center gap-3 mb-2">
                  <div className="p-3 rounded-lg bg-blue-100 dark:bg-blue-900/20">
                    <MessageSquare className="w-6 h-6 text-blue-600 dark:text-blue-400" />
                  </div>
                  <CardTitle className="text-2xl">Onboarding Agent</CardTitle>
                </div>
                <CardDescription className="text-base">
                  RAG-powered Q&A assistant
                </CardDescription>
              </CardHeader>
              <CardContent>
                <ul className="space-y-2 text-sm text-muted-foreground">
                  <li>• Upload PDF or text documents</li>
                  <li>• Ask questions about your content</li>
                  <li>• Get answers with citations</li>
                  <li>• Perfect for onboarding materials</li>
                </ul>
                <div className="mt-6 text-sm font-medium text-primary group-hover:underline">
                  Launch Onboarding Agent →
                </div>
              </CardContent>
            </Card>
          </Link>

          {/* DiscoveryBot Card */}
          <Link href="/discovery" className="block group">
            <Card className="h-full transition-all hover:shadow-lg hover:scale-105 border-2 hover:border-primary">
              <CardHeader>
                <div className="flex items-center gap-3 mb-2">
                  <div className="p-3 rounded-lg bg-purple-100 dark:bg-purple-900/20">
                    <Search className="w-6 h-6 text-purple-600 dark:text-purple-400" />
                  </div>
                  <CardTitle className="text-2xl">DiscoveryBot</CardTitle>
                </div>
                <CardDescription className="text-base">
                  Extract requirements, risks & questions
                </CardDescription>
              </CardHeader>
              <CardContent>
                <ul className="space-y-2 text-sm text-muted-foreground">
                  <li>• Upload or paste meeting transcripts</li>
                  <li>• Extract structured requirements</li>
                  <li>• Identify risks and mitigations</li>
                  <li>• Capture open questions</li>
                </ul>
                <div className="mt-6 text-sm font-medium text-primary group-hover:underline">
                  Launch DiscoveryBot →
                </div>
              </CardContent>
            </Card>
          </Link>
        </div>

        {/* Footer */}
        <footer className="mt-20 text-center text-sm text-muted-foreground">
          <p>
            Built with Next.js, FastAPI, OpenAI, and Pinecone
          </p>
        </footer>
      </div>
    </main>
  );
}
