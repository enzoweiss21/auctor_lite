/**
 * API client for Auctor-lite backend
 */

import type { Answer, IngestResponse, QueryPayload, DiscoveryResult } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";
const AUTH_TOKEN = process.env.NEXT_PUBLIC_AUTH_TOKEN || process.env.AUTH_TOKEN || "dev-secret";

class APIError extends Error {
  constructor(public status: number, message: string) {
    super(message);
    this.name = "APIError";
  }
}

async function fetchAPI<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE}${endpoint}`;
  
  const response = await fetch(url, {
    ...options,
    headers: {
      Authorization: `Bearer ${AUTH_TOKEN}`,
      ...options.headers,
    },
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new APIError(
      response.status,
      `API error: ${response.status} - ${errorText}`
    );
  }

  return response.json();
}

export async function uploadDocument(file: File): Promise<IngestResponse> {
  const formData = new FormData();
  formData.append("file", file);

  return fetchAPI<IngestResponse>("/ingest", {
    method: "POST",
    body: formData,
    headers: {
      // Don't set Content-Type - let browser set it with boundary
    },
  });
}

export async function queryDocuments(
  payload: QueryPayload
): Promise<Answer> {
  return fetchAPI<Answer>("/query", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });
}

export async function healthCheck(): Promise<{ ok: boolean }> {
  return fetchAPI<{ ok: boolean }>("/healthz");
}

export async function analyzeDiscovery({
  file,
  text,
}: {
  file?: File;
  text?: string;
}): Promise<DiscoveryResult> {
  if (file) {
    // Upload file
    const formData = new FormData();
    formData.append("file", file);

    const url = `${API_BASE}/discovery/analyze`;
    const response = await fetch(url, {
      method: "POST",
      body: formData,
      headers: {
        Authorization: `Bearer ${AUTH_TOKEN}`,
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(
        `API error: ${response.status} - ${errorText}`
      );
    }

    return response.json();
  } else if (text) {
    // Send text as form data
    const formData = new FormData();
    formData.append("text", text);

    const url = `${API_BASE}/discovery/analyze`;
    const response = await fetch(url, {
      method: "POST",
      body: formData,
      headers: {
        Authorization: `Bearer ${AUTH_TOKEN}`,
      },
    });

    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(
        `API error: ${response.status} - ${errorText}`
      );
    }

    return response.json();
  } else {
    throw new Error("Either file or text must be provided");
  }
}

export function downloadJSON(data: any, filename: string = "data.json") {
  const jsonString = JSON.stringify(data, null, 2);
  const blob = new Blob([jsonString], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

export async function ingestFromUrl(url: string): Promise<IngestResponse> {
  const res = await fetch(url);
  const blob = await res.blob();
  const file = new File([blob], url.split('/').pop() || 'sample.txt', { type: blob.type || 'text/plain' });
  
  const formData = new FormData();
  formData.append("file", file);
  
  const response = await fetch(`${API_BASE}/ingest`, {
    method: "POST",
    headers: { 
      "Authorization": `Bearer ${AUTH_TOKEN}` 
    },
    body: formData
  });
  
  if (!response.ok) {
    throw new Error(`Ingest failed: ${response.status}`);
  }
  
  return response.json();
}

export async function fetchSampleText(url: string): Promise<string> {
  const response = await fetch(url);
  return await response.text();
}

