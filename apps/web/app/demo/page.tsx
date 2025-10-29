export default function DemoPage() {
  return (
    <main className="min-h-screen bg-gradient-to-b from-background to-muted/20">
      <div className="container mx-auto px-4 py-12">
        <div className="max-w-4xl mx-auto">
          <h1 className="text-4xl font-bold tracking-tight mb-6">
            Demo Mode
          </h1>
          <div className="prose dark:prose-invert">
            <p>
              This page is for demo mode with pre-seeded documents.
              Run the seed script first:
            </p>
            <pre className="bg-muted p-4 rounded-lg">
              python scripts/seed_demo.py
            </pre>
            <p>
              Then you can use the regular interface to query the seeded documents.
            </p>
            <a href="/" className="text-primary hover:underline">
              ← Back to main page
            </a>
          </div>
        </div>
      </div>
    </main>
  );
}

