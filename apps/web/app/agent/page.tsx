import UploadBox from "@/components/UploadBox";
import Chat from "@/components/Chat";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";

export default function AgentPage() {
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

        {/* Main Content */}
        <div className="max-w-4xl mx-auto space-y-8">
          <UploadBox />
          <Chat />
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

