export const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000/api/v1";

export const MAX_UPLOAD_FILES = 5;
export const MAX_FILE_SIZE_MB = 10;

export type Question = {
  id: string;
  question: string;
  question_type: string;
  difficulty: number;
  academic_level: string;
  topic: string;
  subtopic?: string;
  answer?: string;
  explanation?: string;
  options?: string[];
  correct_option?: string;
  correct_options?: string[];
  key_evaluation_points?: string[];
  solution_steps?: string[];
  constraints?: string[];
  examples?: string[];
};

export type GenerationSummary = {
  batch_count?: number;
  valid_count?: number;
  difficulty_distribution?: Record<string, number>;
};

export const detailOf = (detail: unknown, fallback: string): string => {
  if (Array.isArray(detail)) {
    return detail
      .map((d) =>
        typeof d === "string" ? d : (d as { msg?: string })?.msg ?? JSON.stringify(d),
      )
      .join("; ");
  }
  if (typeof detail === "string") return detail;
  if (detail) return JSON.stringify(detail);
  return fallback;
};

export async function requestJson<T = unknown>(
  path: string,
  init?: RequestInit,
): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, init);
  let payload: { detail?: unknown } | null = null;
  try {
    payload = (await response.json()) as { detail?: unknown };
  } catch {
    payload = null;
  }
  if (!response.ok) {
    if (payload === null) {
      throw new Error(
        `Request failed (server returned ${response.status}). Is the backend running on ${API_BASE}?`,
      );
    }
    throw new Error(detailOf(payload.detail, `Request failed (${response.status}).`));
  }
  return payload as T;
}

export function downloadBlob(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}
