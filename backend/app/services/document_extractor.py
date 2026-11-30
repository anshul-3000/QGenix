from __future__ import annotations

from pathlib import Path
from typing import Any

import fitz
from docx import Document


class DocumentExtractor:
    def extract(self, document_path: str, filename: str) -> dict[str, Any]:
        suffix = Path(filename).suffix.lower()
        if suffix == '.pdf':
            return self._extract_pdf(document_path, filename)
        if suffix == '.docx':
            return self._extract_docx(document_path, filename)
        raise ValueError('Unsupported file format.')

    def _extract_pdf(self, document_path: str, filename: str) -> dict[str, Any]:
        try:
            doc = fitz.open(document_path)
        except Exception as exc:
            raise ValueError(f'Could not parse PDF "{filename}". It may be corrupt or not a real PDF.') from exc
        try:
            if getattr(doc, 'needs_pass', False) or getattr(doc, 'is_encrypted', False):
                raise ValueError(f'PDF "{filename}" is password-protected. Upload an unlocked PDF.')
            texts = []
            for page_num in range(doc.page_count):
                try:
                    text = doc[page_num].get_text()
                except Exception:
                    continue
                if text and text.strip():
                    texts.append(f'Page {page_num + 1}:\n{text}')
            pdf_text = '\n\n'.join(texts)
            return {'filename': filename, 'format': 'pdf', 'pages': doc.page_count, 'text': pdf_text, 'extracted_text': pdf_text}
        finally:
            try:
                doc.close()
            except Exception:
                pass

    def _extract_docx(self, document_path: str, filename: str) -> dict[str, Any]:
        try:
            document = Document(document_path)
        except Exception as exc:
            raise ValueError(f'Could not parse DOCX "{filename}". It may be corrupt or not a real Word document.') from exc
        try:
            paragraphs = [p.text for p in document.paragraphs if p.text and p.text.strip()]
            for table in getattr(document, 'tables', []):
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text and cell.text.strip():
                            paragraphs.append(cell.text.strip())
            text = '\n\n'.join(paragraphs)
        except Exception as exc:
            raise ValueError(f'Could not read text from DOCX "{filename}".') from exc
        return {'filename': filename, 'format': 'docx', 'pages': 1, 'text': text, 'extracted_text': text}
