const BASE_URL = "";

export interface UploadResponse {
  filename: string;
  chunks_created: number;
  message: string;
}

export interface SourceChunk {
  id: number;
  text: string;
  score: number;
  search_type: string;
  metadata: Record<string, unknown>;
}

export interface QueryResponse {
  answer: string;
  sources: SourceChunk[];
  query: string;
}

export async function uploadDocument(file: File): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);

  const res = await fetch(`${BASE_URL}/api/upload`, {
    method: "POST",
    body: formData,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Upload failed");
  }

  return res.json();
}

export interface Document {
  id: number;
  filename: string;
  chunks_count: number;
  enabled: boolean;
  created_at: string;
}

export async function fetchDocuments(): Promise<Document[]> {
  const res = await fetch(`${BASE_URL}/api/documents`);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Failed to fetch documents");
  }
  return res.json();
}

export async function toggleDocument(id: number, enabled: boolean): Promise<Document> {
  const res = await fetch(`${BASE_URL}/api/documents/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ enabled }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Failed to toggle document");
  }
  return res.json();
}

export async function deleteDocument(id: number): Promise<void> {
  const res = await fetch(`${BASE_URL}/api/documents/${id}`, {
    method: "DELETE",
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Failed to delete document");
  }
}

export interface ChunkInfo {
  id: number;
  text: string;
  metadata: Record<string, unknown>;
  created_at: string;
}

export async function fetchDocumentChunks(docId: number): Promise<ChunkInfo[]> {
  const res = await fetch(`${BASE_URL}/api/documents/${docId}/chunks`);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Failed to fetch chunks");
  }
  return res.json();
}

export async function queryRag(query: string): Promise<QueryResponse> {
  const res = await fetch(`${BASE_URL}/api/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query }),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Query failed");
  }

  return res.json();
}
