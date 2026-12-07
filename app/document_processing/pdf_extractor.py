import pymupdf

from app.document_processing.extractor import DocumentExtractor

class PDFExtractor(DocumentExtractor):

    def extract(
        self,
        file_path: str
    ) -> str:
        
        document = pymupdf.open(file_path)
        pages: list = []

        try:
            for page in document:
                pages.append(page.get_text())
        finally:
          document.close() # IMPORTANT

        return "/n".join(pages)
